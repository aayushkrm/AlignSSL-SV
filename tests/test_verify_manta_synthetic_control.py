"""Strict synthetic Manta VCF verification and adversarial input checks."""

import gzip
import json
import subprocess
import sys

import pytest

from analysis.verify_manta_synthetic_control import DEFAULT_PATHS, verify_run
import analysis.verify_manta_synthetic_control as verifier


def _read_gzip_lines(path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return handle.read().splitlines()


def _write_gzip_lines(path, lines):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(lines) + "\n")


def _copied_inputs(tmp_path):
    truth_path = tmp_path / "truth.json"
    truth_path.write_text(DEFAULT_PATHS["truth"].read_text(encoding="utf-8"), encoding="utf-8")
    paths = {"truth": truth_path}
    for name in (
        "positive_candidate",
        "positive_scored",
        "reference_candidate",
        "reference_scored",
    ):
        copied = tmp_path / (name + ".vcf.gz")
        _write_gzip_lines(copied, _read_gzip_lines(DEFAULT_PATHS[name]))
        paths[name] = copied
    return paths


def _verify(paths):
    return verify_run(
        truth_path=paths["truth"],
        positive_candidate_path=paths["positive_candidate"],
        positive_scored_path=paths["positive_scored"],
        reference_candidate_path=paths["reference_candidate"],
        reference_scored_path=paths["reference_scored"],
    )


def _data_rows(lines):
    return [index for index, line in enumerate(lines) if line and not line.startswith("#")]


def test_retained_run02_outputs_pass_strict_independent_checks():
    report = verify_run()

    assert report["status"] == "PASS"
    assert report["reference_reconstructed_from_truth_seed"]
    assert any("metadata assertion" in limitation for limitation in report["limitations"])
    for name in ("positive_candidate", "positive_scored"):
        output = report["outputs"][name]
        assert output["status"] == "PASS"
        assert output["record_count"] == 1
        assert output["sequence_equivalent_to_planted_deletion"]
        assert output["literal_deletion_length_bp"] == 600
        assert output["reported_svlen"] == "-600"
        assert output["reported_end"] == "100600"
    assert report["outputs"]["positive_scored"]["filter"] == "PASS"
    assert report["outputs"]["positive_scored"]["genotype"] == "0/1"
    for name in ("reference_candidate", "reference_scored"):
        assert report["outputs"][name]["empty_reference_only_output"]
        assert report["outputs"][name]["record_count"] == 0


