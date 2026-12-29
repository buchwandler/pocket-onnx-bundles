# Pocket ONNX v2 acceptance evidence

## Status

This evidence report records the Pocket ONNX v2 migration and current release state. It is not a release approval and does not claim that every acceptance criterion has passed. The pinned model snapshot is `theoracleguy/pocket-tts-onnx-v2@0c029662c84b23f8c61496528a9379884984670f`. It contains seven language bundles and one mixed profile per bundle: int8 Flow-LM main with float32 flow, decoder, text conditioner, and BOS conditioning.

After the compatible OnnxVoice 0.2.19 release became available, Hugging Face access succeeded. Exact pinned `alba` voice states for all seven bundles were fetched and checked against catalog sizes and SHA-256 values. Every advertised bundle completed native-voice PocketSynth text synthesis both online and from an installed offline cache. Paired duration and runtime comparisons were also run against the official PyTorch reference at `796abfa0037a4172e9334566b3cfbf6df8eec240`, using matching text, voice-state pins, and generation settings. The evidence records timing and output-length differences, not subjective audio quality or exact waveform parity.

## Repository and environment

No repository commits were created by this run. OnnxVoice 0.2.19 and PocketSynth 0.2.8 are now released; both PyPI wheels were downloaded by exact version, hashed, installed into temporary targets, and exercised. The current remotes contain the migration commits. The v2 catalog is on `origin/main`, but a GitHub Actions refresh has not yet been verified on that catalog commit.

| Repository | Task-start HEAD | Current `origin/main` | Release tag |
|---|---|---|---|
| `pocket-onnx-bundles` | `9a80f9f11bbaa4e30a8b12b83558e95192ff4cb5` | `3195f6e5ff45618988208832c226020f774f19f5` | none |
| `onnxvoice` | `252957c1199e83f03430f7fa70fb0db0ff043f72` | `86807d0dedebd15c61531649d54581b707dbc508` | `v0.2.19` |
| `pocketsynth` | `94ae50d47b84999a8aa66a225d7b66cb473a858e` | `b570db6be8d51cda5a26ff516074468cb4f54943` | `v0.2.8` |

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
| PyPI OnnxVoice 0.2.19 wheel download and import from the wheel target | Passed (`check-0093`, `check-0094`) |
| Native voice-state download, catalog size and SHA-256 verification | Passed for all seven languages (`check-0091`, `check-0092`) |
| PocketSynth native-voice online and installed-offline text synthesis | Passed for all seven languages (`check-0086`, `check-0087`, `check-0088`) |
| Paired PyTorch-reference comparisons using the published OnnxVoice 0.2.19 wheel | Passed for all seven languages (`check-0095`, `check-0096`) |
| PyPI OnnxVoice 0.2.19 and PocketSynth 0.2.8 wheel download | Passed (`check-0100`) |
| Published-wheel sizes and SHA-256 verification | Passed (`check-0101`) |
| PocketSynth 0.2.8 wheel installed in a temporary target | Passed (`check-0102`) |
| Published-wheel online/offline synthesis | Passed for all seven languages (`check-0103`, `check-0104`) |
| Local deterministic catalog build and verify using the published OnnxVoice wheel | Passed twice at the same resolved snapshot (`check-0106`, `check-0107`) |

| Published OnnxVoice wheel installed with the `pocket` extra | Passed (`check-0113`) |
| Build and verify using the published wheel with the `pocket` extra | 7 bundles passed (`check-0114`) |

| Refresh workflow HF_TOKEN wiring and YAML/bash syntax | Passed local validation (`check-0116`) |

| Current catalog integrity and published-wheel verify | Passed (`check-0108`, `check-0109`) |
| Release tag and `origin/main` relationship | Verified (`check-0110`) |
| GitHub refresh status | Manual run #89 passed; scheduled run remains unobserved and is waived by the user (`check-0118`) |

The repository `pocket-onnx-bundles` has no pytest tests; its integrity script and OnnxVoice catalog verification are applicable. The published wheels are `pocketsynth-0.2.8-py3-none-any.whl` (51,422 bytes, SHA-256 `86bce5e08bf5891d573ec321f4f77376f1523c4ebcff0c2db3287a1a41f400d9`) and `onnxvoice-0.2.19-py3-none-any.whl` (345,854 bytes, SHA-256 `3ab24d8a065576681e6daca894b79dd74d2f8ed92a4fff4e3875ec7bbe12d45b`). Manual run #88 exposed the need for authenticated LFS metadata from the gated `kyutai/pocket-tts` repository. After configuring the `HF_TOKEN` Actions secret and updating the workflow, manual run #89 succeeded through catalog build, verification, deterministic rebuild, and publish (`check-0118`). The resulting GitHub Actions bot commit is `3195f6e5ff45618988208832c226020f774f19f5`; it changes `source.requested_revision` to `main` in both catalog files while keeping the resolved model revision `0c029662c84b23f8c61496528a9379884984670f`. The daily schedule remains enabled for 04:37 UTC, but no post-cutover scheduled run has occurred yet. The user explicitly chose not to wait and waived observing that run for this task; no scheduled success is claimed. Any future scheduled failure will be tracked in a separate task.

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

