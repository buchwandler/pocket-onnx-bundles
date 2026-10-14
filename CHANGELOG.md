# Changelog

## 0.1.0 - Unreleased

### Changed

- Moved the Kyutai reference-voice catalog to Voicefolio; preserved public `kyutai-tts-voices:<id>` values, and did not affect Pocket bundle IDs or predefined voice states.

### Added

- Non-Python Pocket ONNX bundle catalog repository.
- Schema v1 for multi-artifact, multi-precision Pocket bundles.
- Bootstrap catalog for the v2 multilingual bundle set.
- OnnxVoice-driven verification and scheduled refresh workflows.
- Metadata-only catalog of revision-pinned Kyutai reference voice WAV prompts with per-file license provenance.
