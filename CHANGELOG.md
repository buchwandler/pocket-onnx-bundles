# Changelog

## 0.1.0 - Unreleased

### Changed

- Replaced the active Pocket model source with the verified v2 ONNX bundle set at a pinned upstream
  revision. The catalog now contains seven bundles and advertises only the verified mixed INT8
  profile.
- Documented v2 provenance, upstream license terms, unsupported encoder-based voice cloning, and
  the coordinated catalog cutover requirements.
- Moved the Kyutai reference-voice catalog to Voicefolio; preserved public
  `kyutai-tts-voices:<id>` values, and did not affect Pocket bundle IDs or predefined voice states.

### Added

- Non-Python Pocket ONNX bundle catalog repository.
- Schema v1 for multi-artifact, multi-precision Pocket bundles.
- OnnxVoice-driven verification and scheduled refresh workflows with same-snapshot deterministic
  rebuild checks.
- Metadata-only catalog of revision-pinned Kyutai reference voice WAV prompts with per-file
  license provenance.