@pytest.mark.parametrize("output_name", ["positive_candidate", "positive_scored"])
def test_positive_alt_mismatch_fails_sequence_equivalence(tmp_path, output_name):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths[output_name])
    index = _data_rows(lines)[0]
    fields = lines[index].split("\t")
    fields[4] = "C" if fields[4] != "C" else "A"
    lines[index] = "\t".join(fields)
    _write_gzip_lines(paths[output_name], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert not report["outputs"][output_name]["sequence_equivalent_to_planted_deletion"]
    assert any(output_name + ": ALT does not equal" in error for error in report["errors"])


def test_scored_wrong_svlen_fails(tmp_path):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths["positive_scored"])
    index = _data_rows(lines)[0]
    lines[index] = lines[index].replace("SVLEN=-600", "SVLEN=-599")
    _write_gzip_lines(paths["positive_scored"], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert any("INFO/SVLEN" in error for error in report["errors"])


def test_candidate_wrong_end_fails(tmp_path):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths["positive_candidate"])
    index = _data_rows(lines)[0]
    lines[index] = lines[index].replace("END=100600", "END=100599")
    _write_gzip_lines(paths["positive_candidate"], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert any("INFO/END" in error for error in report["errors"])


@pytest.mark.parametrize(
    "filter_value,genotype,expected_issue",
    [
        ("LowQual", "0/1", "scored FILTER is not PASS"),
        ("PASS", "0/0", "GT must be exactly 0/1"),
        ("PASS", "1/1", "GT must be exactly 0/1"),
        ("PASS", "./1", "GT must be exactly 0/1"),
        ("PASS", "1/0", "GT must be exactly 0/1"),
        ("PASS", "0|1", "GT must be exactly 0/1"),
    ],
)
def test_scored_filter_or_genotype_mismatch_fails(
    tmp_path, filter_value, genotype, expected_issue
):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths["positive_scored"])
    index = _data_rows(lines)[0]
    fields = lines[index].split("\t")
    fields[6] = filter_value
    sample_values = fields[9].split(":")
    sample_values[0] = genotype
    fields[9] = ":".join(sample_values)
    lines[index] = "\t".join(fields)
    _write_gzip_lines(paths["positive_scored"], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert any(expected_issue in error for error in report["errors"])


def test_any_reference_control_record_fails_even_if_not_the_planted_call(tmp_path):
    paths = _copied_inputs(tmp_path)
    candidate = _read_gzip_lines(paths["positive_candidate"])
    control = _read_gzip_lines(paths["reference_candidate"])
    control.append(candidate[_data_rows(candidate)[0]])
    _write_gzip_lines(paths["reference_candidate"], control)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert report["outputs"]["reference_candidate"]["record_count"] == 1
    assert any(
        "reference-only control must have zero records" in error
        for error in report["errors"]
    )


def test_duplicate_positive_record_is_ambiguous_and_fails(tmp_path):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths["positive_candidate"])
    row = lines[_data_rows(lines)[0]]
    lines.append(row)
    _write_gzip_lines(paths["positive_candidate"], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert report["outputs"]["positive_candidate"]["record_count"] == 2
    assert any("expected exactly one positive record" in error for error in report["errors"])


@pytest.mark.parametrize(
    "mutation,expected_issue",
    [
        ("multiallelic", "multi-allelic ALT is ambiguous"),
        ("duplicate_info", "duplicate INFO key SVLEN"),
        ("duplicate_header", "duplicate #CHROM header"),
    ],
)
def test_malformed_or_ambiguous_vcf_fails_closed(tmp_path, mutation, expected_issue):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths["positive_candidate"])
    row_index = _data_rows(lines)[0]
    if mutation == "multiallelic":
        fields = lines[row_index].split("\t")
        fields[4] = fields[4] + ",<DEL>"
        lines[row_index] = "\t".join(fields)
    elif mutation == "duplicate_info":
        fields = lines[row_index].split("\t")
        fields[7] += ";SVLEN=-600"
        lines[row_index] = "\t".join(fields)
    else:
        header_index = next(i for i, line in enumerate(lines) if line.startswith("#CHROM\t"))
        lines.insert(header_index + 1, lines[header_index])
    _write_gzip_lines(paths["positive_candidate"], lines)

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert any(expected_issue in error for error in report["errors"])


def test_internally_inconsistent_truth_fails_closed(tmp_path):
    paths = _copied_inputs(tmp_path)
    truth = json.loads(paths["truth"].read_text(encoding="utf-8"))
    truth["deletion"]["length_bp"] = 599
    paths["truth"].write_text(json.dumps(truth), encoding="utf-8")

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert "truth: truth deletion length disagrees with start0/end0" in report["errors"]


def test_truncated_or_non_gzip_vcf_fails_closed(tmp_path):
    paths = _copied_inputs(tmp_path)
    paths["positive_candidate"].write_bytes(b"not a gzip stream")

    report = _verify(paths)

    assert report["status"] == "FAIL"
    assert any("cannot read gzip VCF" in error for error in report["errors"])


@pytest.mark.parametrize("output_name", [
    "positive_candidate", "positive_scored", "reference_candidate", "reference_scored",
])
def test_missing_all_required_vcf_metadata_fails(tmp_path, output_name):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths[output_name])
    lines = [line for line in lines if not line.startswith("##")
             or line.startswith("##fileformat=")]
    _write_gzip_lines(paths[output_name], lines)
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any(output_name + ": contig declarations" in issue for issue in report["errors"])


