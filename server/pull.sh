#!/bin/bash
# Svake 3 minute: preuzmi spremiste; kopiraj app/ i site/; ako se server/ promijenio, pokreni server/update.sh.
U="${LK_URL:-https://codeload.github.com/mn5rcsrwnh-boop/lekcija/tar.gz/refs/heads/main}"
B="${LK_BASE:-/opt/lekcija}"
exec 9>"$B/.pull-lock"; flock -n 9 || exit 0
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
curl -sfL -m 60 --max-filesize 30000000 -o "$W/a.tgz" "$U" || exit 0
N=$(gzip -dc "$W/a.tgz" 2>/dev/null | sha256sum | cut -d' ' -f1)
[ "$N" = "$(cat "$B/.pull-sha" 2>/dev/null)" ] && exit 0
mkdir "$W/x" && tar xzf "$W/a.tgz" -C "$W/x" --strip-components=1 --no-same-owner || exit 1
cd "$W/x" || exit 1
echo "$N" > "$B/.pull-sha"
for d in app site; do
  [ -d "$d" ] && [ ! -L "$d" ] || continue
  find "$d" -type f -print0 | while IFS= read -r -d '' f; do install -D -m 644 "$f" "$B/$f.novo" && mv -f "$B/$f.novo" "$B/$f"; done
done
R="nije bilo promjena"
if [ -f server/update.sh ]; then
  S=$(find server -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -d' ' -f1)
  if [ "$S" != "$(cat "$B/.server-sha" 2>/dev/null)" ]; then
    echo "$S" > "$B/.server-sha"
    if timeout 900 bash server/update.sh 9>&-; then R=OK; else R="GRESKA $?"; fi
  fi
fi
echo "azurirano $(date -u +%FT%TZ), server: $R" > "$B/app/stanje.txt"; chmod 644 "$B/app/stanje.txt"
echo "AZURIRANO $(date) server: $R"
