#!/usr/bin/env python3
"""Validate provenance and integrity metadata in the Pocket v2 catalog."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CATALOG = ROOT / "catalog" / "bundles.json"
DEFAULT_SOURCE = ROOT / "catalog" / "source.json"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
REVISION_RE = re.compile(r"^[0-9a-f]{40}$")
SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
REPOSITORY = "theoracleguy/pocket-tts-onnx-v2"
VOICE_REPOSITORY = "kyutai/pocket-tts"
KOKORO_REPOSITORY = "lineofflight/pocket-tts-kokoro-voices"
STATIC_ROLES = {"bundle_metadata", "tokenizer", "bos_conditioning"}
GRAPH_ROLES = {"flow_lm_main", "flow_lm_flow", "mimi_decoder", "text_conditioner"}
PROFILE = {
    "flow_lm_main": "int8",
    "flow_lm_flow": "fp32",
    "mimi_decoder": "fp32",
    "text_conditioner": "fp32",
}


def _read_json(path: Path, label: str, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{label}: unable to read valid JSON ({exc})")
        return None


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_safe_relative_path(value: object) -> bool:
    if (
        not isinstance(value, str)
        or not value
        or "\\" in value
        or value.startswith("/")
    ):
        return False
    return all(part not in {"", ".", ".."} for part in value.split("/"))


def _expected_url(repository: str, revision: str, path: str) -> str:
    repo = "/".join(quote(part, safe="") for part in repository.split("/"))
    asset = quote(path, safe="/")
    return f"https://huggingface.co/{repo}/resolve/{revision}/{asset}?download=true"



def _validate_kokoro_states(
    bundle_id: str, states: object, source: dict[str, object], errors: list[str]
) -> list[str]:
    if not isinstance(states, list):
        errors.append(f"{bundle_id}: Kokoro voice states must be an array")
        return []
    ids: list[str] = []
    for index, state in enumerate(states):
        label = f"{bundle_id}.kokoro_voice_states[{index}]"
        if not isinstance(state, dict):
            errors.append(f"{label}: state must be an object")
            continue
        name = state.get("name")
        provider_id = state.get("id")
        if not isinstance(name, str) or SAFE_NAME_RE.fullmatch(name) is None:
            errors.append(f"{label}: unsafe voice name")
            continue
        if provider_id != f"kokoro:{name}" or state.get("display_name") != name:
            errors.append(f"{label}: provider-qualified id or display name is invalid")
        ids.append(f"kokoro:{name}")
        if state.get("compatible_bundle") != bundle_id:
            errors.append(f"{label}: compatible_bundle does not match bundle")
        if state.get("representation") != "pocket-flow-lm-state":
            errors.append(f"{label}: unsupported Pocket voice representation")
        state_source = state.get("source")
        if not isinstance(state_source, dict):
            errors.append(f"{label}: source must be an object")
            continue
        state_revision = source.get("revision")
        state_path = f"{bundle_id}/{name}.safetensors"
        if (
            state_source.get("provider") != "huggingface"
            or state_source.get("repository") != KOKORO_REPOSITORY
            or state_source.get("revision") != state_revision
            or state_source.get("path") != state_path
        ):
            errors.append(f"{label}: source is not pinned to the provider snapshot")
        access = state.get("access")
        if not isinstance(access, dict) or (
            access.get("gated") is not False
            or access.get("distribution") != "download-from-source"
            or access.get("state_license") != "cc-by-4.0"
            or access.get("voicepack_license") != "apache-2.0"
            or access.get("additional_license") != ("cc-by-4.0" if name == "ff_siwis" else None)
        ):
            errors.append(f"{label}: access or license metadata is invalid")
        if state.get("format") != "safetensors":
            errors.append(f"{label}: format must be safetensors")
        if not _is_positive_int(state.get("size")):
            errors.append(f"{label}: size must be a positive integer")
        digest = state.get("sha256")
        if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
            errors.append(f"{label}: sha256 must be 64 lowercase hexadecimal characters")
        if isinstance(state_revision, str):
            expected_url = _expected_url(KOKORO_REPOSITORY, state_revision, state_path)
            if state.get("url") != expected_url:
                errors.append(f"{label}: URL is not pinned to its provider source")
        if state.get("resolver") != "huggingface_hub":
            errors.append(f"{label}: resolver must be huggingface_hub")
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        errors.append(f"{bundle_id}: Kokoro voice ids must be unique and sorted")
    if len(ids) != source.get("voice_count"):
        errors.append(f"{bundle_id}: Kokoro voice count does not match provider source")
    return ids


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    args = parser.parse_args()

    errors: list[str] = []
    catalog = _read_json(args.catalog, "bundle catalog", errors)
    source_document = _read_json(args.source, "source record", errors)
    if not isinstance(catalog, dict) or not isinstance(source_document, dict):
        errors.append("catalog and source record must be JSON objects")
    else:
        if set(catalog) != {"schema", "kind", "source", "bundles", "voice_sources"}:
            errors.append(
                "bundle catalog must contain exactly schema, kind, source, bundles, and voice_sources"
            )
        if type(catalog.get("schema")) is not int or catalog["schema"] != 2:
            errors.append("bundle catalog schema must be 2")
        if catalog.get("kind") != "pocket-onnx-bundle-catalog":
            errors.append("bundle catalog kind is invalid")
        if (
            type(source_document.get("schema")) is not int
            or source_document["schema"] != 1
        ):
            errors.append("source record schema must be 1")

        source = catalog.get("source")
        if not isinstance(source, dict):
            errors.append("bundle catalog source must be an object")
            source = {}
        source_payload = {
            key: value for key, value in source_document.items() if key != "schema"
        }
        if source != source_payload:
            errors.append(
                "catalog/bundles.json and catalog/source.json source records differ"
            )
        if source.get("provider") != "huggingface":
            errors.append("source provider must be huggingface")
        if source.get("repository") != REPOSITORY:
            errors.append(f"source repository must be {REPOSITORY!r}")
        revision = source.get("revision")
        if not isinstance(revision, str) or REVISION_RE.fullmatch(revision) is None:
            errors.append("source revision must be a lowercase 40-character SHA")
            revision = ""
        if (
            not isinstance(source.get("requested_revision"), str)
            or not source["requested_revision"]
        ):
            errors.append("source requested_revision must be a non-empty string")
        if source.get("bundle_root") != "onnx":
            errors.append("source bundle_root must be onnx")
        if source.get("license") != "cc-by-4.0":
            errors.append("source license must be cc-by-4.0")

        bundles = catalog.get("bundles")
        if not isinstance(bundles, dict) or not bundles:
            errors.append("bundle catalog bundles must be a non-empty object")
            bundles = {}
        if source.get("bundle_count") != len(bundles):
            errors.append("source bundle_count does not match the catalog")
        if source_document.get("bundle_count") != len(bundles):
            errors.append("source record bundle_count does not match the catalog")


        raw_voice_sources = catalog.get("voice_sources")
        kokoro_source: dict[str, object] = {}
        if not isinstance(raw_voice_sources, dict) or set(raw_voice_sources) != {"kokoro"}:
            errors.append("voice_sources must contain exactly the Kokoro provider")
        elif not isinstance(raw_voice_sources.get("kokoro"), dict):
            errors.append("Kokoro provider source must be an object")
        else:
            kokoro_source = raw_voice_sources["kokoro"]
            required_kokoro_fields = {
                "provider", "repository", "requested_revision", "revision", "license",
                "voicepack_license", "voice_count", "bundle_count", "artifact_count",
            }
            if set(kokoro_source) != required_kokoro_fields:
                errors.append("Kokoro provider source has invalid fields")
            if kokoro_source.get("provider") != "huggingface":
                errors.append("Kokoro provider must be huggingface")
            if kokoro_source.get("repository") != KOKORO_REPOSITORY:
                errors.append(f"Kokoro repository must be {KOKORO_REPOSITORY!r}")
            if not isinstance(kokoro_source.get("requested_revision"), str) or not kokoro_source["requested_revision"]:
                errors.append("Kokoro requested_revision must be non-empty")
            kokoro_revision = kokoro_source.get("revision")
            if not isinstance(kokoro_revision, str) or REVISION_RE.fullmatch(kokoro_revision) is None:
                errors.append("Kokoro revision must be a lowercase 40-character SHA")
            if kokoro_source.get("license") != "cc-by-4.0":
                errors.append("Kokoro state license must be cc-by-4.0")
            if kokoro_source.get("voicepack_license") != "apache-2.0":
                errors.append("Kokoro voicepack license must be apache-2.0")
            if kokoro_source.get("bundle_count") != len(bundles):
                errors.append("Kokoro bundle_count does not match the catalog")
            if kokoro_source.get("artifact_count") != (
                kokoro_source.get("voice_count", 0) * len(bundles)
                if _is_positive_int(kokoro_source.get("voice_count")) else -1
            ):
                errors.append("Kokoro artifact_count does not match voice and bundle counts")
        bundle_ids = set(bundles)
        kokoro_inventories: list[list[str]] = []
        seen_aliases: set[str] = set()
        artifact_count = 0
        for bundle_id, bundle in bundles.items():
            label = str(bundle_id)
            if (
                not isinstance(bundle_id, str)
                or SAFE_NAME_RE.fullmatch(bundle_id) is None
            ):
                errors.append(f"{label}: unsafe bundle id")
            if not isinstance(bundle, dict):
                errors.append(f"{label}: bundle must be an object")
                continue
            if bundle.get("id") != bundle_id:
                errors.append(f"{label}: bundle id does not match its catalog key")
            aliases = bundle.get("aliases")
            if not isinstance(aliases, list):
                errors.append(f"{label}: aliases must be an array")
                aliases = []
            for alias in aliases:
                if not isinstance(alias, str) or SAFE_NAME_RE.fullmatch(alias) is None:
                    errors.append(f"{label}: unsafe alias {alias!r}")
                elif alias in bundle_ids or alias in seen_aliases:
                    errors.append(f"{label}: duplicate or conflicting alias {alias!r}")
                else:
                    seen_aliases.add(alias)

            artifacts = bundle.get("artifacts")
            if not isinstance(artifacts, list):
                errors.append(f"{label}: artifacts must be an array")
                continue
            artifact_count += len(artifacts)
            found: set[tuple[str, str | None]] = set()
            for index, artifact in enumerate(artifacts):
                artifact_label = f"{label}.artifacts[{index}]"
                if not isinstance(artifact, dict):
                    errors.append(f"{artifact_label}: artifact must be an object")
                    continue
                role = artifact.get("role")
                quality = artifact.get("quality")
                valid_role = (
                    isinstance(role, str) and role in STATIC_ROLES | GRAPH_ROLES
                )
                if not valid_role:
                    errors.append(f"{artifact_label}: unsupported v2 role {role!r}")
                if quality is not None and not isinstance(quality, str):
                    errors.append(f"{artifact_label}: quality must be a string or null")
                elif valid_role:
                    pair = (role, quality)
                    if pair in found:
                        errors.append(f"{artifact_label}: duplicate role/quality pair")
                    found.add(pair)
                if valid_role and role in STATIC_ROLES and quality is not None:
                    errors.append(
                        f"{artifact_label}: static artifact must not have a quality"
                    )
                if (
                    valid_role
                    and role in GRAPH_ROLES
                    and quality not in {"fp32", "int8"}
                ):
                    errors.append(
                        f"{artifact_label}: graph quality must be fp32 or int8"
                    )

                filename = artifact.get("filename")
                if (
                    not isinstance(filename, str)
                    or SAFE_NAME_RE.fullmatch(filename) is None
                ):
                    errors.append(f"{artifact_label}: unsafe filename")
                path = artifact.get("path")
                if not _is_safe_relative_path(path):
                    errors.append(f"{artifact_label}: unsafe relative path")
                elif path != f"onnx/{bundle_id}/{filename}":
                    errors.append(
                        f"{artifact_label}: path does not match its bundle and filename"
                    )
                url = artifact.get("url")
                if isinstance(path, str) and url != _expected_url(
                    REPOSITORY, revision, path
                ):
                    errors.append(
                        f"{artifact_label}: URL is not pinned to the catalog source"
                    )
                fmt = artifact.get("format")
                if not isinstance(fmt, str) or not fmt.strip():
                    errors.append(
                        f"{artifact_label}: format must be a non-empty string"
                    )
                if not _is_positive_int(artifact.get("size")):
                    errors.append(f"{artifact_label}: size must be a positive integer")
                digest = artifact.get("sha256")
                if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
                    errors.append(
                        f"{artifact_label}: sha256 must be 64 lowercase hexadecimal characters"
                    )

            for role in STATIC_ROLES:
                if (role, None) not in found:
                    errors.append(f"{label}: missing static artifact role {role!r}")
            for role in GRAPH_ROLES:
                if not any(found_role == role for found_role, _ in found):
                    errors.append(f"{label}: missing graph role {role!r}")

            profiles = bundle.get("profiles")
            if profiles != {"int8": PROFILE}:
                errors.append(
                    f"{label}: profiles must advertise only the verified mixed int8 profile"
                )
            elif any((role, quality) not in found for role, quality in PROFILE.items()):
                errors.append(
                    f"{label}: int8 profile references a missing graph artifact"
                )

            metadata = bundle.get("metadata")
            if (
                not isinstance(metadata, dict)
                or metadata.get("supports_voice_cloning") is not False
            ):
                errors.append(
                    f"{label}: v2 must not claim reference-audio voice cloning"
                )

            names = bundle.get("predefined_voice_names", [])
            states = bundle.get("voice_states", [])
            if not isinstance(names, list) or not isinstance(states, list):
                errors.append(
                    f"{label}: predefined voice names and states must be arrays"
                )
                continue
            if any(not isinstance(name, str) for name in names):
                errors.append(f"{label}: predefined voice names must be strings")
                names = [name for name in names if isinstance(name, str)]
            if len(names) != len(set(names)):
                errors.append(f"{label}: predefined voice names must be unique")
            state_names: set[str] = set()
            for state in states:
                if not isinstance(state, dict):
                    errors.append(f"{label}: voice-state record must be an object")
                    continue
                name = state.get("name")
                if isinstance(name, str):
                    state_names.add(name)
                else:
                    errors.append(f"{label}: voice-state name must be a string")
                state_source = state.get("source")
                access = state.get("access")
                if (
                    state.get("compatible_bundle") != bundle_id
                    or not isinstance(name, str)
                    or SAFE_NAME_RE.fullmatch(name) is None
                    or not isinstance(state_source, dict)
                    or state_source.get("provider") != "huggingface"
                    or state_source.get("repository") != VOICE_REPOSITORY
                    or state_source.get("path")
                    != f"languages/{bundle_id}/embeddings/{name}.safetensors"
                    or state.get("format") != "safetensors"
                    or not isinstance(state_source.get("revision"), str)
                    or REVISION_RE.fullmatch(state_source["revision"]) is None
                    or not isinstance(access, dict)
                    or access.get("gated") is not True
                    or access.get("distributable") is not False
                    or access.get("license") != "cc-by-4.0"
                    or state.get("url") is not None
                    or state.get("resolver") != "huggingface_hub"
                    or not _is_positive_int(state.get("size"))
                    or not isinstance(state.get("sha256"), str)
                    or SHA256_RE.fullmatch(state["sha256"]) is None
                ):
                    errors.append(
                        f"{label}: invalid or redistributable native voice-state reference"
                    )
            if len(states) != len(state_names):
                errors.append(f"{label}: native voice-state names must be unique")
            if set(names) != state_names:
                errors.append(
                    f"{label}: predefined voice names do not match pinned native states"
                )
            kokoro_inventories.append(
                _validate_kokoro_states(label, bundle.get("kokoro_voice_states"), kokoro_source, errors)
            )

    if kokoro_inventories:
        first_inventory = kokoro_inventories[0]
        if any(inventory != first_inventory for inventory in kokoro_inventories[1:]):
            errors.append("Kokoro voice inventories must be identical across Pocket bundles")
    if errors:
        print("Catalog integrity check failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"Catalog integrity check passed: bundles={len(bundles)} "
        f"bundle_artifacts={artifact_count} source_revision={revision}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