@pytest.mark.parametrize("output_name", [
    "positive_candidate", "positive_scored", "reference_candidate", "reference_scored",
])
@pytest.mark.parametrize("mutation,expected", [
    ("missing_contig", "contig declarations"),
    ("wrong_contig_length", "contig length"),
    ("duplicate_contig", "duplicate contig/chrFixture"),
    ("missing_end", "missing INFO/END"),
    ("malformed_end", "malformed INFO header"),
    ("wrong_end_type", "INFO/END header has wrong"),
    ("wrong_end_number", "INFO/END header has wrong"),
    ("duplicate_end", "duplicate INFO/END"),
    ("missing_svlen", "missing INFO/SVLEN"),
    ("wrong_svlen_type", "INFO/SVLEN header has wrong"),
    ("missing_svtype", "missing INFO/SVTYPE"),
    ("wrong_svtype_type", "INFO/SVTYPE header has wrong"),
])
def test_header_metadata_is_required_and_consistent(tmp_path, output_name, mutation, expected):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths[output_name])
    kind = {
        "missing_contig": "##contig=",
        "wrong_contig_length": "##contig=",
        "duplicate_contig": "##contig=",
        "missing_end": "##INFO=<ID=END,",
        "malformed_end": "##INFO=<ID=END,",
        "wrong_end_type": "##INFO=<ID=END,",
        "wrong_end_number": "##INFO=<ID=END,",
        "duplicate_end": "##INFO=<ID=END,",
        "missing_svlen": "##INFO=<ID=SVLEN,",
        "wrong_svlen_type": "##INFO=<ID=SVLEN,",
        "missing_svtype": "##INFO=<ID=SVTYPE,",
        "wrong_svtype_type": "##INFO=<ID=SVTYPE,",
    }[mutation]
    index = next(i for i, line in enumerate(lines) if line.startswith(kind))
    if mutation.startswith("missing_"):
        del lines[index]
    elif mutation.startswith("duplicate_"):
        lines.insert(index, lines[index])
    elif mutation == "wrong_contig_length":
        lines[index] = lines[index].replace("length=200000", "length=1")
    elif mutation == "malformed_end":
        lines[index] = lines[index].replace("Number=1,", "Number,", 1)
    elif mutation == "wrong_end_number":
        lines[index] = lines[index].replace("Number=1", "Number=2", 1)
    elif mutation == "wrong_svtype_type":
        lines[index] = lines[index].replace("Type=String", "Type=Integer", 1)
    else:
        lines[index] = lines[index].replace("Type=Integer", "Type=String", 1)
    _write_gzip_lines(paths[output_name], lines)
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any(output_name + ": " + expected in issue for issue in report["errors"])


@pytest.mark.parametrize("output_name", ["positive_scored", "reference_scored"])
@pytest.mark.parametrize("mutation,expected", [
    ("missing", "missing FORMAT/GT"),
    ("wrong_number", "FORMAT/GT header has wrong"),
    ("wrong_type", "FORMAT/GT header has wrong"),
    ("duplicate", "duplicate FORMAT/GT"),
])
def test_scored_gt_header_declaration(tmp_path, output_name, mutation, expected):
    paths = _copied_inputs(tmp_path)
    lines = _read_gzip_lines(paths[output_name])
    index = next(i for i, line in enumerate(lines) if line.startswith("##FORMAT=<ID=GT,"))
    if mutation == "missing":
        del lines[index]
    elif mutation == "duplicate":
        lines.insert(index, lines[index])
    elif mutation == "wrong_number":
        lines[index] = lines[index].replace("Number=1", "Number=2", 1)
    else:
        lines[index] = lines[index].replace("Type=String", "Type=Integer", 1)
    _write_gzip_lines(paths[output_name], lines)
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any(expected in issue for issue in report["errors"])


