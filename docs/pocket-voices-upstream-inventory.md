# Pocket ONNX voice upstream inventory and compatibility gate

## Scope

Kokoro-derived Pocket voice states are an additional provider. The eight native `english_2026-10` voices remain present and are not aliases for, or replacements by, Kokoro voices. No voice binaries are checked into this repository.

## Repository and package baseline

| Repository | HEAD | Package/version | Worktree at discovery |
|---|---|---|---|
| `pocket-onnx-bundles` | `d8a901d15b766d34da3c7db304d14d3f9f96c3fc` | catalog repository | pre-existing staged edit to `docs/pocket-onnx-v2-acceptance.md`; user brief untracked |
| `onnxvoice` | `86807d0dedebd15c61531649d54581b707dbc508` | `0.2.19` | clean |
| `pocketsynth` | `b570db6be8d51cda5a26ff516074468cb4f54943` | `0.2.8` | clean |
| `voicefolio` | `89be19ae9791131e8a18f00b491c25c7caca903d` | `0.1.2` | clean |

The brief 01 model snapshot is `theoracleguy/pocket-tts-onnx-v2@0c029662c84b23f8c61496528a9379884984670f`. The bundle catalog contains `english_2026-10` with eight native voice-state records and the exact names below. Existing OnnxVoice and PocketSynth APIs already support pinned safetensors voice states, lazy download, integrity verification and native synthesis. The current OnnxVoice resolver is restricted to `kyutai/pocket-tts`, so it cannot yet resolve a second state provider. PocketSynth has no persisted user voice-selection store or UI in this repository; Voicefolio owns WAV reference assets and is not the state catalog owner.

Baseline checks passed:

- OnnxVoice Pocket catalog, adapter, contract, local runtime, network-boundary, repository, CLI and real-bundle tests.
- Full PocketSynth test suite.
- Full Voicefolio test suite.

Integration tests marked for unavailable external assets were skipped by their existing test configuration.

## Native Pocket `english_2026-10`

The exact required native voice names are `alba`, `azelma`, `cosette`, `eponine`, `fantine`, `javert`, `jean` and `marius`. Their source is `kyutai/pocket-tts@db04f0e653473e5c7333c69686ac92b7460b0c1d`, under `languages/english_2026-10/embeddings/`. Hugging Face reports this repository as gated. The catalog marks assets gated and non-redistributable under CC BY 4.0. Use only a normally authorized account; do not mirror the binaries.

All eight source files were fetched with existing authenticated access and their byte sizes and SHA-256 values matched the bundle catalog:

| Voice | Bytes | SHA-256 |
|---|---:|---|
| `alba` | 6,244,152 | `5850f417028fb2bf6de31e5e395e56ee7a21ac0e52ef31aebd4a6a2847d72e9c` |
| `azelma` | 7,178,040 | `3073cbb90cd659fbfe15aa38449ddd4588c6d6c1a1de64fa36422bbb95f96b4e` |
| `cosette` | 6,244,152 | `5f0a7ce2562a9320f026bd0694c8cc18f14e8140795f46e8eddb4f1fd410aed` |
| `eponine` | 6,932,280 | `ea923ff050147966af1c7ebd0978fd16f099ead813dfcd1fd2f927d709307f50` |
| `fantine` | 6,440,760 | `2c3cde0d2324a9bf4d77dc28f9bfb9fe78e8e1f8c29a412f035fb4855b09fda3` |
| `javert` | 6,145,848 | `2bfe465c053195e9650cbdee889de3c941971ced3f2c69f71ad3e91cde202948` |
| `jean` | 6,096,696 | `61a8e5b72bdffc69d58b6dc070e0b2e46ad9fc70c420916ab19f40fe111287ec` |
| `marius` | 6,244,152 | `05621a1fa88bfe110063dd6fd206d0262891e374a36a04edc309317e961f14c9` |

Each of the eight voices synthesized non-empty finite 24 kHz audio through the October v2 ONNX runtime. The bare ID `pocket:english_2026-10` identifies the bundle, not another speaker.

## Kokoro-derived source inventory

The source is `lineofflight/pocket-tts-kokoro-voices@e430d39794bfb25f8f7ad099d3c9f594947ff00e`. The pinned public repository is not gated. Its recursive tree has 307 entries: 37 state files in each of seven model folders, 37 preview WAVs and the source metadata/card files. The model folders are `dutch`, `english_2026-10`, `french`, `german`, `italian`, `portuguese` and `spanish`. Hugging Face provides positive sizes and LFS SHA-256 metadata for the candidate state files. The stable voice IDs documented by the source are:

`af_alloy`, `af_aoede`, `af_bella`, `af_heart`, `af_jessica`, `af_kore`, `af_nicole`, `af_nova`, `af_river`, `af_sarah`, `af_sky`, `am_adam`, `am_echo`, `am_eric`, `am_fenrir`, `am_liam`, `am_michael`, `am_onyx`, `am_puck`, `am_santa`, `bf_alice`, `bf_emma`, `bf_isabella`, `bf_lily`, `bm_daniel`, `bm_fable`, `bm_george`, `bm_lewis`, `ef_dora`, `em_alex`, `em_santa`, `ff_siwis`, `if_sara`, `im_nicola`, `pf_dora`, `pm_alex`, `pm_santa`.

The files are Pocket model states, not native Kokoro style vectors and not reference recordings. The source README says it synthesizes Kokoro-82M voicepacks, then derives each state with Kyutai Pocket TTS `get_state_for_audio_prompt` and exports it with `export_model_state`. A state has six layer caches and associated offsets and padding. Actual sample files inspected contain 18 safetensors entries. Cache arrays are float32 and vary in sequence length, for example `[2, 1, 106, 16, 64]` for `english_2026-10/af_heart.safetensors`. Shapes are not a compatibility proof by themselves.

The README documents a voice's original Kokoro language and says each state is intended for all seven Pocket language models. The repository builder now records all 259 state files with pinned size and SHA-256 metadata. `scripts/check_kokoro_compatibility.py` prepared every state against its matching v2 bundle, validated its Flow-LM tensor contract and provenance, and synthesized one representative voice per bundle. All 259 state preparations and all seven synthesis checks passed.

The source model card identifies CC BY 4.0. Its README says Kokoro weights and voicepacks are Apache-2.0, Pocket states/previews were made with Kyutai Pocket TTS under CC BY 4.0 and `ff_siwis` additionally derives from SIWIS material under CC BY 4.0. Kyutai's prohibited-use terms also apply. Attribution and terms must be recorded separately from the Apache-2.0 code license. This is a provenance record, not a legal determination.
## Compatibility and migration decision

| Provider and representation | Evidence | Current decision |
|---|---|---|
| Native October states, Pocket safetensors | Exact pinned records, verified size/hash for all eight, actual October runtime synthesis for each | Compatible with `english_2026-10`; gated and not redistributable |
| Kokoro-derived states, Pocket safetensors | Pinned source README and tree; all 259 states prepared and validated against their corresponding v2 bundle; one actual synthesis per bundle | Compatible with the seven pinned bundles in this tested snapshot. Additive provider namespace; refresh promotion remains gated by the same integration check. |
| WAV reference audio | Pocket ONNX v2 catalog has no Mimi encoder; PocketSynth rejects reference-audio voice cloning | Unsupported by current v2 runtime |
| April model-specific states | Model generations have different conditioning states, so April bytes are not valid October state assets | Migrate the bare bundle and eight selection IDs to their user-approved October counterparts; always load the current October state and never relabel April bytes. |

The companion brief labels the bare October bundle reference-capable, but the current v2 metadata and runtime say `supports_voice_cloning: false`, have no Mimi encoder, and reject reference audio. The user confirmed that reference-audio cloning is unsupported in v2. This task does not claim or emulate that behavior.

The user explicitly directed migration of the bare April bundle ID and all eight April native voice-selection IDs to their `english_2026-10` counterparts. PocketSynth exposes idempotent bundle and voice-ref normalizers and accepts old or canonical full voice refs when they resolve to the active October bundle. Runtime preparation loads the current October catalog state, never April state bytes. PocketSynth has no persisted settings store; consuming applications should persist the normalized target ID only after target preparation succeeds, and preserve the original selection as unresolved if preparation fails.
## Reproduction notes

The upstream checks used Hugging Face repository metadata at the immutable revisions above. Native file downloads used the already authorized Hugging Face account and matched the committed catalog pins. Kokoro state files were downloaded to the normal OnnxVoice cache only. `scripts/check_kokoro_compatibility.py` passed all 259 state preparations and seven finite, non-empty 24 kHz synthesis checks. This report does not claim subjective listening validation or speaker identity equivalence.
