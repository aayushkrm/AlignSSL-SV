# BWA rebuild comparison

Job `1657510` completed in 29 seconds with exit 0. It archived the pinned
BWA source commit, rebuilt it in a fresh directory, stripped debug information
and removed the build-ID section from both the original and rebuilt binaries.
The resulting binaries matched byte-for-byte. The recorded full and stripped
SHA-256 digests and build log are retained here.

This supports reproducibility of the executable code under this compiler and
runtime environment. It does not prove that the existing index was created by
that binary, establish independent reference truth, or pin future dynamic
library contents. The earlier alignment-workflow review remains applicable.
