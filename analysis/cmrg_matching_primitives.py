"""Synthetic-only, conservative deletion matching and locus-group bounds.

This module accepts already-normalized truth alleles, caller records, and
explicit match edges. It does not read VCF/BED files, inspect study data, infer
allele equivalence, or establish biological truth. The caller must label an
edge ``exact`` only when the frozen reconstruction proves allele identity;
``possible`` means the records may represent the same allele but do not prove
identity.

All assignments are bipartite and one-to-one. Group bounds count a group as
missed when at least one eligible truth allele can be absent. The lower bound
uses maximum-cardinality matching over all exact and possible edges, without
certainty priority. It assesses groups independently, so it can overstate
feasible coverage and understate missed groups. Possible edges do not reduce
the upper bound.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Literal, Optional


EdgeCertainty = Literal["exact", "possible"]
CallStage = Literal["candidate", "scored", "pass_nonref"]

MIN_JUNCTION_POSITIVE_CONTROLS = 10
MIN_REPEAT_MATCHED_REFERENCE_CONTROLS = 10
DEFAULT_MISS_THRESHOLD = 3


@dataclass(frozen=True)
class TruthAllele:
    """One allele-level truth record assigned to a predeclared locus group.

    ``eligible=None`` means that eligibility is unresolved. Such an allele
    does not increase the lower bound, but remains in the possible-miss upper
    bound. Use ``None`` for one-source evidence, including evidence from only
    one truth release; one source alone does not establish eligibility.
    """

    allele_id: str
    group_id: str
    eligible: Optional[bool] = True


@dataclass(frozen=True)
class DeletionCall:
    """Caller-stage membership for one emitted deletion record.

    Keep the three states independent. In particular, a scored-only record is
    retained as an integration anomaly for the external reconciliation gate.
    """

    call_id: str
    candidate_emitted: bool
    scored: bool
    pass_nonref: bool


@dataclass(frozen=True)
class MatchEdge:
    """An explicit allele-to-call relation with ``exact`` or ``possible`` status."""

    truth_allele_id: str
    call_id: str
    certainty: EdgeCertainty


@dataclass
class _ResidualEdge:
    target: int
    reverse_index: int
    capacity: int
    cost: int


@dataclass(frozen=True)
class EvaluationGates:
    """Evidence gates required before a bound can drive a decision.

    Control counts mean controls that passed their prespecified review. The
    booleans and counts are upstream attestations. ``passed`` checks only
    those supplied values. This synthetic primitive does not verify release
    files or hashes, sample/reference identity, allele-specific GT/FILTER/FT
    states, execution receipts, control evidence, or whole-genome edge audits.
    A caller must set a gate false when its evidence is absent or unresolved.
    """

    input_identity_pinned: bool
    truth_states_reconciled: bool
    caller_execution_complete: bool
    output_stages_reconciled: bool
    grouping_and_matcher_frozen: bool
    boundary_censoring_resolved: bool
    junction_positive_controls_passed: int
    repeat_matched_reference_controls_passed: int

    @property
    def failures(self) -> tuple[str, ...]:
        failures: list[str] = []
        bool_fields = (
            ("input_identity_pinned", self.input_identity_pinned),
            ("truth_states_reconciled", self.truth_states_reconciled),
            ("caller_execution_complete", self.caller_execution_complete),
            ("output_stages_reconciled", self.output_stages_reconciled),
            ("grouping_and_matcher_frozen", self.grouping_and_matcher_frozen),
            ("boundary_censoring_resolved", self.boundary_censoring_resolved),
        )
        for name, value in bool_fields:
            if not isinstance(value, bool):
                raise TypeError(f"{name} must be a bool")
            if not value:
                failures.append(name)

        count_fields = (
            (
                "junction_positive_controls_passed",
                self.junction_positive_controls_passed,
                MIN_JUNCTION_POSITIVE_CONTROLS,
            ),
            (
                "repeat_matched_reference_controls_passed",
                self.repeat_matched_reference_controls_passed,
                MIN_REPEAT_MATCHED_REFERENCE_CONTROLS,
            ),
        )
        for name, value, minimum in count_fields:
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} must be an integer")
            if value < minimum:
                failures.append(f"{name}<{minimum}")
        return tuple(failures)

    @property
    def passed(self) -> bool:
        return not self.failures


@dataclass(frozen=True)
class LocusGroupBound:
    """Lower and upper missed status for one predeclared locus group."""

    group_id: str
    definitely_eligible_truth_ids: tuple[str, ...]
    possibly_eligible_truth_ids: tuple[str, ...]
    lower_missed: bool
    upper_missed: bool


@dataclass(frozen=True)
class DeletionGroupBounds:
    """Group-level missed bounds and the gate-controlled decision."""

    stage: CallStage
    groups: tuple[LocusGroupBound, ...]
    lower_missed_groups: int
    upper_missed_groups: int
    threshold: int
    gates_passed: bool
    gate_failures: tuple[str, ...]
    decision: Literal["stop_opportunity", "advance_to_comparator", "inconclusive"]


def _require_id(value: object, name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _unique_ids(values: Iterable[str], name: str) -> tuple[str, ...]:
    result = tuple(values)
    for value in result:
        _require_id(value, name)
    if len(set(result)) != len(result):
        raise ValueError(f"{name} values must be unique")
    return result


def _validated_edges(
    edges: Sequence[MatchEdge],
    truth_ids: set[str],
    call_ids: set[str],
) -> tuple[MatchEdge, ...]:
    if isinstance(edges, (str, bytes)):
        raise TypeError("edges must be a sequence of MatchEdge values")
    normalized = tuple(edges)
    seen_pairs: set[tuple[str, str]] = set()
    for edge in normalized:
        if not isinstance(edge, MatchEdge):
            raise TypeError("each edge must be a MatchEdge")
        _require_id(edge.truth_allele_id, "edge truth_allele_id")
        _require_id(edge.call_id, "edge call_id")
        if edge.certainty not in ("exact", "possible"):
            raise ValueError("edge certainty must be 'exact' or 'possible'")
        if edge.truth_allele_id not in truth_ids:
            raise ValueError(f"edge references unknown truth allele: {edge.truth_allele_id}")
        if edge.call_id not in call_ids:
            raise ValueError(f"edge references unknown call: {edge.call_id}")
        pair = (edge.truth_allele_id, edge.call_id)
        if pair in seen_pairs:
            raise ValueError(f"duplicate edge for truth/call pair: {pair}")
        seen_pairs.add(pair)
    return normalized


def one_to_one_matching(
    truth_allele_ids: Iterable[str],
    call_ids: Iterable[str],
    edges: Sequence[MatchEdge],
) -> tuple[MatchEdge, ...]:
    """Return an exact-first, one-to-one matching.

    The matching first maximizes the number of ``exact`` edges. Among those
    matchings, it maximizes the total number of assignments. Thus a possible
    edge cannot displace an exact edge just to keep the same call matched.
    Truths and calls each occur at most once in the result.
    """

    truths = _unique_ids(truth_allele_ids, "truth allele ID")
    calls = _unique_ids(call_ids, "call ID")
    normalized_edges = _validated_edges(edges, set(truths), set(calls))
    if not normalized_edges:
        return ()

    truths = tuple(sorted(truths))
    calls = tuple(sorted(calls))
    source = 0
    truth_offset = 1
    call_offset = truth_offset + len(truths)
    sink = call_offset + len(calls)
    graph: list[list[_ResidualEdge]] = [[] for _ in range(sink + 1)]

    def add_edge(start: int, end: int, cost: int) -> int:
        forward_index = len(graph[start])
        reverse_index = len(graph[end])
        graph[start].append(_ResidualEdge(end, reverse_index, 1, cost))
        graph[end].append(_ResidualEdge(start, forward_index, 0, -cost))
        return forward_index

    truth_node = {truth_id: truth_offset + index for index, truth_id in enumerate(truths)}
    call_node = {call_id: call_offset + index for index, call_id in enumerate(calls)}
    for truth_id in truths:
        add_edge(source, truth_node[truth_id], 0)
    for call_id in calls:
        add_edge(call_node[call_id], sink, 0)

    # One additional exact edge must outweigh every possible change in total
    # matching size. This gives a lexicographic objective: exact count, then
    # total assignment count.
    exact_weight = min(len(truths), len(calls)) + 1
    edge_references: list[tuple[MatchEdge, int, int]] = []
    for match_edge in sorted(
        normalized_edges,
        key=lambda edge: (
            edge.truth_allele_id,
            edge.call_id,
            edge.certainty != "exact",
        ),
    ):
        weight = exact_weight if match_edge.certainty == "exact" else 1
        start = truth_node[match_edge.truth_allele_id]
        index = add_edge(start, call_node[match_edge.call_id], -weight)
        edge_references.append((match_edge, start, index))

    # Successive shortest augmenting paths find a maximum-weight matching.
    # Bellman-Ford handles the negative costs and reverse edges directly.
    node_count = len(graph)
    while True:
        distances: list[Optional[int]] = [None] * node_count
        parents: list[Optional[tuple[int, int]]] = [None] * node_count
        distances[source] = 0
        for _ in range(node_count - 1):
            changed = False
            for start, adjacent in enumerate(graph):
                if distances[start] is None:
                    continue
                for index, residual in enumerate(adjacent):
                    if residual.capacity == 0:
                        continue
                    candidate = distances[start] + residual.cost
                    if distances[residual.target] is None or candidate < distances[residual.target]:
                        distances[residual.target] = candidate
                        parents[residual.target] = (start, index)
                        changed = True
            if not changed:
                break

        if distances[sink] is None or distances[sink] >= 0:
            break
        node = sink
        while node != source:
            parent = parents[node]
            if parent is None:
                raise RuntimeError("internal error: incomplete augmenting path")
            start, index = parent
            residual = graph[start][index]
            residual.capacity -= 1
            graph[node][residual.reverse_index].capacity += 1
            node = start

    selected = tuple(
        match_edge
        for match_edge, start, index in edge_references
        if graph[start][index].capacity == 0
    )
    return tuple(sorted(selected, key=lambda edge: edge.truth_allele_id))


def maximum_cardinality_matching(
    truth_allele_ids: Iterable[str],
    call_ids: Iterable[str],
    edges: Sequence[MatchEdge],
) -> tuple[MatchEdge, ...]:
    """Return a largest one-to-one assignment, ignoring edge certainty.

    This optimistic matcher is for the conservative lower bound. It may use
    possible edges even when an exact-first assignment would choose a
    different edge. Every truth and call still occurs at most once.
    """

    truths = _unique_ids(truth_allele_ids, "truth allele ID")
    calls = _unique_ids(call_ids, "call ID")
    normalized_edges = _validated_edges(edges, set(truths), set(calls))
    adjacency: dict[str, list[MatchEdge]] = {truth_id: [] for truth_id in truths}
    for edge in normalized_edges:
        adjacency[edge.truth_allele_id].append(edge)
    for truth_id in adjacency:
        adjacency[truth_id].sort(key=lambda edge: edge.call_id)

    assigned_by_call: dict[str, MatchEdge] = {}

    def augment(truth_id: str, seen_calls: set[str]) -> bool:
        for edge in adjacency[truth_id]:
            if edge.call_id in seen_calls:
                continue
            seen_calls.add(edge.call_id)
            incumbent = assigned_by_call.get(edge.call_id)
            if incumbent is None or augment(incumbent.truth_allele_id, seen_calls):
                assigned_by_call[edge.call_id] = edge
                return True
        return False

    for truth_id in sorted(truths):
        augment(truth_id, set())
    return tuple(sorted(assigned_by_call.values(), key=lambda edge: edge.truth_allele_id))


def _stage_includes(call: DeletionCall, stage: CallStage) -> bool:
    if stage == "candidate":
        return call.candidate_emitted
    if stage == "scored":
        return call.scored
    if stage == "pass_nonref":
        return call.pass_nonref
    raise ValueError("stage must be 'candidate', 'scored', or 'pass_nonref'")


def _validate_records(
    truth_alleles: Sequence[TruthAllele], calls: Sequence[DeletionCall]
) -> tuple[tuple[TruthAllele, ...], tuple[DeletionCall, ...]]:
    if isinstance(truth_alleles, (str, bytes)) or isinstance(calls, (str, bytes)):
        raise TypeError("truth_alleles and calls must be sequences of records")
    truths = tuple(truth_alleles)
    call_records = tuple(calls)
    if not truths:
        raise ValueError("at least one truth allele is required")
    if any(not isinstance(item, TruthAllele) for item in truths):
        raise TypeError("each truth record must be a TruthAllele")
    if any(not isinstance(item, DeletionCall) for item in call_records):
        raise TypeError("each call record must be a DeletionCall")

    truth_ids = _unique_ids((item.allele_id for item in truths), "truth allele ID")
    del truth_ids  # uniqueness is checked here; the records retain their stable order.
    for item in truths:
        _require_id(item.group_id, "group_id")
        if item.eligible is not None and not isinstance(item.eligible, bool):
            raise TypeError("truth eligibility must be True, False, or None")

    _unique_ids((item.call_id for item in call_records), "call ID")
    for item in call_records:
        for name, value in (
            ("candidate_emitted", item.candidate_emitted),
            ("scored", item.scored),
            ("pass_nonref", item.pass_nonref),
        ):
            if not isinstance(value, bool):
                raise TypeError(f"call {name} must be a bool")
    return truths, call_records


def evaluate_deletion_group_bounds(
    truth_alleles: Sequence[TruthAllele],
    calls: Sequence[DeletionCall],
    edges: Sequence[MatchEdge],
    *,
    stage: CallStage,
    gates: EvaluationGates,
    threshold: int = DEFAULT_MISS_THRESHOLD,
) -> DeletionGroupBounds:
    """Compute conservative missed-group bounds for one caller output stage.

    Lower bound:
        Count groups with a definitely eligible truth allele that cannot be
        covered by maximum-cardinality one-to-one matching over all exact and
        possible edges, without certainty priority. Each group is assessed
        independently, so shared calls can make this bound lower than the
        globally attainable minimum. This overgenerous matching keeps the
        lower bound conservative when exact and possible edges compete.

    Upper bound:
        Count groups where some possibly eligible truth allele can be left
        unmatched in a maximum one-to-one matching of exact edges. Possible
        edges do not lower this bound. Per-group plausibility can overlap when
        one uncertain call touches multiple groups, so this remains a safe
        upper bound on the number of missed groups.

    A decision is inconclusive unless every integration and control gate
    passes. At the default threshold, only ``upper < 3`` allows a stop, and
    only ``lower >= 3`` allows the stronger comparator stage.
    """

    truths, call_records = _validate_records(truth_alleles, calls)
    if not isinstance(gates, EvaluationGates):
        raise TypeError("gates must be an EvaluationGates value")
    failures = gates.failures
    if stage not in ("candidate", "scored", "pass_nonref"):
        raise ValueError("stage must be 'candidate', 'scored', or 'pass_nonref'")
    if not isinstance(threshold, int) or isinstance(threshold, bool) or threshold < 1:
        raise ValueError("threshold must be a positive integer")

    all_truth_ids = tuple(item.allele_id for item in truths)
    all_call_ids = tuple(item.call_id for item in call_records)
    edges = _validated_edges(edges, set(all_truth_ids), set(all_call_ids))

    stage_calls = tuple(call for call in call_records if _stage_includes(call, stage))
    stage_call_ids = tuple(call.call_id for call in stage_calls)
    stage_call_set = set(stage_call_ids)
    stage_edges = tuple(edge for edge in edges if edge.call_id in stage_call_set)
    exact_edges = tuple(edge for edge in stage_edges if edge.certainty == "exact")

    exact_maximum_size = len(
        one_to_one_matching(all_truth_ids, stage_call_ids, exact_edges)
    )
    truth_by_group: dict[str, list[TruthAllele]] = {}
    for truth in truths:
        truth_by_group.setdefault(truth.group_id, []).append(truth)

    group_bounds: list[LocusGroupBound] = []
    for group_id in sorted(truth_by_group):
        group_truths = truth_by_group[group_id]
        definitely_eligible = tuple(
            sorted(item.allele_id for item in group_truths if item.eligible is True)
        )
        possibly_eligible = tuple(
            sorted(item.allele_id for item in group_truths if item.eligible is not False)
        )

        if definitely_eligible:
            group_edges = tuple(
                edge for edge in stage_edges if edge.truth_allele_id in set(definitely_eligible)
            )
            covered = len(
                maximum_cardinality_matching(definitely_eligible, stage_call_ids, group_edges)
            )
            lower_missed = covered < len(definitely_eligible)
        else:
            lower_missed = False

        upper_missed = False
        for truth_id in possibly_eligible:
            remaining_truth_ids = tuple(
                other_id for other_id in all_truth_ids if other_id != truth_id
            )
            remaining_exact_edges = tuple(
                edge for edge in exact_edges if edge.truth_allele_id != truth_id
            )
            without_truth_size = len(
                one_to_one_matching(
                    remaining_truth_ids, stage_call_ids, remaining_exact_edges
                )
            )
            if without_truth_size == exact_maximum_size:
                upper_missed = True
                break

        group_bounds.append(
            LocusGroupBound(
                group_id=group_id,
                definitely_eligible_truth_ids=definitely_eligible,
                possibly_eligible_truth_ids=possibly_eligible,
                lower_missed=lower_missed,
                upper_missed=upper_missed,
            )
        )

    lower = sum(group.lower_missed for group in group_bounds)
    upper = sum(group.upper_missed for group in group_bounds)
    if lower > upper:
        raise RuntimeError("internal error: lower missed-group bound exceeds upper bound")

    if failures:
        decision: Literal["stop_opportunity", "advance_to_comparator", "inconclusive"] = (
            "inconclusive"
        )
    elif upper < threshold:
        decision = "stop_opportunity"
    elif lower >= threshold:
        decision = "advance_to_comparator"
    else:
        decision = "inconclusive"

    return DeletionGroupBounds(
        stage=stage,
        groups=tuple(group_bounds),
        lower_missed_groups=lower,
        upper_missed_groups=upper,
        threshold=threshold,
        gates_passed=not failures,
        gate_failures=failures,
        decision=decision,
    )
