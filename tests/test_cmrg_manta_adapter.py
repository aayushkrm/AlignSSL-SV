"""Synthetic-only tests for the bounded Manta-to-CMRG adapter."""

import gzip
import json
import random
from pathlib import Path

from analysis.cmrg_matching_primitives import one_to_one_matching
from analysis.cmrg_manta_adapter import (
    TruthDeletion,
    adapt_manta_vcf_stages,
)


ROOT = (
    Path(__file__).resolve().parents[1]
    / "results/manta_synthetic_deletion_positive_control_20261205_run02/job_1656718"
)


def _read_vcf(path):
    with gzip.open(path, "rt") as stream:
        return tuple(stream)


def _candidate_vcf(*records):
    return (
        "##fileformat=VCFv4.1\n"
        '##INFO=<ID=SVTYPE,Number=1,Type=String,Description="Type">\n'
        '##INFO=<ID=END,Number=1,Type=Integer,Description="End">\n'
        '##INFO=<ID=SVLEN,Number=.,Type=Integer,Description="Length">\n'
        '##INFO=<ID=CIPOS,Number=2,Type=Integer,Description="POS interval">\n'
        '##INFO=<ID=CIEND,Number=2,Type=Integer,Description="END interval">\n'
        '##INFO=<ID=CIGAR,Number=A,Type=String,Description="Allele CIGAR">\n'
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n"
        + "".join(record + "\n" for record in records)
    ).splitlines(keepends=True)


def test_retained_manta_candidate_and_scored_vcfs_adapt_as_one_exact_call():
    fixture = json.loads((ROOT / "fixture/truth.json").read_text())
    reference = "".join(
        random.Random(fixture["reference"]["seed"]).choices(
            "ACGT", k=fixture["reference"]["length_bp"]
        )
    )
    expected = (fixture["deletion"]["start0"], fixture["deletion"]["end0"])
    candidate = _read_vcf(
        ROOT / "outputs/positive/candidate/candidateSV.vcf.gz"
    )
    scored = _read_vcf(ROOT / "outputs/positive/scored/diploidSV.vcf.gz")

    result = adapt_manta_vcf_stages(
        candidate,
        scored,
        (TruthDeletion("synthetic-truth", "chrFixture", expected),),
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chrFixture": len(reference)},
    )

    assert len(result.allele_calls) == 1
    call = result.allele_calls[0]
    assert call.kind == "deletion"
    assert call.interval == expected
    assert call.reference_verified and call.precise
    assert call.genotype_presence == "present"
    assert call.call.candidate_emitted
    assert call.call.scored
    assert call.call.pass_nonref
    assert [(edge.truth_allele_id, edge.certainty) for edge in result.edges] == [
        ("synthetic-truth", "exact")
    ]
    assert not result.issues


def test_precise_symbolic_del_reconstructs_and_matching_stays_one_to_one():
    reference = "C" * 100 + "A" + "G" * 59 + "T" * 300
    vcf = _candidate_vcf(
        "chr1\t101\tmanta-del\tA\t<DEL>\t.\t.\t"
        "END=160;SVTYPE=DEL;SVLEN=-59;CIGAR=1M59D"
    )
    truths = (
        TruthDeletion("truth-a", "chr1", (101, 160)),
        TruthDeletion("truth-b", "chr1", (101, 160)),
    )

    result = adapt_manta_vcf_stages(
        vcf,
        None,
        truths,
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chr1": len(reference)},
    )

    assert result.allele_calls[0].kind == "deletion"
    assert result.allele_calls[0].interval == (101, 160)
    assert result.allele_calls[0].reference_verified
    assert {edge.certainty for edge in result.edges} == {"exact"}
    matching = one_to_one_matching(
        ("truth-a", "truth-b"),
        (result.calls[0].call_id,),
        result.edges,
    )
    assert len(matching) == 1


def test_repeat_shifted_literal_representation_matches_after_normalization():
    reference = "C" * 50 + "A" * 70 + "G" * 50
    call_interval = (55, 105)
    ref = reference[call_interval[0] - 1:call_interval[1]]
    alt = ref[0]
    vcf = _candidate_vcf(
        f"chrRepeat\t{call_interval[0]}\tshifted-del\t{ref}\t{alt}\t.\t.\t"
        "END=105;SVTYPE=DEL;SVLEN=-50;CIGAR=1M50D"
    )

    result = adapt_manta_vcf_stages(
        vcf,
        None,
        (TruthDeletion("truth", "chrRepeat", (65, 115)),),
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chrRepeat": len(reference)},
    )

    assert result.allele_calls[0].interval == call_interval
    assert [(edge.truth_allele_id, edge.certainty) for edge in result.edges] == [
        ("truth", "exact")
    ]


