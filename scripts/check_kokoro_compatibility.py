#!/usr/bin/env python3
"""Validate every pinned Kokoro state against each Pocket ONNX v2 bundle."""

from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
from typing import Any

import numpy as np

from onnxvoice import OnnxVoice

REPRESENTATIVE_VOICE = "kokoro:af_heart"


def _load_catalog(path: Path) -> dict[str, Any]:
    catalog = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(catalog, dict) or catalog.get("schema") != 2:
        raise ValueError("Kokoro compatibility requires a schema 2 Pocket catalog")
    return catalog


def _validate_prepared_state(runtime: Any, state: Any, record: dict[str, Any], bundle_id: str) -> None:
    if state.flow_state is None:
        raise ValueError(f"{bundle_id}/{record['id']}: no Flow-LM conditioning state")
    if state.sample_rate != 24000:
        raise ValueError(f"{bundle_id}/{record['id']}: unexpected sample rate {state.sample_rate}")
    metadata = state.metadata
    if (
        metadata.get("provider") != "kokoro"
        or metadata.get("bundle_id") != bundle_id
        or metadata.get("asset_path") != record["source"]["path"]
        or metadata.get("model_revision") != record["source"]["revision"]
        or metadata.get("sha256") != record["sha256"]
    ):
        raise ValueError(f"{bundle_id}/{record['id']}: prepared-state provenance mismatch")
    specs = runtime._flow_specs
    if len(state.flow_state) != len(specs):
        raise ValueError(f"{bundle_id}/{record['id']}: Flow-LM state count mismatch")
    for spec in specs:
        value = state.flow_state.get(spec.input_name)
        if value is None or value.shape != spec.shape or value.dtype != spec.dtype:
            raise ValueError(f"{bundle_id}/{record['id']}: invalid tensor {spec.input_name!r}")
        if np.isinf(value).any():
            raise ValueError(f"{bundle_id}/{record['id']}: infinite values in {spec.input_name!r}")
        if spec.fill == "nan":
            if not np.isfinite(value).any():
                raise ValueError(f"{bundle_id}/{record['id']}: empty finite conditioning in {spec.input_name!r}")
        elif not np.isfinite(value).all():
            raise ValueError(f"{bundle_id}/{record['id']}: non-finite conditioning in {spec.input_name!r}")


def _synthesize_representative(runtime: Any, state: Any, bundle_id: str) -> None:
    result = runtime.infer(
        [1, 2, 3],
        voice_state=state,
        temperature=0.7,
        lsd_steps=1,
        max_frames=64,
        frames_after_eos=8,
    )
    if (
        result.sample_rate != 24000
        or result.audio.ndim != 1
        or result.audio.size == 0
        or not np.isfinite(result.audio).all()
        or not np.any(result.audio != 0)
    ):
        raise ValueError(f"{bundle_id}: representative Kokoro synthesis is invalid")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path)
    args = parser.parse_args()

    catalog = _load_catalog(args.catalog)
    bundles = catalog["bundles"]
    manager = OnnxVoice(
        cache_dir=args.cache_dir,
        catalog_sources={"pocket": str(args.catalog.resolve())},
    )
    expected_ids: tuple[str, ...] | None = None
    total_checked = 0
    for bundle_id, bundle in bundles.items():
        records = bundle.get("kokoro_voice_states")
        if not isinstance(records, list) or not records:
            raise ValueError(f"{bundle_id}: Kokoro candidate inventory is missing")
        voice_ids = tuple(record["id"] for record in records)
        if expected_ids is None:
            expected_ids = voice_ids
        elif voice_ids != expected_ids:
            raise ValueError("Kokoro voice inventories differ across model bundles")

        installation = manager.install(f"pocket:{bundle_id}", refresh=True)
        runtime = manager.open(installation, providers="CPUExecutionProvider")
        try:
            if set(voice_ids) - set(runtime.predefined_voices):
                raise ValueError(f"{bundle_id}: runtime does not expose all Kokoro states")
            representative = None
            for record in records:
                state = runtime.prepare_predefined_voice(record["id"])
                _validate_prepared_state(runtime, state, record, bundle_id)
                if record["id"] == REPRESENTATIVE_VOICE:
                    representative = state
                else:
                    del state
                    runtime._predefined_voice_states.clear()
                    gc.collect()
                total_checked += 1
            if representative is None:
                raise ValueError(f"{bundle_id}: representative voice is missing")
            _synthesize_representative(runtime, representative, bundle_id)
            runtime._predefined_voice_states.clear()
            gc.collect()
        finally:
            runtime.close()
        print(f"Validated {len(records)} Kokoro states and representative synthesis for {bundle_id}")

    print(
        f"Kokoro compatibility passed: states={total_checked} "
        f"voices={len(expected_ids or ())} bundles={len(bundles)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
