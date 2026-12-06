# HG002 NovaSeq alignment preparation

This packet prepares the pinned NCBI GRCh38 no-alt analysis reference and BWA-MEM 0.7.18 in `/scratch/igorno-alignssl-del-pilot/setup_20261205`. It also contains a separate alignment sbatch file for a later, explicit submission.

The setup sbatch downloads the official NCBI FASTA once, verifies the NCBI `md5checksums.txt` entry, records local SHA256 values, builds BWA from the official `v0.7.18` tag, and creates BWA and samtools reference indexes. It does not read or align the HG002 FASTQs.

The alignment sbatch requests 8 CPUs, 64 GiB RAM, 24 hours, and at least 250 GiB free scratch. It validates both staged FASTQ receipts and rechecks file SHA256, CRC32C, and gzip integrity. It uses one fixed read group, coordinate sorting, `samtools fixmate`, and `samtools markdup`. It writes a fresh run directory and retains partial outputs on failure.

Current setup authorization covers the reference and toolchain job. The alignment sbatch is prepared only; it must not be submitted as part of this setup.
