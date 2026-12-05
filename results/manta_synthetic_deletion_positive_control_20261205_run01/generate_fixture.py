#!/usr/bin/env python3
"""Generate a deterministic Manta positive-control and reference-control fixture.

All bases and alignments are synthetic. The positive SAM contains reads from a
600 bp deletion haplotype, represented as exact deletion CIGAR alignments. The
reference control contains only reference-haplotype reads.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path


CONTIG = "chrFixture"
REFERENCE_LENGTH = 200_000
DELETION_START0 = 100_000
DELETION_END0 = 100_600
READ_LENGTH = 150
FRAGMENT_LENGTH = 350
BACKGROUND_PAIRS = 256
POSITIVE_REFERENCE_PAIRS = 100
POSITIVE_DELETION_PAIRS = 100
CONTROL_REFERENCE_PAIRS = 200
SEED = 530_055


def reverse_complement(sequence: str) -> str:
    return sequence.translate(str.maketrans("ACGT", "TGCA"))[::-1]


def write_fasta(path: Path, sequence: str) -> None:
    with path.open("w", encoding="ascii") as handle:
        handle.write(f">{CONTIG} synthetic_engineering_fixture=true\n")
        for offset in range(0, len(sequence), 80):
            handle.write(sequence[offset : offset + 80] + "\n")


def pair_records(
    name: str,
    reference: str,
    start0: int,
    read_group: str,
) -> tuple[str, str]:
    first = reference[start0 : start0 + READ_LENGTH]
    second_start0 = start0 + FRAGMENT_LENGTH - READ_LENGTH
    # SAM stores SEQ in alignment orientation for a reverse-strand record.
    second = reference[second_start0 : second_start0 + READ_LENGTH]
    quality = "I" * READ_LENGTH
    first_pos = start0 + 1
    second_pos = second_start0 + 1
    first_record = (
        f"{name}\t99\t{CONTIG}\t{first_pos}\t60\t{READ_LENGTH}M\t=\t"
        f"{second_pos}\t{FRAGMENT_LENGTH}\t{first}\t{quality}\t"
        f"RG:Z:{read_group}\tNM:i:0\tMD:Z:{READ_LENGTH}\n"
    )
    second_record = (
        f"{name}\t147\t{CONTIG}\t{second_pos}\t60\t{READ_LENGTH}M\t=\t"
        f"{first_pos}\t-{FRAGMENT_LENGTH}\t{second}\t{quality}\t"
        f"RG:Z:{read_group}\tNM:i:0\tMD:Z:{READ_LENGTH}\n"
    )
    return first_record, second_record


def deletion_pair_records(
    name: str,
    reference: str,
    left_anchor_length: int,
    read_group: str,
) -> tuple[str, str]:
    start0 = DELETION_START0 - left_anchor_length
    right_anchor_length = READ_LENGTH - left_anchor_length
    first = (
        reference[start0:DELETION_START0]
        + reference[DELETION_END0 : DELETION_END0 + right_anchor_length]
    )
    # Place mate 2 at the same fragment offset on the deletion-bearing haplotype.
    mate_haplotype_start0 = start0 + FRAGMENT_LENGTH - READ_LENGTH
    if mate_haplotype_start0 < DELETION_START0:
        mate_reference_start0 = mate_haplotype_start0
    else:
        mate_reference_start0 = mate_haplotype_start0 + (
            DELETION_END0 - DELETION_START0
        )
    # Flag 0x10 means SAM SEQ is reverse-complemented into reference orientation.
    second = reference[mate_reference_start0 : mate_reference_start0 + READ_LENGTH]
    quality = "I" * READ_LENGTH
    first_pos = start0 + 1
    second_pos = mate_reference_start0 + 1
    reference_span = mate_reference_start0 + READ_LENGTH - start0
    cigar = f"{left_anchor_length}M{DELETION_END0 - DELETION_START0}D{right_anchor_length}M"
    md = (
        f"{left_anchor_length}^{reference[DELETION_START0:DELETION_END0]}"
        f"{right_anchor_length}"
    )
    # The long reference-coordinate insert is intentionally marked discordant.
    first_record = (
        f"{name}\t97\t{CONTIG}\t{first_pos}\t60\t{cigar}\t=\t{second_pos}\t"
        f"{reference_span}\t{first}\t{quality}\tRG:Z:{read_group}\t"
        f"NM:i:{DELETION_END0 - DELETION_START0}\tMD:Z:{md}\n"
    )
    second_record = (
        f"{name}\t145\t{CONTIG}\t{second_pos}\t60\t{READ_LENGTH}M\t=\t"
        f"{first_pos}\t-{reference_span}\t{second}\t{quality}\t"
        f"RG:Z:{read_group}\tNM:i:0\tMD:Z:{READ_LENGTH}\n"
    )
    return first_record, second_record


def write_sam(
    path: Path,
    reference: str,
    sample: str,
    local_reference_starts: list[int],
    background_starts: list[int],
    deletion_pairs: int,
) -> None:
    read_group = sample
    with path.open("w", encoding="ascii") as handle:
        handle.write("@HD\tVN:1.6\tSO:unsorted\n")
        handle.write(f"@SQ\tSN:{CONTIG}\tLN:{len(reference)}\n")
        handle.write(
            f"@RG\tID:{read_group}\tSM:{sample}\tPL:ILLUMINA\tLB:synthetic\n"
        )
        index = 0
        for start0 in background_starts:
            records = pair_records(
                f"{sample}_background_{index:04d}", reference, start0, read_group
            )
            handle.writelines(records)
            index += 1
        for start0 in local_reference_starts:
            records = pair_records(
                f"{sample}_reference_{index:04d}", reference, start0, read_group
            )
            handle.writelines(records)
            index += 1
        for deletion_index in range(deletion_pairs):
            left_anchor = 40 + (deletion_index % 71)
            records = deletion_pair_records(
                f"{sample}_deletion_{deletion_index:04d}",
                reference,
                left_anchor,
                read_group,
            )
            handle.writelines(records)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=False)

    rng = random.Random(SEED)
    reference = "".join(rng.choices("ACGT", k=REFERENCE_LENGTH))
    write_fasta(out / "synthetic.fa", reference)

    # Keep background pairs away from the planted event. These pairs provide
    # ample normal-pair evidence for Manta's insert-size/orientation estimates.
    background_rng = random.Random(SEED + 1)
    background_starts: list[int] = []
    seen: set[int] = set()
    while len(background_starts) < BACKGROUND_PAIRS:
        start0 = background_rng.randrange(2_000, REFERENCE_LENGTH - FRAGMENT_LENGTH - 2_000)
        if DELETION_START0 - 10_000 <= start0 <= DELETION_END0 + 10_000:
            continue
        if start0 in seen:
            continue
        seen.add(start0)
        background_starts.append(start0)

    # Reference-haplotype pairs tile the same 2 kb window in both fixtures.
    # The positive sample uses every other start; the reference control uses all.
    all_local_starts = [
        DELETION_START0 - 1_000 + (index * 2_000 // CONTROL_REFERENCE_PAIRS)
        for index in range(CONTROL_REFERENCE_PAIRS)
    ]
    write_sam(
        out / "positive.sam",
        reference,
        "positive_fixture",
        all_local_starts[::2],
        background_starts,
        POSITIVE_DELETION_PAIRS,
    )
    write_sam(
        out / "reference_control.sam",
        reference,
        "reference_control",
        all_local_starts,
        background_starts,
        0,
    )

    truth = {
        "purpose": "synthetic_engineering_positive_control_only",
        "scientific_claims": "none",
        "coordinate_system": "0-based half-open for start0/end0",
        "reference": {
            "contig": CONTIG,
            "length_bp": REFERENCE_LENGTH,
            "seed": SEED,
        },
        "positive_sample": {
            "name": "positive_fixture",
            "genotype_design": "approximately_heterozygous_reference_and_deletion_molecules",
            "deletion_pairs": POSITIVE_DELETION_PAIRS,
            "reference_pairs_near_locus": POSITIVE_REFERENCE_PAIRS,
            "background_pairs": BACKGROUND_PAIRS,
        },
        "reference_control": {
            "name": "reference_control",
            "deletion_pairs": 0,
            "reference_pairs_near_locus": CONTROL_REFERENCE_PAIRS,
            "background_pairs": BACKGROUND_PAIRS,
        },
        "deletion": {
            "contig": CONTIG,
            "start0": DELETION_START0,
            "end0": DELETION_END0,
            "length_bp": DELETION_END0 - DELETION_START0,
            "deleted_interval_1based_closed": [
                DELETION_START0 + 1,
                DELETION_END0,
            ],
            "expected_vcf_pos": DELETION_START0,
            "expected_vcf_end": DELETION_END0,
            "expected_vcf_svlen": -(DELETION_END0 - DELETION_START0),
            "supporting_alignment_cigar_pattern": "<left>M600D<right>M",
            "supporting_read_length": READ_LENGTH,
            "left_anchor_lengths_bp": [40, 110],
        },
        "generation_note": (
            "SAM alignments are generated directly from deterministic synthetic "
            "haplotypes; this fixture does not use a read aligner."
        ),
    }
    (out / "truth.json").write_text(
        json.dumps(truth, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (out / "SOURCE.txt").write_text(
        "All sequence and alignments in this directory are synthetic.\n"
        "No real sequencing data are read or transferred.\n"
        "The positive SAM has 100 deletion-bearing read pairs with a 600D CIGAR;\n"
        "the reference control has no deletion-bearing pairs.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
