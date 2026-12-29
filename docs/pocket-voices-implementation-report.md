# Pocket ONNX voices implementation report

## Status

Actions run `52593076760` succeeded and published the catalog update. The run installed `onnxvoice[cpu,pocket]`, passed all 259 state checks, seven representative syntheses, deterministic rebuild, and the commit/publish step. Scheduled refresh remains disabled pending the PocketSynth release.

## Repositories

| Repository | HEAD at report time | Release status |
|---|---|---|
| `pocket-onnx-bundles` | `d8a901d15b766d34da3c7db304d14d3f9f96c3fc` | Working-tree changes only |
| `onnxvoice` | `86807d0dedebd15c61531649d54581b707dbc508` | Version 0.2.20 dependency resolved in successful Actions run; local worktree changes only |
| `pocketsynth` | `b570db6be8d51cda5a26ff516074468cb4f54943` | Working-tree changes only; next compatible release not published |

No local implementation commits were created. Actions run `52593076760` published catalog commit `ebd30974d5bd100f3b48496d90c8c5ad02dbda3a`.

## Upstream inventory and compatibility

- Pocket model source: `theoracleguy/pocket-tts-onnx-v2@0c029662c84b23f8c61496528a9379884984670f`. The pinned tree has seven language bundles and 49 model artifacts.
- Kokoro-derived state source: `lineofflight/pocket-tts-kokoro-voices@e430d39794bfb25f8f7ad099d3c9f594947ff00e`. It contains 37 provider-qualified states for each bundle, 259 total.
- The source states are Pocket Flow-LM conditioning states, not native Kokoro vectors or user WAV references. The integration gate prepared all 259 states against their matching v2 contracts, checked tensor shape, type, finite values and provenance, and synthesized one representative state per bundle. All seven bundle syntheses returned finite, non-empty 24 kHz audio.
- The eight native `english_2026-10` states were independently integrity-checked and synthesized with v2. The existing v2 acceptance evidence also records native `alba` synthesis for all seven language bundles. A real PocketSynth Kokoro synthesis passed at 24 kHz.
- The v2 ONNX bundle has no Mimi encoder. Reference-audio cloning is unsupported and remains rejected. No cloning path or v1 runtime fallback was added.
- The Kokoro source card reports CC BY 4.0 for Pocket states and documents attribution and Kyutai prohibited-use terms. Native voice assets are gated and non-redistributable. The inventory records source metadata and terms, but does not make a legal determination.

See `docs/pocket-onnx-v2-inventory.md` and `docs/pocket-voices-upstream-inventory.md` for artifact-level evidence.

## Architecture and migration

The outer catalog is schema 2. `voice_sources.kokoro` records source provenance, and each bundle contains its own `kokoro_voice_states` metadata. The catalog contains no voice binaries. Native IDs and native state references remain intact. Kokoro IDs use a distinct provider namespace such as `kokoro:af_heart`.

OnnxVoice builds and verifies the merged catalog, lazily downloads pinned state files, checks size and SHA-256, and separates provider state during native/Kokoro switching. PocketSynth discovery exposes provider and source provenance and can select the merged IDs.

PocketSynth now normalizes the bare April bundle reference and all eight bundle-qualified April voice references to their `english_2026-10` forms. Normalization is idempotent. Runtime selection accepts the old or canonical full voice ref only when it resolves to the active October bundle, then loads the current catalogued October state. It never relabels or loads April state bytes. `normalize_pocket_voice_ref()` returns the canonical full ref for a consuming application to persist after target preparation succeeds. PocketSynth has no internal settings store or saved records to rewrite; an application whose target state cannot be prepared should retain its old selection as unresolved.

The user confirmed that v2 does not support reference-audio cloning. The brief file still labels the bare October bundle reference-capable; that line is stale and was intentionally not implemented. This report treats cloning as unsupported per the user's clarification. The brief file itself was not edited.

## Verification

| Check | Result |
|---|---|
| OnnxVoice full pytest suite | Passed (`check-0042`) |
| PocketSynth full pytest suite after migration | Passed (`check-0035`) |
| PocketSynth Ruff check and format check | Passed (`check-0034`, `check-0033`) |
| Catalog integrity | Passed: 7 bundles, 49 artifacts (`check-0037`) |
| OnnxVoice catalog verification | Passed: 7 bundles (`check-0038`) |
| Kokoro compatibility gate | Passed: 259 states and 7 representative syntheses (`check-0036`) |
| Refresh workflow actionlint | Passed after adding CPU runtime dependency and HF_TOKEN wiring (`check-0046`) |
| GitHub Actions refresh | Passed: run `52593076760`; compatibility, deterministic rebuild, commit and publish all succeeded. Catalog commit `ebd30974d5bd100f3b48496d90c8c5ad02dbda3a`. |
| OnnxVoice CPU and Pocket extras resolution | Passed; dependency graph includes `onnxruntime>=1.20` (`check-0047`) |
| PocketSynth suite with published OnnxVoice 0.2.20 wheel | Passed (`check-0051`) |
| Pinned deterministic rebuilds | Two builds from the same resolved revisions were byte-identical |

The per-state gate validates all 259 conditioning states and synthesizes one representative state per bundle. Existing native v2 timing and RTF comparisons are recorded in `docs/pocket-onnx-v2-acceptance.md`. No Kokoro-specific RTF benchmark, subjective listening, or speaker-identity equivalence assessment was completed, so no Kokoro quality or latency claim is made.

## Release sequence and blockers

1. OnnxVoice 0.2.20 is available; its published wheel resolved in the successful catalog workflow run.
2. The full PocketSynth suite passed with the published OnnxVoice 0.2.20 wheel (`check-0051`). Publish the next PocketSynth release with its `onnxvoice>=0.2.20,<0.3` requirement.
3. The manual catalog refresh succeeded in run `52593076760` and published commit `ebd30974d5bd100f3b48496d90c8c5ad02dbda3a`.
4. Re-enable scheduled refresh after the compatible PocketSynth release is available.

The successful GitHub Actions run used `onnxvoice[cpu,pocket]>=0.2.20,<0.3` and authenticated the compatibility step with HF_TOKEN. It passed catalog integrity and verification, all 259 state checks, seven representative syntheses, deterministic rebuild, and publication. The scheduled trigger remains disabled pending the PocketSynth release.
