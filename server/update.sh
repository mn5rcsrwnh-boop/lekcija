#!/bin/bash
# Pokrece se na serveru (root) svaki put kad se promijeni ova datoteka ili nesto u mapi server/.
# Sve ovdje mora biti sigurno za ponovno pokretanje. Bez lozinki i kljuceva: spremiste je javno.
set -e
cd "$(dirname "$0")"
install -m 700 pull.sh /opt/lekcija/pull.sh.novo && mv -f /opt/lekcija/pull.sh.novo /opt/lekcija/pull.sh
python3 predmeti.py /opt/lekcija
bash caddy-cache.sh
python3 instruktor.py
bash admin.sh
install -m 700 javi.py /opt/lekcija/javi.py
echo "*/10 * * * * root /opt/lekcija/javi.py >> /var/log/lekcija-javi.log 2>&1" > /etc/cron.d/lekcija-javi
python3 /opt/lekcija/javi.py
python3 izgled.py
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < sigurnost.sql
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < video.sql
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < potvrda.sql
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < poruke.sql
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < raspored.sql
docker exec -i supabase-db psql -U supabase_admin -d postgres -v ON_ERROR_STOP=1 -q < otkazi-probu.sql
install -m 700 poruke.py /opt/lekcija/poruke.py
echo "* * * * * root /opt/lekcija/poruke.py >> /var/log/lekcija-poruke.log 2>&1" > /etc/cron.d/lekcija-poruke
# Slike dokumenata ne smiju u kopiju: nocna kopija mora koristiti ovu verziju backup.sh.
K=$(grep -rhoE '/[^ ;&|]*backup[^ ;&|]*\.sh' /etc/cron.d /etc/crontab /var/spool/cron 2>/dev/null | sort -u || true)
[ -n "$K" ] || { echo "KOPIJA: ne znam gdje je skripta"; exit 1; }
for f in $K; do [ "$(readlink -f "$f")" = "$(readlink -f backup.sh)" ] || install -m 700 backup.sh "$f"; done
install -m 700 video.py /opt/lekcija/video.py
echo "* * * * * root /opt/lekcija/video.py >> /var/log/lekcija-video.log 2>&1" > /etc/cron.d/lekcija-video
python3 /opt/lekcija/video.py
python3 sigurnost.py
python3 raspored.py
bash mail.sh || echo "MAIL: vidi stanje-mail.txt"
python3 seo.py
python3 verzija.py
