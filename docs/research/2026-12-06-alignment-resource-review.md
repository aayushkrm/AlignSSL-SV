# Alignment resource and acceptance review

6 December 2026. An independent reviewer was requested as `gpt-6.1-terra`
with high effort; backend routing is not independently attested. This is a
review of the committed attempt02 workflow, not an alignment result.

The 355,791,257 pairs have not been timed through BWA. The 8-CPU, 64-GiB,
24-hour request may work, but completion within that limit is unverified.
The runner uses six BWA threads and several additional full-file phases.
Alignment alone would need 4,118 pairs/s to fit 24 hours; with six hours for
all other phases it would need 5,491 pairs/s. These are arithmetic thresholds,
not measured throughput. Obtain a representative bounded timing and storage
measurement before selecting the full-run time limit. Account for validation,
sort, duplicate marking, indexing, checksums and a substantial margin.

The script digest identifies scheduler-stored script bytes, not the effective
Slurm allocation. A time override changes the allocation without changing those
bytes; an increased CPU allocation alone does not increase the fixed BWA
thread count and violates the runner's eight-CPU check. Capture submission
options and effective scheduler allocation in addition to the script digest.
Check user quota and workspace expiry as well as filesystem free space.

Before interpreting a completed BAM, require full-read integrity, primary
read counts, reference dictionary and sample fingerprint checks; record
mapping, proper-pair, duplication and depth metrics. The pair-order receipt
does not establish sample identity. Confirm that the single read group and
library description match the input, and retain the documented policy that
duplicates are marked, not removed; optical duplicates are not separately
classified. The 107.45 billion raw bases suggest about 35x against a 3.1 Gb
denominator, not measured usable coverage.

Job `1659961` was still running during this review. A successful terminal
status, matching status job ID, artifact and workflow hashes and runtime
identity checks remain required before its output can support alignment.
Preserve failed runs and use the scheduler-verified recovery procedure for
claims; the documented same-user filesystem trust limitation remains.
