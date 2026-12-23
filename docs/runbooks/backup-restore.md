# PostgreSQL backup and restore

Status: backup and restore into a throwaway server were tested on 2026-12-23 (evidence in
`docs/metrics-and-evidence.md`). Restoring into the live Compose database was **not** tested.

## Back up

```bash
scripts/backup-postgres.sh            # writes to ~/backups (mode 700), outside the repository
```

It dumps `reliantops_db` in custom format and the roles without password hashes, checks that
the dump can be listed, and prints sizes and SHA-256 checksums. Backups contain data: never
commit them.

## Check that a backup restores

```bash
scripts/restore-check.sh ~/backups/<dump file> ~/backups/<roles file>
```

It restores into a throwaway container (no network, no volume), prints exact row counts and the
migration revision, and removes that container. The live database is not touched.

## What the 2026-12-23 test showed

- Real database (2 tables, 0 service rows, migration `3fab77afbf8b`, 7.7 MB): dump 4,221 bytes in
  0.79 s; restore onto a fresh server in 0.8 s; schema dumps identical (108 lines each); the
  sequence state carried over.
- Data round trip: 10,000 synthetic rows (2,000 NULL descriptions, 8,000 non-ASCII, fixed
  timestamps) in a throwaway copy; dump 267,586 bytes in 0.36 s; restore into a second fresh
  server in 0.91 s; row count and an MD5 checksum over every column matched.

## Limits and not tested

- One run on a small local database; not a recovery time or recovery point objective.
- Restoring into the live Compose volume, and the API reconnecting afterwards, were not tested.
- Backups are manual; no schedule, retention or off-machine copy exists.
- Large databases, concurrent writes during a backup and a corrupted dump were not tested.
- Two backups of identical data have different checksums (the dump header carries a timestamp):
  a checksum shows that a file is intact, not that two backups hold the same data.
