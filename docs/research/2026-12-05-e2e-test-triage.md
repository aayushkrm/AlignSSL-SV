# End-to-end test failure triage

A worker's full-suite run in a temporary dependency environment reported
1,490 passed, 49 skipped and one failure: the existing
`tests/test_scripts_as_pytest.py::test_end_to_end_pipeline` reported accuracy
0.667 against a 0.7 gate. The uncommitted VCF primitive is not imported by
that test. The test trains a seeded model on a small synthetic dataset; its
nominal held-out split has three examples, if all intended negatives are
generated. This is a coarse gate, but a single observed failure does not
establish variability or its cause.

A separate agent's targeted rerun with `/usr/local/bin/pytest` skipped because
that interpreter lacks PyTorch. It therefore did not reproduce or resolve the
failure. The full-suite result is not a clean pass. Preserve the threshold and
investigate in the original environment if this historical pipeline becomes
relevant; do not infer a regression from the VCF code without further evidence.

The VCF worker subsequently reported a second full-suite run in its temporary
environment: 1,492 passed, 49 skipped and the same end-to-end test failed at
0.667. This is a second report in that environment, not an independent rerun
in the dependency-limited local interpreter.
