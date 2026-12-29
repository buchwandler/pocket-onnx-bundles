# Pocket TTS ONNX v2 pinned inventory

## Snapshot and method

- Hub repository: `theoracleguy/pocket-tts-onnx-v2`
- Requested revision: `main`
- Resolved revision: `0c029662c84b23f8c61496528a9379884984670f`
- Hub model card license: `cc-by-4.0`; its `README.md` says the model exports are Kyutai Pocket TTS weights and repeats Kyutai's prohibited-use terms. The README identifies the source weights as `kyutai/pocket-tts-without-voice-cloning@a7056f505a4a8ca72d8b5fb1440071d6f1a35739` and the exporter as MIT at `lomotron/pocket-tts-onnx-export@8f52199533098963fe1cbd90bed35bb20d871b5e`.
- The complete pinned Hub tree contains 49 files under `onnx/` across seven bundle directories, plus `README.md`, `FILES.txt`, and `.gitattributes`. The seven bundles are Dutch, French, English 2026-10, German, Italian, Portuguese, and Spanish.
- The 49 `onnx/` files were downloaded at the resolved SHA and their byte lengths and SHA-256 digests were computed locally. All 28 ONNX graphs (four per bundle) opened as CPU sessions with ONNX Runtime 1.32.0. Parsing all graphs found no external tensor data.

## Artifact inventory

All paths below are relative to the upstream repository. `float32` and `int8` describe graph precision; other formats name the static artifact format. `bundle_metadata` is the actual upstream `bundle.json`. No `mimi_encoder.onnx` or equivalent encoder is present in any bundle.

