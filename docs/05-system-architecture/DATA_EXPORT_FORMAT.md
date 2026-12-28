# Data Export Format

SKYLAR can export user data for portability and backup. This document defines the format.

## Format

- One JSON file per export.
- Top-level keys: `version`, `exported_at`, `user`, `conversations`, `memories`, `documents`, `settings`.
- `version` is an integer. Increment it when the schema changes.
- All timestamps are ISO-8601 UTC.

## Versioning

- v1: initial format (this document).
- A new version must be able to read the previous version.
- Old versions are not deleted; they are kept for migration.

## Import

- Import reads the `version` field and migrates if needed.
- Import never overwrites existing data without an explicit flag.

## Files

- Export file name: `skylar-export-<date>.json`.
- Store exports outside the data directory to avoid accidental deletion.