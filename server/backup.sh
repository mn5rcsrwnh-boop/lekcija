#!/bin/bash
# Nocna kopija u Oracle Object Storage. Adresa za slanje je samo na serveru, u /opt/lekcija/.backup-url
set -o pipefail; umask 077
U=$(cat /opt/lekcija/.backup-url) || exit 1
D=$(date +%d); W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
st(){ echo "kopija $(date -u +%FT%TZ): $1" > /opt/lekcija/app/stanje-kopija.txt; chmod 644 /opt/lekcija/app/stanje-kopija.txt; }
docker exec supabase-db pg_dumpall --no-unlogged-table-data -U supabase_admin | gzip > $W/db.gz || docker exec supabase-db pg_dumpall --no-unlogged-table-data -U postgres | gzip > $W/db.gz || { st GRESKA; exit 1; }
curl -sf -T $W/db.gz "${U}lekcija-db-$D.sql.gz" || { st GRESKA; exit 1; }
if [ -d /opt/lekcija/sb/volumes/storage ]; then tar czf $W/f.tgz -C /opt/lekcija/sb/volumes storage && curl -sf -T $W/f.tgz "${U}lekcija-files-$D.tgz" || { st GRESKA; exit 1; }; fi
st OK; echo "BACKUP OK $(date)"
