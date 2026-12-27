# skylar-module-voice

An independent project in the SKYLAR ecosystem: module **E06 — Voice Intelligence**.

| Field | Value |
|---|---|
| Module ID | E06 |
| Module name | Voice Intelligence |
| Series | E-series (existing capability boundary) |
| Proposed/actual repository | `skylar-module-voice` |
| Current status | PROPOSED independent repository; capability exists in the central monolith |
| Contract | SKYLAR module HTTP contract v1 (frozen v1.0.0) |
| Canonical spec file | `idea/part-05-repository-and-setup.md` (see note on naming conflict below) |
| Detailed catalog source | [Existing module catalog (E01–E11)](../../architecture/EXISTING_MODULE_CATALOG.md) |
| Related records | `RESEARCH` module profile in [module-research](../../research/module-research/EXISTING_MODULE_RESEARCH.md), `REQ`/`ROADMAP` entries in [MODULE_BY_MODULE_ROADMAP](../../roadmap/part-04/MODULE_BY_MODULE_ROADMAP.md), identifier in [repository registry](../../roadmap/part-08/REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md) |


## Purpose
Own speech-to-text, text-to-speech and audio engine interfaces.

## Scope and responsibilities
- Speech-to-text with faster-whisper, text-to-speech with Piper (resident worker), engine interfaces, worker lifecycle, audio clip types.
- Extract: `SpeechToText` and `TextToSpeech` interfaces, engines, worker lifecycle and audio clip types.

## Requirements
Derived requirement from Parts 2–4; original voice requirements in `idea/part-03-voice-models-brain-tutor.md` and ledger in `idea/part-06-implementation-plan.md`.

## Architecture
Module owns engines, worker process lifecycle and transient audio. Central keeps microphone permission UI, playback controls, kill-switch integration and route auth. Package is already well isolated behind protocols; needs standalone FastAPI wrapper and own config.

## Dependencies
No required core dependency. Optional local Whisper/Piper model files kept outside Git.

## Interfaces (API boundary)
Transcribe, synthesize and engine-status capabilities; audio bytes follow the declared media format.

## Permissions
Audio is untrusted input. Temporary files are private and deleted. No long-term audio history by default. GPL/Piper boundary stays as ADR-013/014: invoke as a separate process and document licence duties.

## Security boundaries
Engine failure handling, timeout, corrupt audio, worker shutdown, telemetry-free logs; Piper invoked as separate process (GPL boundary).

## Configuration
Own `.env.example`; voice model paths outside Git; fake STT/TTS engines for CPU-light tests; sample WAV; own worker process management.

## Integration approach
Central adapter behind flag; central keeps UI/auth/kill-switch; Piper invoked as a separate process. Wave 1B candidate.

## Repository naming and URL
- Repository: `skylar-module-voice`
- GitHub: not created (proposed)
- Local clone: `none`

## Implementation status
PROPOSED independent repository. Capability IMPLEMENTED in central monolith; repository not created.

## Verification status
Central capability verified by voice backend tests and `ChatVoice.test.tsx`/`VoiceControls.test.tsx`; live microphone/speaker not exercised in the 2026-12-26 audit (Gate 6B was closed earlier on real hardware). Independent module not implemented.

## Remaining work
- Add standalone FastAPI wrapper, own config, demo with fake engines, packaging and licence notices; create repository after approval.

## Traceability
- Lifecycle stage: Implementation → Modules and Integration (`docs/08-modules-and-integration/`)
- Upstream: [Original vision and scope](../../01-idea-and-vision/README.md) → [Research](../../02-research-and-discovery/README.md) → [Requirements](../../03-requirements-and-scope/README.md) → [Architecture](../../05-system-architecture/README.md)
- Downstream: [Testing and evaluation](../../09-testing-and-evaluation/README.md) → [Current state](../../11-releases-and-current-state/README.md) → [Roadmap](../../12-roadmap-and-evolution/README.md)
- Unresolved links: exact requirement IDs for per-module first-slice approval are recorded in the module profile; where evidence is absent the link is marked unresolved.

> **Naming conflict note:** `idea/part-05-repository-and-setup.md` (17 December 2026 addendum) and the canonical catalogs (`docs/architecture/EXISTING_MODULE_CATALOG.md`, `SPECIALISED_MODULE_CATALOG.md`, `REPOSITORY_NAMING_AND_DESCRIPTION_REGISTRY.md`) disagree on some E-series and M-series titles. This file uses the canonical catalog and registry titles. The conflict is recorded in the 2026-12-27 centralization report and is not silently resolved.

## Existing evidence
ADR-013/014 licence boundary; Q15/A6 affects Stage E claims.

## Notes
Extraction complexity: Low–Medium. Existing code: `backend/packages/voice/voice/` (`engines`, `whisper`, `piper`, `piper_worker`, `types`), voice routes; UI `frontend/src/api/speech.ts`, `VoiceControls.tsx`, `ChatVoice.test.tsx`.