| Bundle | Role | Precision/format | Upstream path | Bytes | SHA-256 | External ONNX data |
|---|---|---|---|---:|---|---|
| dutch | bundle_metadata | json | `onnx/dutch/bundle.json` | 25442 | `cc8abd6b625e7d1765b034ad8a829687df268928edd02ebcd2713ed93943264e` | none |
| dutch | tokenizer | sentencepiece | `onnx/dutch/tokenizer.model` | 59454 | `6f99bae414f08c9cb88a3370204afc5e860dbfa0e3df074be423c84f91990d6b` | none |
| dutch | bos_conditioning | float32 | `onnx/dutch/bos_before_voice.npy` | 4224 | `3742d9e48130efe11190f243ce6c41bacb03bde30a4b6d2525cb7e52974d2d09` | none |
| dutch | flow_lm_main | int8 | `onnx/dutch/flow_lm_main_int8.onnx` | 76341079 | `b4a5ddabcb47a8bc8ad4186f81d049eb49b763c84b9f9d29baee87b356e736c2` | none |
| dutch | flow_lm_flow | float32 | `onnx/dutch/flow_lm_flow.onnx` | 39097094 | `ba1ebb5a90ec48e3745f9b9243d7449667599d7852a3813387dad039beba31ee` | none |
| dutch | mimi_decoder | float32 | `onnx/dutch/mimi_decoder.onnx` | 41471925 | `76fe7ea70850ccf0e7c63d114e371c806b591458f3d77da0c6e2d7b66db7b0c5` | none |
| dutch | text_conditioner | float32 | `onnx/dutch/text_conditioner.onnx` | 16388343 | `445669d6dc3fca5aec4928d23fdd430910c6f3c2fdef863f1baa73bc5f4ab038` | none |
| english_2026-10 | bundle_metadata | json | `onnx/english_2026-10/bundle.json` | 25462 | `0f752e9e071b59be7237a544abde7f7551fccb954a911311ab684a788778f571` | none |
| english_2026-10 | tokenizer | sentencepiece | `onnx/english_2026-10/tokenizer.model` | 59339 | `d461765ae179566678c93091c5fa6f2984c31bbe990bf1aa62d92c64d91bc3f6` | none |
| english_2026-10 | bos_conditioning | float32 | `onnx/english_2026-10/bos_before_voice.npy` | 4224 | `ba091d858b647e7a1d7e57f3436ecbb03d97bb250fdeae61368d4cd1b6f3d5ea` | none |
| english_2026-10 | flow_lm_main | int8 | `onnx/english_2026-10/flow_lm_main_int8.onnx` | 76341079 | `7ff11f5d6d9910ad55d7f0db3a1e059207b73b70158a80472e69ae95b176b33f` | none |
| english_2026-10 | flow_lm_flow | float32 | `onnx/english_2026-10/flow_lm_flow.onnx` | 39097094 | `a689a0d10530719fe729db5ee2c01677a3b2fbecb9cc9d36b8e4aeab8b83f627` | none |
| english_2026-10 | mimi_decoder | float32 | `onnx/english_2026-10/mimi_decoder.onnx` | 41471925 | `cac8c3e042ed4fbd9a719742fee44b1c735909945528e91c9f1f05d562dd57ec` | none |
| english_2026-10 | text_conditioner | float32 | `onnx/english_2026-10/text_conditioner.onnx` | 16388343 | `3406d572f8976c3d5e631582a09d1020070e8b1ed946ea88f8522c8ccd7e455a` | none |
| french | bundle_metadata | json | `onnx/french/bundle.json` | 25443 | `315339fcacae249516ff5c3b2631914dccd22b8e3760c31f944d29a7017b8e37` | none |
| french | tokenizer | sentencepiece | `onnx/french/tokenizer.model` | 60690 | `dd8dc8cfad3c4b3711a8629ede27d5be934eb98bcb00462bf91ed40fb8f6f38a` | none |
| french | bos_conditioning | float32 | `onnx/french/bos_before_voice.npy` | 4224 | `eef2136f54ed9edd30f7830b290458dff69ab03d0a5f0510e034d222ddae1d0a` | none |
| french | flow_lm_main | int8 | `onnx/french/flow_lm_main_int8.onnx` | 76341079 | `0d7893f07a3eea0a9939ecd9a907e90a63252ee1013016c021a87c91a00b3899` | none |
| french | flow_lm_flow | float32 | `onnx/french/flow_lm_flow.onnx` | 39097094 | `9821148dac10dde26b4a6f8694462e95cdfea249ad678f600914641704e5e33e` | none |
| french | mimi_decoder | float32 | `onnx/french/mimi_decoder.onnx` | 41471925 | `2d25f3fda2a08aee5d1a49793e128e2b9cd2b6bbf452ac53272fcb67f4c5bee7` | none |
| french | text_conditioner | float32 | `onnx/french/text_conditioner.onnx` | 16388343 | `3b5805484111b3e1eda9429de0a69e694add479a28b96e094cc962894ad269b7` | none |
| german | bundle_metadata | json | `onnx/german/bundle.json` | 25443 | `2dae04f3cd0aa0df58a8debe59ec3dab06291424bd6e853bb9553f0dd2d4e9c1` | none |
| german | tokenizer | sentencepiece | `onnx/german/tokenizer.model` | 60347 | `b3d6fb751a0bbc0b18df78687a03c11e4f2fbb0fa4b8f85e83064cd9d80ee34b` | none |
| german | bos_conditioning | float32 | `onnx/german/bos_before_voice.npy` | 4224 | `6f0a678f8584bceb9b872d108a2466587575a834076edefd3d912ef884fa5e9e` | none |
| german | flow_lm_main | int8 | `onnx/german/flow_lm_main_int8.onnx` | 76341079 | `6f1854a443dafd96773263a420b9dc140083c4ed75d6c55e541c4ab69b7b1790` | none |
| german | flow_lm_flow | float32 | `onnx/german/flow_lm_flow.onnx` | 39097094 | `c350343db74b4f154e3b6ef6e279b25ffd47ca7bf84e129aa1f281c892853644` | none |
| german | mimi_decoder | float32 | `onnx/german/mimi_decoder.onnx` | 41471925 | `75458731e13c273c240f53237c91921a1094a0fe633608cd6f7d6ba5455630ca` | none |
| german | text_conditioner | float32 | `onnx/german/text_conditioner.onnx` | 16388343 | `c08be1fe8afc6111282d9b5f5dc2d28f9ff7499036e43257139c1e17b26870bd` | none |
| italian | bundle_metadata | json | `onnx/italian/bundle.json` | 25446 | `4d3f7cfd3b193362314c759bd4ce1bab061f1e3fbee6114f3abf638a1a7f37a1` | none |
| italian | tokenizer | sentencepiece | `onnx/italian/tokenizer.model` | 60905 | `1ef32ed65d0264239fb9d9ecb36a089a637f6e6c5c5a1a8e7df37ce486ec21da` | none |
| italian | bos_conditioning | float32 | `onnx/italian/bos_before_voice.npy` | 4224 | `b2d655de50f0db070a868c3a2255249f9bc8a20870d3e4ae10986685ac0fee83` | none |
| italian | flow_lm_main | int8 | `onnx/italian/flow_lm_main_int8.onnx` | 76341079 | `e30718f322128d550ebf38ca4c808c93d068e5bcb92f1158673f13136e599fd1` | none |
| italian | flow_lm_flow | float32 | `onnx/italian/flow_lm_flow.onnx` | 39097094 | `03c282ade091dc4980da296b064319da4f00f09a0fee102b0ddd31fd885b0e62` | none |
| italian | mimi_decoder | float32 | `onnx/italian/mimi_decoder.onnx` | 41471925 | `f8838aa788856a18291783297125fbc4097dcd9221a3d213e721b9f974c669df` | none |
| italian | text_conditioner | float32 | `onnx/italian/text_conditioner.onnx` | 16388343 | `6e8d970dbfc7a1e63e3ead7db3471ba190654ba299298ab7210bd290dc97d106` | none |
| portuguese | bundle_metadata | json | `onnx/portuguese/bundle.json` | 25452 | `3d66dfa1d5e96f0684d4d89e98c18b5ad821ac4245046284d6f4ab4ff86d05fa` | none |
| portuguese | tokenizer | sentencepiece | `onnx/portuguese/tokenizer.model` | 61351 | `fe9db388dc987c8a26bb88789d2f20989e68e00d8534442a141ecccec21cedba` | none |
| portuguese | bos_conditioning | float32 | `onnx/portuguese/bos_before_voice.npy` | 4224 | `128db9146200a2d6deb346259cc35d86a952c11b5c5c8cac1687c9595fb4d777` | none |
| portuguese | flow_lm_main | int8 | `onnx/portuguese/flow_lm_main_int8.onnx` | 76341079 | `a3e04c7aeb7bb15897c22280be70d96d297dcc3d0a291fa2b3d164e1f6336978` | none |
| portuguese | flow_lm_flow | float32 | `onnx/portuguese/flow_lm_flow.onnx` | 39097094 | `9984cb4a888e332932f49a1abef7989ee31fb39b3256e8ff09a9cc1865cd4cda` | none |
| portuguese | mimi_decoder | float32 | `onnx/portuguese/mimi_decoder.onnx` | 41471925 | `1c1bbaa1ff8428f0fbe384a70a3da4540acdb2914b365197c1548a2080aa47a0` | none |
| portuguese | text_conditioner | float32 | `onnx/portuguese/text_conditioner.onnx` | 16388343 | `eb559030c37ad935c5b5f025d61928598790a1254e059a2c794d475786a88d24` | none |
| spanish | bundle_metadata | json | `onnx/spanish/bundle.json` | 25446 | `309b711f81d58cb3e977f7ff988070af497b91b25025653b6a0e8f586d2ab6f7` | none |
| spanish | tokenizer | sentencepiece | `onnx/spanish/tokenizer.model` | 61063 | `9714c8ce180d8147ab4c1406cd759619828f95d7000c87c41dc9ccec527a3e89` | none |
| spanish | bos_conditioning | float32 | `onnx/spanish/bos_before_voice.npy` | 4224 | `961594efd70c2f33cf66bc8acafaa77ab275b8818db8382e4761bb23df166f6e` | none |
| spanish | flow_lm_main | int8 | `onnx/spanish/flow_lm_main_int8.onnx` | 76341079 | `6ac12c7e93729bf63262c4c687cc8f475f7218ab41121575bb92a316f77e84c0` | none |
| spanish | flow_lm_flow | float32 | `onnx/spanish/flow_lm_flow.onnx` | 39097094 | `aa69c2e32b709f199ae24d6d3baf7ab000d8365e22d6cd658835b8ce63456fb0` | none |
| spanish | mimi_decoder | float32 | `onnx/spanish/mimi_decoder.onnx` | 41471925 | `c5b9175451def9c306a7e0fbffacc1671af0e2adf1f4080d11fa9020b9c03c86` | none |
| spanish | text_conditioner | float32 | `onnx/spanish/text_conditioner.onnx` | 16388343 | `536bf4edd3990a643abb9d7a9ec6e072ff53dde8bc2e4d157e7e9d8b4b82cb8f` | none |

