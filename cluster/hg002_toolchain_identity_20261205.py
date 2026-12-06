#!/usr/bin/env python3
"""Capture and verify binary and runtime-library identities for the HG002 workflow."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Callable


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def runtime_libraries(path: Path) -> dict[str, str]:
    """Return resolved dynamic-library paths and digests reported by Linux ldd."""
    result = subprocess.run(
        ["ldd", str(path)], capture_output=True, text=True, check=False
    )
    output = result.stdout + result.stderr
    if result.returncode != 0:
        raise RuntimeError(f"ldd failed for {path}: {output.strip()}")
    if "not a dynamic executable" in output or "statically linked" in output:
        return {}

    libraries: set[Path] = set()
    for line in output.splitlines():
        if "=>" in line:
            rhs = line.split("=>", 1)[1].strip()
            if rhs.startswith("not found"):
                raise RuntimeError(f"unresolved runtime library for {path}: {line.strip()}")
            candidate = rhs.split()[0]
            if candidate.startswith("/"):
                libraries.add(Path(candidate).resolve(strict=True))
        else:
            candidate = line.strip().split()[0] if line.strip() else ""
            if candidate.startswith("/"):
                libraries.add(Path(candidate).resolve(strict=True))

    return {str(library): sha256_file(library) for library in sorted(libraries)}


def capture_binary(path: Path) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_file() or not os.access(resolved, os.X_OK):
        raise ValueError(f"tool is not an executable regular file: {resolved}")
    return {
        "path": str(resolved),
        "sha256": sha256_file(resolved),
        "runtime_libraries": runtime_libraries(resolved),
    }


def capture_module(module_name: str, distribution_name: str | None = None) -> dict:
    spec = importlib.util.find_spec(module_name)
    if spec is None or spec.origin is None or spec.origin in {"built-in", "frozen"}:
        raise ValueError(f"Python module has no file-backed origin: {module_name}")
    origin = Path(spec.origin).resolve(strict=True)
    distribution_name = distribution_name or module_name.replace("_", "-")
    distribution = importlib.metadata.distribution(distribution_name)

    # A package entry point can be Python code that imports a separate native
    # extension. Hash the installed package files and record the shared
    # libraries of each extension, rather than treating __init__.py as the
    # complete runtime identity.
    package_dir = origin.parent if origin.name == "__init__.py" else None
    package_files: set[Path] = {origin}
    if package_dir is not None:
        for item in distribution.files or ():
            candidate = Path(distribution.locate_file(item))
            try:
                resolved = candidate.resolve(strict=True)
            except FileNotFoundError:
                continue
            if resolved.is_file() and package_dir in resolved.parents:
                package_files.add(resolved)
        # Include files that were added or changed after installation and are
        # therefore absent from the distribution RECORD.
        for candidate in package_dir.rglob("*"):
            if candidate.is_symlink() or not candidate.is_file():
                continue
            if candidate.suffix == ".pyc" or "__pycache__" in candidate.parts:
                continue
            package_files.add(candidate.resolve(strict=True))

    file_hashes: dict[str, str] = {}
    native_extensions: dict[str, dict] = {}
    resolved_libraries: dict[str, str] = {}
    for path in sorted(package_files):
        key = str(path.relative_to(package_dir)) if package_dir else path.name
        file_hashes[key] = sha256_file(path)
        if ".so" not in path.name:
            continue
        libraries = runtime_libraries(path)
        native_extensions[key] = {
            "path": str(path),
            "sha256": file_hashes[key],
            "runtime_libraries": libraries,
        }
        for library, digest in libraries.items():
            previous = resolved_libraries.setdefault(library, digest)
            if previous != digest:
                raise ValueError(f"runtime library changed during capture: {library}")

    return {
        "module": module_name,
        "distribution": distribution_name,
        "version": distribution.version,
        "path": str(origin),
        "sha256": sha256_file(origin),
        "files": file_hashes,
        "native_extensions": native_extensions,
        "runtime_libraries": resolved_libraries,
    }


def capture_identity(
    binaries: dict[str, Path], modules: dict[str, str]
) -> dict:
    return {
        "schema_version": 2,
        "captured_utc": subprocess.run(
            ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
        "python_executable": str(Path(sys.executable).resolve(strict=True)),
        "binaries": {name: capture_binary(path) for name, path in binaries.items()},
        "python_modules": {
            name: capture_module(name, distribution)
            for name, distribution in modules.items()
        },
    }


def verify_identity(
    expected: dict, binaries: dict[str, Path], modules: dict[str, str]
) -> dict:
    observed = capture_identity(binaries, modules)
    mismatches: list[str] = []
    if expected.get("schema_version") != 2:
        mismatches.append("unsupported identity schema")
    if expected.get("python_executable") != observed["python_executable"]:
        mismatches.append("Python executable path differs from setup")
    for section in ("binaries", "python_modules"):
        expected_items = expected.get(section, {})
        observed_items = observed[section]
        if set(expected_items) != set(observed_items):
            mismatches.append(f"{section} names differ from setup")
            continue
        for name, current in observed_items.items():
            if expected_items[name] != current:
                mismatches.append(f"{section}.{name} identity differs from setup")
    if mismatches:
        raise ValueError("; ".join(mismatches))
    return observed


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=False, exist_ok=True)
    tmp = path.with_name(path.name + f".part.{os.getpid()}")
    with tmp.open("x", encoding="utf-8") as target:
        json.dump(payload, target, indent=2, sort_keys=True)
        target.write("\n")
    os.replace(tmp, path)


def read_path_options(args: argparse.Namespace) -> dict[str, Path]:
    return {
        "bwa": Path(args.bwa),
        "samtools": Path(args.samtools),
        "cc": Path(args.cc),
        "python3": Path(args.python3),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("capture", "verify"):
        sub = subparsers.add_parser(name)
        sub.add_argument("--bwa", required=True)
        sub.add_argument("--samtools", required=True)
        sub.add_argument("--cc", required=True)
        sub.add_argument("--python3", required=True)
        sub.add_argument("--python-module", action="append", default=[])
        sub.add_argument("--output", type=Path, required=True)
        if name == "verify":
            sub.add_argument("--manifest", type=Path, required=True)

    describe = subparsers.add_parser("describe-binary")
    describe.add_argument("--binary", type=Path, required=True)
    describe.add_argument("--output", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.command == "describe-binary":
        write_json(args.output, capture_binary(args.binary))
        return 0

    binaries = read_path_options(args)
    modules = {name: name.replace("_", "-") for name in args.python_module}
    if args.command == "capture":
        payload = capture_identity(binaries, modules)
    else:
        expected = json.loads(args.manifest.read_text(encoding="utf-8"))
        payload = verify_identity(expected, binaries, modules)
        payload["status"] = "PASS"
    write_json(args.output, payload)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"tool identity check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
