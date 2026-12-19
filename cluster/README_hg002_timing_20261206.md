# HG002 NovaSeq timing pilot

Job `1726024` started on 19 December after independent review for timing only.
The scheduler script SHA-256 matched the reviewed file
`7a566cf7f954fa417356d7a04ca33fc221445a9ed770311e7ba13114dd875df6`.
The sampler checks native CRC32C functionality but does not pin its interpreter
binary. Keep the sbatch and
`sample_hg002_fastq_pairs_20261206.py` together in the Slurm submission
directory. The job copies the sampler from `SLURM_SUBMIT_DIR` and checks its
SHA256. Use the default cluster Python 3.12 environment at launch.

## Feasibility

On SCC, setup_20261205_attempt03 reported COMPLETE for job 1659961.
The attempt02 runner matched the local SHA256. Both FASTQ sizes matched
the pins. The receipts and log directory existed. Scratch showed 32 TiB
free across the file system. Check the project quota separately.
The pilot requires 32 GiB free and requests 8 CPUs, 64 GiB and two hours
on amd_256M. These are estimates. The partition has sufficient node capacity.

The staged CRC32C extension loads under Python 3.12. The celllines Python
3.13 interpreter falls back to a Python byte loop. The pilot captures a
separate interpreter before activation and tests native CRC32C before
sampling. It keeps celllines for tool identity and alignment.
The sampler hashes all 52,298,379,117 compressed bytes in 8 MiB blocks.
At 100 MiB/s this pass alone takes about 499 seconds. Python parses and
compresses only the first 1,000,000 ordered pairs. The pilot does not
validate pair order beyond this prefix.

## Scope and results

The production runner requires full inputs and production ownership.
The pilot copies its setup checks, read group and alignment commands.
It checks the frozen runner digest and uses separate sample paths.
It never takes the production claim or writes a production completion marker.

Inspect `/scratch/igorno-alignssl-del-pilot/timing_20261206.<job_id>`.
Each job requires a new directory. Treat missing or nonzero exit.tsv
as incomplete. Check outputs.sha256 from that directory. sample.json
records source and sample hashes. The job checks sample hashes before and
after BWA, checks the BAM header and requires two million primary records.
Keep partial runs for review.

timing.tsv gives whole seconds for each successful stage. Divide one
million by bwa_sort seconds for pairs per second. Keep verify_and_sample
separate. Setup checks and final count checks fall outside the timed stages.
The prefix can bias throughput. A full sort can spill to disk and the
production workflow also copies and validates all input. Do not use a
linear projection as a wall time guarantee.

Run local checks from the repo root with
`python3 -m pytest -q tests/test_hg002_timing_pilot.py tests/test_hg002_alignment_workflow.py`.
