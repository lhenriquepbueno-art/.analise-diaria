#!/bin/bash
# scripts/backup.sh — Backup do banco SQLite para S3
set -euo pipefail

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_PATH="/home/ubuntu/app/backend/data/trading.db"
BACKUP_FILE="trading_$TIMESTAMP.db"
S3_BUCKET="trading-llm-backups-production"

echo "💾 Iniciando backup: $BACKUP_FILE"

# Cria uma cópia segura do SQLite (sem corromper)
sqlite3 "$DB_PATH" ".backup /tmp/$BACKUP_FILE"

# Comprime
gzip /tmp/$BACKUP_FILE

# Envia para S3
aws s3 cp /tmp/${BACKUP_FILE}.gz \
    s3://$S3_BUCKET/db-backups/${BACKUP_FILE}.gz \
    --storage-class STANDARD_IA

# Limpa arquivo temporário
rm /tmp/${BACKUP_FILE}.gz

echo "✅ Backup enviado: s3://$S3_BUCKET/db-backups/${BACKUP_FILE}.gz"