## Contracts and profile evidence

All seven `bundle.json` files describe a 24,000 Hz model with `conditioning_dim: 1024`, `samples_per_frame: 1920`, and 18 flow-LM recurrent state entries. Actual CPU graph signatures were the same across all seven language bundles:

- `text_conditioner.onnx`: `token_ids` int64 `[1, seq_len]` -> `embeddings` float32 `[1, seq_len, 1024]`.
- `flow_lm_main_int8.onnx`: `sequence` float32 `[1, seq_len, 32]`, `text_embeddings` float32 `[1, text_len, 1024]`, plus `state_0` through `state_17`; outputs `conditioning` float32 `[1,1024]`, `eos_logit` float32 `[1,1]`, and `out_state_0` through `out_state_17`. State dtype and dimensions follow each `bundle.json` manifest.
- `flow_lm_flow.onnx`: `c` float32 `[batch,1024]`, `s` and `t` float32 `[batch,1]`, `x` float32 `[batch,32]` -> `flow_dir` float32 `[dynamic,32]`.
- `mimi_decoder.onnx`: `latent` float32 `[1,seq_len,32]` plus `state_0` through `state_55`; outputs `audio_frame` float32 `[1,1,dynamic]` and `out_state_0` through `out_state_55`.

The observed artifact matrix is one mixed profile per language: int8 Flow-LM main; float32 flow, decoder, and text conditioner; float32 BOS data; one SentencePiece tokenizer. There is no verified FP32 Flow-LM main, INT8 flow, INT8 decoder, INT8 text conditioner, or ONNX encoder. Do not copy the former profile label onto a different mapping without updating and testing consumer semantics.

