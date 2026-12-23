#!/bin/bash
# Mail za prijavu s kodom, na hrvatskom. Upisuje se izravno u auth servis; ako ne krene, vraca se staro.
cd /opt/lekcija/sb || exit 1
F=docker-compose.yml; T=https://app.lekcija.ba/mail/prijava.html
st(){ echo "mail $(date -u +%FT%TZ): $1" > /opt/lekcija/app/stanje-mail.txt; chmod 644 /opt/lekcija/app/stanje-mail.txt; echo "MAIL $1"; }
zdrav(){ sleep 3; for i in $(seq 1 30); do [ "$(docker inspect -f '{{.State.Health.Status}}' supabase-auth 2>/dev/null)" = healthy ] && return 0; sleep 3; done; return 1; }
ima(){ docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' supabase-auth 2>/dev/null | grep -c "$T"; }
[ "$(ima)" = 2 ] && { st OK; exit 0; }
cp -p $F $F.prije-mail
if ! grep -q "$T" $F; then
python3 - "$F" "$T" <<'P' || { st "auth postavke nisu nadjene"; exit 1; }
import re,sys
f,t=sys.argv[1:]; s=open(f).read()
m=re.findall(r'^( +)GOTRUE_SITE_URL:.*$',s,re.M)
if len(m)!=1: sys.exit(1)
i=m[0]; subj="'{{ .Token }} je tvoj kod za Lekciju'"
new=''.join('\n%sGOTRUE_MAILER_%s: %s'%(i,k,v) for k,v in (('TEMPLATES_MAGIC_LINK',t),('TEMPLATES_CONFIRMATION',t),('SUBJECTS_MAGIC_LINK',subj),('SUBJECTS_CONFIRMATION',subj)))
s=re.sub(r'^ +GOTRUE_SITE_URL:.*$',lambda x:x.group(0)+new,s,flags=re.M); open(f,'w').write(s)
P
fi
if docker compose config -q >/dev/null 2>&1 && docker compose up -d --no-deps auth && zdrav && [ "$(ima)" = 2 ]; then st OK
else K="config=$(docker compose config -q >/dev/null 2>&1; echo $?) env=$(ima)"; cp -p $F.prije-mail $F; docker compose up -d --no-deps auth; zdrav; st "vraceno, $K"; exit 1; fi