Every attempt returned finite, non-empty audio at 24 kHz. Several reached the 64-frame ceiling without an EOS step. These token-only outputs establish graph execution, not intelligibility. Reference comparisons are reported below.

## PocketSynth online, offline, and reference synthesis

After access was restored, each bundle was installed from the pinned local ONNX artifacts, and its separately pinned `alba` state was downloaded through the configured Hugging Face access. Each state matched the catalog size and SHA-256. A fixed language-specific sentence was synthesized online, then again with the same installed bundle and cached state in offline mode. The final online/offline matrix used the published PocketSynth 0.2.8 and OnnxVoice 0.2.19 wheels, imported from temporary install targets, on CPU.

| Language | Online audio | Online RTF | Offline audio | Offline RTF | Peak RSS |
|---|---:|---:|---:|---:|---:|
| Dutch | 4.64 s | 5.94 | 4.96 s | 5.36 | 891932 KiB |
| English | 5.52 s | 2.41 | 5.36 s | 1.87 | 876272 KiB |
| French | 5.36 s | 1.81 | 5.68 s | 2.20 | 879604 KiB |
| German | 5.92 s | 2.28 | 5.68 s | 1.86 | 878884 KiB |
| Italian | 5.84 s | 1.78 | 5.04 s | 1.96 | 862952 KiB |
| Portuguese | 10.16 s | 3.27 | 7.12 s | 2.56 | 1039836 KiB |
| Spanish | 7.60 s | 2.55 | 6.96 s | 2.46 | 976160 KiB |

All output was 24 kHz. RTF is wall time divided by generated audio duration. Offline runs reused the installed bundle and locally cached state without network access (`check-0103`, `check-0104`). Output WAVs and detailed JSON reports remain under `/tmp/pocket-v2-bench` and were not copied into the repository.

A paired comparison used the official PyTorch source at commit `796abfa0037a4172e9334566b3cfbf6df8eec240`. The reference language config pins its model weights, and both backends used the same catalog-pinned `alba` state, sentence, temperature 0.3, one sampler step, and eight frames after EOS. The published OnnxVoice 0.2.19 wheel was used for the ONNX side.

| Language | PyTorch audio / RTF | ONNX audio / RTF | Duration difference |
|---|---:|---:|---:|
| Dutch | 4.48 s / 1.19 | 5.12 s / 3.34 | +14.3% |
| English | 4.88 s / 2.16 | 4.88 s / 4.88 | 0.0% |
| French | 5.20 s / 1.57 | 5.68 s / 2.66 | +9.2% |
| German | 5.12 s / 1.52 | 4.72 s / 3.67 | -7.8% |
| Italian | 4.88 s / 1.14 | 5.68 s / 3.64 | +16.4% |
| Portuguese | 6.32 s / 2.23 | 7.12 s / 4.79 | +12.7% |
| Spanish | 6.24 s / 1.46 | 7.68 s / 2.92 | +23.1% |

This is one stochastic sample per language. The ONNX API has no public seed control, so the two waveforms are not sample-aligned. These measurements establish CPU execution and compare duration and timing only. They do not establish intelligibility, perceptual similarity, or exact audio parity. The ONNX runs were slower than the PyTorch reference in this matrix, and generated durations differed by up to 23.1%. Treat this as a performance and quality review item, not as evidence of parity. Reference and ONNX WAVs plus per-run JSON are in `/tmp/pocket-v2-bench/reference-comparison`.
## Limitations and remaining acceptance gaps
- The v2 export has no Mimi encoder. WAV reference cloning remains unsupported and is rejected. Voicefolio prompt metadata is inspectable but is not a synthesis input.
- Native voice states remain separate gated, non-redistributable files. All seven exact `alba` states were fetched for these tests and matched their catalog pins. They remain outside the repository.
- All seven language bundles completed online and installed-offline native-voice synthesis. A single fixed sentence per language is not a complete language-quality evaluation. No ASR scoring or human listening was performed.
- PyTorch reference comparisons used the pinned official source and identical state, text, and generation settings. Single-run duration differences ranged from -7.8% to +23.1%, and ONNX RTF was higher in these runs. The ONNX API exposes no seed setting, so exact waveform parity was not measured. Further performance and perceptual review is warranted before treating these measurements as a quality claim.
- Pocket inference exposes no streaming or cancellation API. The supported surface rejects unsupported options; first-audio latency and cancellation behavior are not applicable to this API.
- Manual current-head workflow run #89 succeeded with authenticated Hugging Face access. It verified and published the catalog metadata update while preserving resolved model revision `0c029662c84b23f8c61496528a9379884984670f`. The user explicitly waives waiting for a post-cutover scheduled run and requests task closure; scheduled verification remains unobserved and is not claimed as passed. Any future scheduled failure will be handled in a separate task.
