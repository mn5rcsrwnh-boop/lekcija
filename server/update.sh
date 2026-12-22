#!/bin/bash
# Pokrece se na serveru (root) svaki put kad se promijeni ova datoteka ili nesto u mapi server/.
# Sve ovdje mora biti sigurno za ponovno pokretanje. Bez lozinki i kljuceva: spremiste je javno.
set -e
cd "$(dirname "$0")"
install -m 700 pull.sh /opt/lekcija/pull.sh.novo && mv -f /opt/lekcija/pull.sh.novo /opt/lekcija/pull.sh
python3 predmeti.py /opt/lekcija
bash caddy-cache.sh
python3 verzija.py
