# Pocket ONNX v2 acceptance evidence

## Status

This is an evidence report for the current uncommitted migration work. It is not a release approval and does not claim that every acceptance criterion has passed. The pinned model snapshot is `theoracleguy/pocket-tts-onnx-v2@0c029662c84b23f8c61496528a9379884984670f`. It contains seven language bundles and one mixed profile per bundle: int8 Flow-LM main with float32 flow, decoder, text conditioner, and BOS conditioning.

The current machine can run every v2 graph and install/open every bundle through OnnxVoice. Full PocketSynth text synthesis was verified offline for English with cached `alba` state. The remaining six native voice-state files are gated, non-redistributable references and were not present in the local cache. Attempts to retrieve the Dutch state failed because DNS resolution to Hugging Face was unavailable. The upstream PyTorch reference package and checkout were also unavailable, so an independent reference comparison was not run. These gaps prevent a claim of end-to-end synthesis and reference parity for every advertised language.

## Repository and environment

No commits or releases were created. Baseline HEADs recorded for the implementation are:

| Repository | Baseline HEAD |
|---|---|
| `pocket-onnx-bundles` | `9a80f9f11bbaa4e30a8b12b83558e95192ff4cb5` |
| `onnxvoice` | `252957c1199e83f03430f7fa70fb0db0ff043f72` |
| `pocketsynth` | `94ae50d47b84999a8aa66a225d7b66cb473a858e` |

Benchmarks ran in WSL2 on Linux x86_64, Intel Core Ultra 7 355, 8 reported CPUs, Python 3.13.17, and ONNX Runtime CPU. Host memory was 27 GiB. Model files came from `/tmp/pocket-onnx-v2-pinned`, matching the pinned v2 inventory. All reported audio sample rates were 24 kHz.

## Fixture and repository checks

| Check | Result |
|---|---|
| PocketSynth full suite | 266 passed, 4 environment-gated skips (`check-0071`) |
| OnnxVoice full suite | 1213 passed, 18 skipped, 3 deprecation warnings (`check-0075`) |
| OnnxVoice store and Pocket adapter tests | 86 passed (`check-0070`) |
| OnnxVoice current-source lint, relevant-file format, mypy, compileall, and diff check | Passed (`check-0084`) |
| PocketSynth Ruff, format, mypy, compileall, and diff check | Passed (`check-0072`) |
| Catalog integrity | 7 bundles, 49 artifacts, pinned source revision (`check-0076`) |
| OnnxVoice current-worktree Pocket catalog verification | 7 bundles verified (`check-0078`) |
| Managed local-catalog CPU install/open smoke | Passed for all seven bundles (`check-0080`) |
| Real local-bundle CPU graph smoke | Passed for all seven bundles (`check-0081`) |

The repository `pocket-onnx-bundles` has no pytest tests. Its integrity script and the current OnnxVoice source-tree verifier are the applicable checks. The installed CLI in this environment reports OnnxVoice 0.2.18 and rejected the v2 catalog because that older version still requires a Mimi encoder (`check-0077`). The source-tree verifier for the pending compatible OnnxVoice change passes. Do not enable refresh automation until the required `onnxvoice>=0.2.19,<0.3` release is available.

An initial managed benchmark attempt reused the shared pre-v2 catalog cache and failed before model inference (`check-0074`). The later isolated local-catalog runs passed for all seven bundles (`check-0080`), so the initial failure was a probe/cache setup issue, not a model result.

The full OnnxVoice Ruff format check also reported an existing formatting difference in the preserved user modification `tests/test_kitten_tts_2_catalog.py`. That file was excluded from the task-scoped format check and was not changed. All task-relevant changed OnnxVoice files passed the scoped format check.

## Real CPU graph diagnostics

`tests/test_pocket_real_bundle.py` opened each bundle's verified v2 graphs on CPU and ran three low-level inference attempts using token IDs `[1, 2, 3]`, `temperature=0.7`, `lsd_steps=1`, and a 64-frame maximum. This checks graph loading and finite non-empty output. It does not test semantic text quality or native speaker conditioning. The real-time factor (RTF) is wall time divided by generated audio duration. Values below are the three observed attempts, including cold-start effects.

| Bundle | Audio seconds per attempt | RTF per attempt |
|---|---:|---:|
| `dutch` | 5.12, 5.12, 5.12 | 2.86, 1.87, 1.61 |
| `english_2026-10` | 2.16, 2.24, 5.12 | 4.22, 2.04, 1.68 |
| `french` | 1.12, 1.12, 1.12 | 5.76, 2.15, 2.15 |
| `german` | 5.12, 5.12, 5.12 | 2.33, 1.96, 1.91 |
| `italian` | 1.28, 1.12, 1.44 | 4.36, 1.93, 2.08 |
| `portuguese` | 1.12, 1.12, 1.12 | 4.72, 2.48, 2.47 |
| `spanish` | 5.12, 5.12, 5.12 | 1.89, 1.65, 1.27 |

Every attempt returned finite, non-empty audio at 24 kHz. Several attempts reached the 64-frame ceiling without an EOS step. These token-only diagnostics are not an intelligibility result. RTFs are slower than real time on this CPU and are not compared to the upstream reference because it was unavailable.

## PocketSynth offline synthesis

A real end-to-end PocketSynth run installed the pinned English bundle from local verified files, opened it offline, prepared the cached native `alba` state, synthesized fixed English text twice, and wrote `/tmp/pocket-v2-bench/english-pocketsynth-offline.wav`. The exact benchmark report is `/tmp/pocket-v2-bench/english-pocketsynth-offline.json`.

| Run | Audio duration | Wall duration | RTF |
|---|---:|---:|---:|
| 1 | 4.80 s | 10.16 s | 2.12 |
| 2 | 4.40 s | 9.43 s | 2.14 |

Offline runtime open took 0.205 s, voice preparation took 0.146 s, peak process RSS was 782344 KiB, and output sample rate was 24 kHz (`check-0082`). No streaming interface exists, so first-audio latency is not measurable.

## Limitations and remaining acceptance gaps

- The v2 export has no Mimi encoder. WAV reference cloning remains unsupported and is rejected. Voicefolio prompt metadata is inspectable but is not a synthesis input.
- Native voice states are separate gated, non-redistributable files. Only the English `alba` state with catalog SHA-256 `5850f417028fb2bf6de31e5e395e56ee7a21ac0e52ef31aebd4a6a2847d72e9c` was present locally. The six other language `alba` states were unavailable. A download attempt failed with `Temporary failure in name resolution`; no gated assets were added to the repository.
- End-to-end text synthesis with native voices was not verified for Dutch, French, German, Italian, Portuguese, or Spanish. Local graph smoke tests do not substitute for these checks.
- The upstream `pocket_tts` reference package and source checkout were unavailable. Independent reference comparisons, quality tolerances, and language-specific intelligibility checks remain outstanding.
- Pocket inference exposes no streaming or cancellation API. The supported surface rejects unsupported options; first-audio latency and cancellation behavior are therefore not applicable to this API.
- The measured RTFs exceed 1.0 on this CPU. No performance baseline from the reference implementation was available, so no regression or parity conclusion is made.
- The compatible OnnxVoice release and coordinated catalog cutover remain pending. Do not claim release completion or enable the scheduled refresh until the compatible release is published and the cutover sequence is verified.
