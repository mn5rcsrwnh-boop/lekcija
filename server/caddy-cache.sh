#!/bin/bash
# Preglednik uvijek provjeri ima li nove verzije stranice i aplikacije.
C=/etc/caddy/Caddyfile
grep -q 'Cache-Control no-cache' $C && exit 0
cp -a $C $C.prije-cache
sed -i -E 's#^([[:space:]]*)root \* /opt/lekcija/(app|site)[[:space:]]*$#&\n\1header Cache-Control no-cache#' $C
if grep -q 'Cache-Control no-cache' $C && caddy validate --config $C --adapter caddyfile >/dev/null 2>&1 && systemctl reload caddy; then echo "CACHE OK"
else cp -a $C.prije-cache $C; systemctl reload caddy; echo "CACHE vraceno na staro"; exit 1; fi
