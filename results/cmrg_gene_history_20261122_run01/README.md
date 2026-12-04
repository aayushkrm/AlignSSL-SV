# HGNC follow-up for the CMRG gene roster

The frozen protocol in commit `49da3b4` checks the 13 symbols unresolved
by exact GENCODE v46 name. The retained [receipt](receipt.json) records the
HGNC response URLs, response hashes, selected fields, matching GENCODE
intervals, and hashes of the script and prior receipt. The eight resolved
names are CIRH1A, CYP2G1P, DYX1C1, HEATR2, TCEB3C, TMEM5, TMEM8A, and
TTC37. Five remain unplaced: CCL3L1, CCL4L1, GSTT1, PRSS3P2, and TAS2R45.

The latter five have current approved HGNC records but no exact-name match in
the frozen annotation; the registered follow-up does not authorize placing
them by an alternative reference or an unverified alias. The receipt stores
selected response fields and hashes, not the complete raw HGNC responses.
HGNC is a live service, so a later repeat may yield changed response hashes.

This is an annotation audit, not a variant result. The eight additional
placements have not yet been incorporated into a new frozen BED, and the
five remaining genes must be explicitly excluded from the pilot territory
unless a separately specified and validated mapping is established.