@pytest.mark.parametrize("field,value", [
    ("coordinate_system", None),
    ("coordinate_system", "1-based closed"),
    ("deletion_pairs", None),
    ("deletion_pairs", 20),
    ("deletion_pairs", False),
    ("deletion_pairs", "0"),
])
def test_truth_composition_and_coordinate_metadata_fail_closed(tmp_path, field, value):
    paths = _copied_inputs(tmp_path)
    truth = json.loads(paths["truth"].read_text(encoding="utf-8"))
    target = truth if field == "coordinate_system" else truth["reference_control"]
    if value is None:
        del target[field]
    else:
        target[field] = value
    paths["truth"].write_text(json.dumps(truth), encoding="utf-8")
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any(field in issue for issue in report["errors"])


@pytest.mark.parametrize("value", [None, 0, -1, False, "20"])
def test_positive_deletion_pairs_must_be_a_positive_integer(tmp_path, value):
    paths = _copied_inputs(tmp_path)
    truth = json.loads(paths["truth"].read_text(encoding="utf-8"))
    if value is None:
        del truth["positive_sample"]["deletion_pairs"]
    else:
        truth["positive_sample"]["deletion_pairs"] = value
    paths["truth"].write_text(json.dumps(truth), encoding="utf-8")
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any("positive_sample.deletion_pairs" in issue for issue in report["errors"])


@pytest.mark.parametrize("field", ["POS", "END", "SVLEN", "seed"])
def test_5000_digit_integers_fail_as_json_without_traceback(tmp_path, field):
    paths = _copied_inputs(tmp_path)
    digits = "9" * 5000
    if field == "seed":
        original = paths["truth"].read_text(encoding="utf-8")
        paths["truth"].write_text(
            original.replace('"seed": 530055', '"seed": ' + digits), encoding="utf-8"
        )
        cli_option = "--truth"
        changed_path = paths["truth"]
        expected = "truth"
    else:
        changed_path = paths["positive_candidate"]
        lines = _read_gzip_lines(changed_path)
        index = _data_rows(lines)[0]
        columns = lines[index].split("\t")
        if field == "POS":
            columns[1] = digits
        elif field == "END":
            columns[7] = columns[7].replace("END=100600", "END=" + digits)
        else:
            columns[7] = columns[7].replace("SVLEN=-600", "SVLEN=-" + digits)
        lines[index] = "\t".join(columns)
        _write_gzip_lines(changed_path, lines)
        cli_option = "--positive-candidate"
        expected = field

    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any(expected in issue for issue in report["errors"])

    result = subprocess.run(
        [sys.executable, verifier.__file__, cli_option, str(changed_path)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 1
    cli_report = json.loads(result.stdout)
    assert cli_report["status"] == "FAIL"
    assert any(expected in issue for issue in cli_report["errors"])
    assert "Traceback" not in result.stderr


def test_duplicate_truth_key_fails_closed(tmp_path):
    paths = _copied_inputs(tmp_path)
    original = paths["truth"].read_text(encoding="utf-8")
    paths["truth"].write_text(original.replace(
        '"deletion_pairs": 0', '"deletion_pairs": 20, "deletion_pairs": 0'
    ), encoding="utf-8")
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any("duplicate key deletion_pairs" in issue for issue in report["errors"])


def test_corrupt_deflate_yields_failure_report_and_cli_exit_one(tmp_path):
    paths = _copied_inputs(tmp_path)
    # A gzip header followed by a DEFLATE block with reserved block type 3.
    paths["positive_candidate"].write_bytes(
        bytes.fromhex("1f8b08000000000000ff06")
    )
    report = _verify(paths)
    assert report["status"] == "FAIL"
    assert any("cannot read gzip VCF" in issue for issue in report["errors"])

    result = subprocess.run(
        [sys.executable, verifier.__file__, "--positive-candidate",
         str(paths["positive_candidate"])],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 1
    assert json.loads(result.stdout)["status"] == "FAIL"
    assert "Traceback" not in result.stderr
