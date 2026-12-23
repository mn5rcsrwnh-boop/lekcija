#!/bin/bash
# Mail za prijavu s kodom, na hrvatskom. Ako auth servis ne krene, vrati se staro stanje.
cd /opt/lekcija/sb || exit 1
F=docker-compose.override.yml; M='# lekcija-mail-1'
st(){ echo "mail $(date -u +%FT%TZ): $1" > /opt/lekcija/app/stanje-mail.txt; chmod 644 /opt/lekcija/app/stanje-mail.txt; echo "MAIL $1"; }
zdrav(){ for i in $(seq 1 30); do [ "$(docker inspect -f '{{.State.Health.Status}}' supabase-auth 2>/dev/null)" = healthy ] && return 0; sleep 3; done; return 1; }
grep -qs "$M" $F && exit 0
[ -f $F ] && ! grep -q '^# lekcija-mail' $F && { st "override vec postoji, nije mijenjano"; exit 1; }
cat > $F <<Y
$M
services:
  auth:
    environment:
      GOTRUE_MAILER_TEMPLATES_MAGIC_LINK: https://app.lekcija.ba/mail/prijava.html
      GOTRUE_MAILER_TEMPLATES_CONFIRMATION: https://app.lekcija.ba/mail/prijava.html
      GOTRUE_MAILER_SUBJECTS_MAGIC_LINK: '{{ .Token }} je tvoj kod za Lekciju'
      GOTRUE_MAILER_SUBJECTS_CONFIRMATION: '{{ .Token }} je tvoj kod za Lekciju'
Y
if ! docker compose config 2>/dev/null | grep -q 'mail/prijava.html'; then rm -f $F; st "postavka se ne ucitava, vraceno"; exit 1; fi
if docker compose up -d --no-deps auth && zdrav; then st OK
else rm -f $F; docker compose up -d --no-deps auth; zdrav; st "auth nije krenuo, vraceno"; exit 1; fi