def test_imprecise_and_unsupported_symbolic_del_are_possible_not_exact():
    reference = "C" * 100 + "A" + "G" * 59 + "T" * 300
    vcf = _candidate_vcf(
        "chr1\t101\timprecise-del\tA\t<DEL>\t.\t.\t"
        "IMPRECISE;SVTYPE=DEL;END=160;SVLEN=-59;CIPOS=-3,3;CIEND=-4,4;CIGAR=1M59D",
        "chr1\t101\tunsupported-del\tA\t<CNV>\t.\t.\t"
        "SVTYPE=DEL;END=160;SVLEN=-59",
    )
    truths = (TruthDeletion("truth", "chr1", (101, 160)),)

    result = adapt_manta_vcf_stages(
        vcf,
        None,
        truths,
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chr1": len(reference)},
    )

    assert [item.kind for item in result.allele_calls] == ["unknown", "unknown"]
    assert all(item.call.candidate_emitted for item in result.allele_calls)
    assert all(item.genotype_presence == "unknown" for item in result.allele_calls)
    assert {edge.certainty for edge in result.edges} == {"possible"}
    exact_edges = tuple(edge for edge in result.edges if edge.certainty == "exact")
    assert one_to_one_matching(
        ("truth",), tuple(call.call_id for call in result.calls), exact_edges
    ) == ()


def test_malformed_symbolic_end_stays_unknown_and_cannot_make_an_exact_edge():
    reference = "C" * 100 + "A" + "G" * 59 + "T" * 300
    vcf = _candidate_vcf(
        "chr1\t101\tbad-end\tA\t<DEL>\t.\t.\t"
        "SVTYPE=DEL;END=not-an-integer;SVLEN=-59"
    )
    result = adapt_manta_vcf_stages(
        vcf,
        None,
        (TruthDeletion("truth", "chr1", (101, 160)),),
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chr1": len(reference)},
    )

    assert result.allele_calls[0].kind == "unknown"
    assert result.allele_calls[0].interval is None
    assert result.allele_calls[0].call.candidate_emitted
    assert result.edges == ()
    assert any("malformed_info_END" in issue for issue in result.issues)


def _adapt_del(info, truth, *, symbolic=False, scored_info=None):
    reference = "C" * 100 + "A" + "G" * 59 + "T" * 300
    ref, alt = ("A", "<DEL>") if symbolic else (reference[100:160], "A")
    row = f"chr1\t101\tdel\t{ref}\t{alt}\t.\tPASS\tSVTYPE=DEL;END=160;SVLEN=-59;"
    scored = None
    if scored_info:
        scored = _candidate_vcf(row + scored_info + "\tGT:FT\t0/1:PASS")
        scored[-2] = scored[-2].rstrip() + "\tFORMAT\tsample\n"
    return adapt_manta_vcf_stages(
        _candidate_vcf(row + info),
        scored,
        (TruthDeletion("truth", "chr1", truth),),
        reference_fetch=lambda contig, start, end: reference[start:end],
        contig_lengths={"chr1": len(reference)},
    )


def test_literal_with_insertion_metadata_is_only_possible():
    result = _adapt_del("SVINSSEQ=T;SVINSLEN=1", (101, 160))
    call, = result.allele_calls
    assert call.kind == "unknown"
    assert "literal_del_insertion_metadata_present" in call.uncertainty
    assert [edge.certainty for edge in result.edges] == ["possible"]


def test_literal_ciend_extends_possible_overlap():
    result = _adapt_del("CIEND=0,60", (170, 229))
    call, = result.allele_calls
    assert call.kind == "unknown"
    assert call.possible_interval == (101, 220)
    assert [edge.certainty for edge in result.edges] == ["possible"]


def test_merged_stages_keep_wider_scored_ciend():
    result = _adapt_del("CIEND=0,1", (170, 229), symbolic=True, scored_info="CIEND=0,60")
    call, = result.allele_calls
    assert call.call.candidate_emitted and call.call.scored
    assert call.possible_interval == (101, 220)
    assert [edge.certainty for edge in result.edges] == ["possible"]


def test_merged_literal_keeps_malformed_scored_ci_and_candidate_extent():
    result = _adapt_del("CIEND=0,60", (170, 229), scored_info="CIEND=bad")
    call, = result.allele_calls
    assert "malformed_ciend" in call.uncertainty
    assert call.possible_interval == (101, 220)
    assert [edge.certainty for edge in result.edges] == ["possible"]
