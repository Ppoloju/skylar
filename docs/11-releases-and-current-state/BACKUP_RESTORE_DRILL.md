# Backup Restore Drill

Encrypted backups are created by `scripts/backup.py`. This drill verifies that a backup can be restored on a fresh machine.

## Prerequisites

- A backup file (`.db` encrypted with the backup passphrase).
- The backup passphrase (stored outside the machine).
- A clean working directory.

## Drill steps

1. Copy the backup file to the drill machine.
2. Run `uv run python scripts/backup.py restore --file <backup> --target <data_dir>`.
3. Enter the passphrase when prompted.
4. Start the API against the restored data directory.
5. Verify: chat history, memories, and documents are present.
6. Run `uv run python scripts/tasks.py check` against the restored DB.

## Pass criteria

- Restore completes without error.
- All user data is present.
- Backend check passes.

## Frequency

Run the drill quarterly and after any change to the backup format. Record the date and result here.