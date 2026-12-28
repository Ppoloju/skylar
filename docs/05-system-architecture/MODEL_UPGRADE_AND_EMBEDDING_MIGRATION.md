# Model Upgrade and Embedding Migration Plan

Local models change over time. Swapping an embedding model makes old memory vectors incompatible. This plan defines a safe migration.

## Problem

- Memory and document passages are stored as vectors.
- A new embedding model produces vectors of a different shape or scale.
- Old vectors cannot be compared with new ones.

## Migration steps

1. Record the current embedding model name and version in the database (add a column if missing).
2. Before switching models, export all memories and passages to a portable file (JSON).
3. Switch `EMBEDDING_MODEL` and `EMBEDDING_PROVIDER` in `.env`.
4. Re-embed every memory and passage with the new model.
5. Verify counts match the export.
6. Keep the old export for 30 days in case of rollback.

## Rollback

1. Restore the old model settings.
2. Re-embed from the export, or restore from a pre-migration backup.

## Compatibility rule

Never mix vectors from two models in the same index. If a migration is interrupted, rebuild the whole index from the export.