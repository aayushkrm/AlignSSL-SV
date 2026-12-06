#!/usr/bin/env bash

verify_scheduler_script_digest() {
  local job_id="$1"
  local staged_script="$2"
  local checksum_manifest="$3"
  local relative_script="$4"
  local expected staged_actual scheduler_actual

  [[ "$job_id" =~ ^[0-9]+$ ]] || {
    echo "invalid Slurm job id for script verification: $job_id" >&2
    return 2
  }
  [[ -f "$staged_script" && ! -L "$staged_script" ]] || {
    echo "staged Slurm script is missing or not a regular file: $staged_script" >&2
    return 2
  }
  [[ -f "$checksum_manifest" ]] || {
    echo "workflow checksum manifest is missing: $checksum_manifest" >&2
    return 2
  }

  expected=$(awk -v path="$relative_script" \
    '$2 == path { count++; digest = $1 } END { if (count != 1) exit 1; print digest }' \
    "$checksum_manifest") || {
      echo "expected exactly one staged checksum for $relative_script" >&2
      return 2
    }
  local staged_sum
  staged_sum=$(sha256sum "$staged_script") || return 2
  staged_actual=${staged_sum%% *}
  if [[ "$staged_actual" != "$expected" ]]; then
    echo "staged Slurm script differs from its workflow checksum: $relative_script" >&2
    return 1
  fi

  local scheduler_sum
  scheduler_sum=$(
    set -o pipefail
    scontrol write batch_script "$job_id" - | sha256sum
  ) || {
    echo "could not read scheduler-stored script for job $job_id" >&2
    return 2
  }
  scheduler_actual=${scheduler_sum%% *}
  if [[ "$scheduler_actual" != "$expected" ]]; then
    echo "scheduler-stored script digest differs from staged checksum for job $job_id" >&2
    return 1
  fi

  printf 'scheduler_script_sha256\t%s\t%s\n' "$job_id" "$scheduler_actual"
}