The state manifest and metadata do not establish tokenizer special IDs, actual end-to-end inference parity, default voice availability, or custom voice compatibility; those require runtime/reference validation. Hub API `file_exists` returned false for `voices/dutch/alex.safetensors` and `voices/english_2026-10/alex.safetensors` at this revision. More broadly, the pinned Hub tree has no `voices/` directory. Thus the ONNX export tree does not ship voice snapshots or a Mimi encoder for WAV voice cloning.

## Upstream integrity and licensing caveats

`FILES.txt` claims 105 artifacts: the 49 ONNX-tree files plus 56 `voices/<bundle>/<voice>.safetensors` files. The pinned Hub tree has only 52 files total, so all 56 listed voice files are absent and cannot be catalogued from this snapshot. The upstream `FILES.txt` also gives stale sizes and SHA-256 values for every one of the seven `onnx/<bundle>/bundle.json` files. Direct downloads and SHA-256 calculations found that the other 42 ONNX-tree files match `FILES.txt`; all seven manifest mismatches are recorded in the table above. Build catalog hashes from bytes at the pinned revision, not this inconsistent `FILES.txt`.

The model card reports CC BY 4.0 and the README documents attribution/prohibited-use terms. Do not redistribute absent voice states or claim their licensing has been independently verified. Keep `pocket-onnx-bundles`' software repository license separate from the model license. This inventory does not make a legal determination.

## Proposed catalog mapping and unresolved compatibility

For each of the seven bundle paths, the first seven rows map to the correspondingly named stable roles shown in the table. Use a generation identity that includes v2 and the immutable source SHA. Advertise only the observed mixed precision profile after graph/runtime/reference synthesis checks. The missing encoder means WAV-derived voice cloning cannot be claimed for these ONNX bundles. The absent voice-state files also mean the README's described Kokoro-derived presets cannot be loaded from this snapshot. Record this as a runtime capability restriction unless a separately reviewed, licensed, pinned source is approved; do not silently add an alternate upstream.

Reference: [pinned model card](https://huggingface.co/theoracleguy/pocket-tts-onnx-v2/tree/0c029662c84b23f8c61496528a9379884984670f), [Kyutai Pocket TTS model card](https://huggingface.co/kyutai/pocket-tts), and [pinned exporter](https://github.com/lomotron/pocket-tts-onnx-export/tree/8f52199533098963fe1cbd90bed35bb20d871b5e).
