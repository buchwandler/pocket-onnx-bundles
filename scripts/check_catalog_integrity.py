#!/usr/bin/env python3
"""Validate integrity metadata in the Pocket bundle and prompt catalogs."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "bundles.json"
DEFAULT_PROMPT_CATALOG = ROOT / "catalog" / "voice-prompts.json"
DEFAULT_PROMPT_SOURCE = ROOT / "catalog" / "voice-prompts-source.json"
DEFAULT_LICENSE_RULES = ROOT / "catalog" / "voice-prompt-licenses.json"
SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ALLOWED_LICENSES = {"CC0-1.0", "CC-BY-4.0", "CC-BY-NC-4.0", "NOASSERTION"}
PROMPT_FIELDS = {
    "id",
    "dataset",
    "variant",
    "base_id",
    "format",
    "source_path",
    "source_repository",
    "source_revision",
    "url",
    "size",
    "sha256",
    "license",
    "license_note",
    "license_evidence",
    "metadata",
}


def _read_json(path: Path, label: str, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: unable to read valid JSON ({exc})")
        return None


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _safe_relative_path(value: object) -> bool:
    if not isinstance(value, str) or not value or value.startswith("/") or "\\" in value:
        return False
    if re.match(r"^[A-Za-z]:", value):
        return False
    return all(part not in {"", ".", ".."} for part in value.split("/"))


def _license_policy(policy: object, errors: list[str]):
    error_count = len(errors)
    if not isinstance(policy, dict) or set(policy) != {
        "source_repository",
        "source_readme",
        "rules",
        "overrides",
    }:
        errors.append("license rules: unexpected or missing top-level fields")
        return None
    if policy["source_repository"] != "kyutai/tts-voices" or policy["source_readme"] != "README.md":
        errors.append("license rules: source must be kyutai/tts-voices README.md")
    rules = policy["rules"]
    overrides = policy["overrides"]
    if not isinstance(rules, list) or not isinstance(overrides, dict):
        errors.append("license rules: rules must be a list and overrides must be an object")
        return None

    prefixes: set[str] = set()
    for index, rule in enumerate(rules):
        label = f"license rules.rules[{index}]"
        if not isinstance(rule, dict) or set(rule) != {"prefix", "license", "license_note"}:
            errors.append(f"{label}: expected prefix, license, and license_note")
            continue
        prefix = rule["prefix"]
        if not isinstance(prefix, str) or not prefix.endswith("/") or not _safe_relative_path(prefix[:-1]):
            errors.append(f"{label}: unsafe directory prefix")
        elif prefix in prefixes:
            errors.append(f"{label}: duplicate prefix {prefix!r}")
        else:
            prefixes.add(prefix)
        if not isinstance(rule["license"], str) or rule["license"] not in ALLOWED_LICENSES:
            errors.append(f"{label}: unsupported license")
        if rule["license_note"] is not None and not isinstance(rule["license_note"], str):
            errors.append(f"{label}: license_note must be a string or null")

    for source_path, override in overrides.items():
        label = f"license rules.overrides[{source_path!r}]"
        if not _safe_relative_path(source_path) or not source_path.endswith(".wav"):
            errors.append(f"{label}: unsafe WAV path")
        if not isinstance(override, dict) or set(override) != {"license", "license_note"}:
            errors.append(f"{label}: expected license and license_note")
            continue
        if not isinstance(override["license"], str) or override["license"] not in ALLOWED_LICENSES:
            errors.append(f"{label}: unsupported license")
        if override["license_note"] is not None and not isinstance(override["license_note"], str):
            errors.append(f"{label}: license_note must be a string or null")

    return policy if len(errors) == error_count else None


def _license_for(source_path: str, policy: dict) -> dict | None:
    override = policy["overrides"].get(source_path)
    if override is not None:
        return override
    matches = [rule for rule in policy["rules"] if source_path.startswith(rule["prefix"])]
    if len(matches) != 1:
        return None
    return {"license": matches[0]["license"], "license_note": matches[0]["license_note"]}


def _check_prompt_catalog(
    catalog_path: Path,
    source_path: Path,
    rules_path: Path,
    errors: list[str],
) -> int:
    catalog = _read_json(catalog_path, "prompt catalog", errors)
    source_file = _read_json(source_path, "prompt source", errors)
    policy_data = _read_json(rules_path, "license rules", errors)
    policy = _license_policy(policy_data, errors) if policy_data is not None else None
    if not isinstance(catalog, dict):
        errors.append("prompt catalog: root must be an object")
        return 0
    if set(catalog) != {"schema", "kind", "source", "prompts"}:
        errors.append("prompt catalog: expected exactly schema, kind, source, and prompts")
        return 0
    if type(catalog["schema"]) is not int or catalog["schema"] != 1:
        errors.append("prompt catalog: schema must be 1")
    if catalog["kind"] != "pocket-voice-prompt-catalog":
        errors.append("prompt catalog: invalid kind")

    source = catalog["source"]
    required_source = {
        "provider",
        "repository",
        "requested_revision",
        "revision",
        "prompt_count",
        "license",
        "snapshot_note",
    }
    if not isinstance(source, dict) or set(source) != required_source:
        errors.append("prompt catalog source: unexpected or missing fields")
        return 0
    revision = source["revision"]
    if source["provider"] != "huggingface" or source["repository"] != "kyutai/tts-voices":
        errors.append("prompt catalog source: unexpected provider or repository")
    if not isinstance(source["requested_revision"], str) or not source["requested_revision"]:
        errors.append("prompt catalog source: requested_revision is required")
    if not isinstance(revision, str) or SHA1_RE.fullmatch(revision) is None:
        errors.append("prompt catalog source: revision must be a lowercase 40-character SHA")
    if source["license"] != "mixed":
        errors.append("prompt catalog source: license must be mixed")
    if source["snapshot_note"] is not None and not isinstance(source["snapshot_note"], str):
        errors.append("prompt catalog source: snapshot_note must be a string or null")
    if source_file is not None and source_file != {"schema": 1, **source}:
        errors.append("prompt source: metadata does not exactly match prompt catalog provenance")

    prompts = catalog["prompts"]
    if not isinstance(prompts, list) or not prompts:
        errors.append("prompt catalog: prompts must be a non-empty array")
        return 0
    if not _is_positive_int(source["prompt_count"]) or source["prompt_count"] != len(prompts):
        errors.append("prompt catalog source: prompt_count does not match prompts")

    ids: list[str] = []
    source_paths: set[str] = set()
    for index, prompt in enumerate(prompts):
        label = f"prompts[{index}]"
        if not isinstance(prompt, dict) or set(prompt) != PROMPT_FIELDS:
            errors.append(f"{label}: record fields do not match the prompt catalog contract")
            continue

        prompt_id = prompt["id"]
        path = prompt["source_path"]
        if not _safe_relative_path(prompt_id):
            errors.append(f"{label}: id is not a safe relative path")
        if not _safe_relative_path(path) or not path.endswith(".wav"):
            errors.append(f"{label}: source_path must be a safe relative WAV path")
        elif prompt_id != path.removesuffix(".wav"):
            errors.append(f"{label}: id must be the source path without .wav")
        if isinstance(prompt_id, str):
            ids.append(prompt_id)
        if isinstance(path, str):
            if path in source_paths:
                errors.append(f"{label}: duplicate source_path {path!r}")
            source_paths.add(path)
            dataset = path.split("/", 1)[0]
            expected_url = (
                f"https://huggingface.co/kyutai/tts-voices/resolve/{revision}/"
                f"{quote(path, safe='/')}?download=true"
            )
            if prompt["dataset"] != dataset:
                errors.append(f"{label}: dataset must be the first source path component")
            if policy is not None:
                license_rule = _license_for(path, policy)
                if license_rule is None:
                    errors.append(f"{label}: no unique checked-in license rule covers {path!r}")
                elif (
                    prompt["license"] != license_rule["license"]
                    or prompt["license_note"] != license_rule["license_note"]
                ):
                    errors.append(f"{label}: license metadata disagrees with checked-in rules")
        else:
            expected_url = ""
        if prompt["format"] != "wav":
            errors.append(f"{label}: format must be wav")
        if prompt["source_repository"] != "kyutai/tts-voices" or prompt["source_revision"] != revision:
            errors.append(f"{label}: source repository or revision does not match catalog source")
        if prompt["url"] != expected_url:
            errors.append(f"{label}: URL is not exactly derived from source revision and path")
        if not _is_positive_int(prompt["size"]):
            errors.append(f"{label}: size must be a positive integer")
        if not isinstance(prompt["sha256"], str) or SHA256_RE.fullmatch(prompt["sha256"]) is None:
            errors.append(f"{label}: sha256 must be 64 lowercase hexadecimal characters")
        if not isinstance(prompt["license"], str) or prompt["license"] not in ALLOWED_LICENSES:
            errors.append(f"{label}: unsupported license")
        if prompt["license_note"] is not None and not isinstance(prompt["license_note"], str):
            errors.append(f"{label}: license_note must be a string or null")
        if prompt["license"] == "NOASSERTION" and not prompt["license_note"]:
            errors.append(f"{label}: NOASSERTION requires an explicit license note")
        expected_evidence = (
            f"https://huggingface.co/kyutai/tts-voices/blob/{revision}/README.md"
        )
        if prompt["license_evidence"] != expected_evidence:
            errors.append(f"{label}: license evidence must link to the pinned source README")
        if not isinstance(prompt["metadata"], dict):
            errors.append(f"{label}: metadata must be an object")

        if prompt["variant"] == "enhanced":
            base_id = prompt["base_id"]
            if not isinstance(base_id, str) or not isinstance(prompt_id, str) or not prompt_id.endswith("_enhanced"):
                errors.append(f"{label}: enhanced prompt must have an _enhanced id and base_id")
            elif base_id != prompt_id.removesuffix("_enhanced"):
                errors.append(f"{label}: base_id must be the enhanced id without _enhanced")
        elif prompt["variant"] == "original":
            if prompt["base_id"] is not None or not isinstance(prompt_id, str) or prompt_id.endswith("_enhanced"):
                errors.append(f"{label}: original prompt must have a null base_id and an original id")
        else:
            errors.append(f"{label}: variant must be original or enhanced")

    if len(set(ids)) != len(ids):
        errors.append("prompt catalog: duplicate prompt IDs")
    if ids != sorted(ids):
        errors.append("prompt catalog: prompts must be sorted by id")
    id_set = set(ids)
    for prompt in prompts:
        if isinstance(prompt, dict) and prompt.get("variant") == "enhanced":
            if prompt.get("base_id") not in id_set:
                errors.append(f"prompt {prompt.get('id')!r}: enhanced base_id is not cataloged")
    return len(prompts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--prompt-catalog", type=Path, default=DEFAULT_PROMPT_CATALOG)
    parser.add_argument("--prompt-source", type=Path, default=DEFAULT_PROMPT_SOURCE)
    parser.add_argument("--license-rules", type=Path, default=DEFAULT_LICENSE_RULES)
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

    prompt_count = _check_prompt_catalog(
        args.prompt_catalog, args.prompt_source, args.license_rules, errors
    )
    if errors:
        print("Catalog integrity check failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"Catalog integrity check passed: bundle_artifacts={artifact_count} "
        f"prompt_records={prompt_count} null_size={null_size} null_sha256={null_sha256}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
