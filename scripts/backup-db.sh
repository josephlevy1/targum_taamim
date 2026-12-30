#!/bin/bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DB_PATH="$PROJECT_ROOT/data/app.db"
BACKUP_DIR="$PROJECT_ROOT/data/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/app_${TIMESTAMP}.db"
TMP_FILE="$BACKUP_DIR/.app_${TIMESTAMP}.db.partial"
STAMP_FILE="$BACKUP_DIR/.app_${TIMESTAMP}.stamp"
MAX_BACKUPS=24  # Backups are only kept when the database has changed

# Ensure DB exists
if [ ! -f "$DB_PATH" ]; then
  echo "[$(date)] SKIP: Database not found at $DB_PATH"
  exit 0
fi

mkdir -p "$BACKUP_DIR"

LATEST=$(ls -1 "$BACKUP_DIR"/app_*.db 2>/dev/null | sort | tail -n 1 || true)

# A backup's mtime is the moment it started, so a newer backup already
# contains everything in the database and its write-ahead log.
if [ -n "$LATEST" ] && [ "$LATEST" -nt "$DB_PATH" ] &&
  { [ ! -s "$DB_PATH-wal" ] || [ "$LATEST" -nt "$DB_PATH-wal" ]; }; then
  echo "[$(date)] SKIP: No changes since $LATEST"
  exit 0
fi

trap 'rm -f "$TMP_FILE" "$TMP_FILE-journal" "$TMP_FILE-shm" "$TMP_FILE-wal" "$STAMP_FILE"' EXIT
touch "$STAMP_FILE"

# Use SQLite .backup for WAL-safe consistent snapshots
sqlite3 "$DB_PATH" ".backup '$TMP_FILE'"

# Verify integrity (immutable: do not create -shm/-wal files beside the backup)
if [ "$(sqlite3 "file:$TMP_FILE?mode=ro&immutable=1" "PRAGMA integrity_check;")" != "ok" ]; then
  echo "[$(date)] ERROR: Backup integrity check failed: $BACKUP_FILE" >&2
  exit 1
fi

if [ -n "$LATEST" ] && cmp -s "$TMP_FILE" "$LATEST"; then
  touch -r "$STAMP_FILE" "$LATEST"
  echo "[$(date)] SKIP: Contents identical to $LATEST"
  exit 0
fi

touch -r "$STAMP_FILE" "$TMP_FILE"
mv "$TMP_FILE" "$BACKUP_FILE"
echo "[$(date)] Backup OK: $BACKUP_FILE ($(du -h "$BACKUP_FILE" | cut -f1))"

# Prune old backups beyond MAX_BACKUPS (names sort by time)
ls -1 "$BACKUP_DIR"/app_*.db | sort -r | tail -n +$((MAX_BACKUPS + 1)) | while IFS= read -r old; do
  rm -f "$old" "$old-shm" "$old-wal"
done

echo "[$(date)] Backups retained: $(ls -1 "$BACKUP_DIR"/app_*.db | wc -l | tr -d ' ')"
