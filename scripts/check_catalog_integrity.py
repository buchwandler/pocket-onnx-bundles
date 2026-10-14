#!/usr/bin/env python3
"""Validate integrity metadata in the Pocket bundle catalog."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "bundles.json"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _read_json(path: Path, label: str, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: unable to read valid JSON ({exc})")
        return None


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    args = parser.parse_args()
    catalog = _read_json(args.catalog, "bundle catalog", [])
    errors: list[str] = []
    null_size = 0
    null_sha256 = 0
    artifact_count = 0

    if not isinstance(catalog, dict) or not isinstance(catalog.get("bundles"), dict):
        errors.append("bundle catalog: bundles must be an object")
    else:
        for bundle_id, bundle in catalog["bundles"].items():
            if not isinstance(bundle, dict) or not isinstance(bundle.get("artifacts"), list):
                errors.append(f"{bundle_id}: artifacts must be an array")
                continue
            for index, artifact in enumerate(bundle["artifacts"]):
                artifact_count += 1
                label = f"{bundle_id}.artifacts[{index}]"
                fmt = artifact.get("format")
                if not isinstance(fmt, str) or not fmt.strip():
                    errors.append(f"{label}: format must be a non-empty string")
                size = artifact.get("size")
                if size is None:
                    null_size += 1
                if not _is_positive_int(size):
                    errors.append(f"{label}: size must be a positive integer")
                sha256 = artifact.get("sha256")
                if sha256 is None:
                    null_sha256 += 1
                if not isinstance(sha256, str) or SHA256_RE.fullmatch(sha256) is None:
                    errors.append(f"{label}: sha256 must be 64 lowercase hexadecimal characters")

    if errors:
        print("Catalog integrity check failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"Catalog integrity check passed: bundle_artifacts={artifact_count} "
        f"null_size={null_size} null_sha256={null_sha256}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
