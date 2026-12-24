#!/bin/bash
# Slozi Lekciju za iPhone na Macu i pokrene je u simulatoru. Bez lozinke; sve ide u mapu ~/Lekcija.
set -eo pipefail
stani(){ echo; echo "STOP: $1"; exit 1; }
[ "$(uname)" = Darwin ] || stani "ovo radi samo na Macu"
echo "Mac: macOS $(sw_vers -productVersion), $(uname -m), slobodno $(df -g "$HOME" | awk 'NR==2{print $4}') GB"
X=$(ls -d /Applications/Xcode*.app 2>/dev/null | sort | tail -1 || true)
[ -n "$X" ] || stani "nema Xcodea. Instaliraj Xcode iz App Storea, otvori ga jednom, prihvati uvjete i ponovi."
export DEVELOPER_DIR="$X/Contents/Developer"
V=$(xcodebuild -version 2>/dev/null | awk 'NR==1{print $2}') || true
[ -n "$V" ] || stani "otvori Xcode jednom, prihvati uvjete i pricekaj da zavrsi, pa ponovi."
[ "${V%%.*}" -ge 26 ] || stani "Xcode je $V, a treba 26 ili noviji."
echo "Xcode $V"
B="$HOME/Lekcija"; mkdir -p "$B"; cd "$B"

if ! { command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 22 ]; }; then
  A=$(uname -m); [ "$A" = x86_64 ] && A=x64
  if [ ! -x node/bin/node ]; then
    echo "Preuzimam Node (samo u mapu Lekcija)..."
    U=https://nodejs.org/dist/latest-v22.x
    L=$(curl -fsSL $U/SHASUMS256.txt | grep "darwin-$A.tar.gz") || stani "Node nije dostupan"
    F=$(echo "$L" | awk '{print $2}'); curl -fsSL -o "$F" "$U/$F"
    echo "$L" | shasum -a 256 -c - >/dev/null || stani "Node nije ispravno preuzet"
    rm -rf node; mkdir node; tar xzf "$F" -C node --strip-components=1; rm -f "$F"
  fi
  export PATH="$B/node/bin:$PATH"
fi
echo "Node $(node -v)"

echo "Preuzimam Lekciju..."
mkdir -p kod; curl -fsSL https://codeload.github.com/mn5rcsrwnh-boop/lekcija/tar.gz/refs/heads/main | tar xz -C kod --strip-components=1
cd kod/mobile
npm install --no-audit --no-fund --loglevel=error
npm run web
if [ -d ios ]; then npx cap sync ios; else npx cap add ios; fi
npx capacitor-assets generate --ios
P=ios/App/App/Info.plist
plutil -replace ITSAppUsesNonExemptEncryption -bool NO $P
plutil -replace UIUserInterfaceStyle -string Light $P
plutil -replace CFBundleDevelopmentRegion -string hr $P
plutil -replace CFBundleLocalizations -json '["hr"]' $P
plutil -replace NSCameraUsageDescription -string 'Kamera služi za slikanje diplome kad instruktor traži potvrdu obrazovanja.' $P
plutil -replace NSPhotoLibraryUsageDescription -string 'Odabir slike diplome kad instruktor traži potvrdu obrazovanja.' $P

tel(){ xcrun simctl list devices available | grep -E '^ +iPhone' | tail -1 | grep -oE '[0-9A-F-]{36}' || true; }
D=$(tel)
if [ -z "$D" ]; then echo "Preuzimam iPhone simulator (vise GB, traje)..."; xcodebuild -downloadPlatform iOS; D=$(tel); fi
[ -n "$D" ] || stani "nema iPhone simulatora. U Xcodeu: Settings, Components, iOS."
echo "Gradim, prvi put traje nekoliko minuta..."
xcodebuild -project ios/App/App.xcodeproj -scheme App -sdk iphonesimulator -destination "id=$D" -derivedDataPath dd CODE_SIGNING_ALLOWED=NO -quiet build > "$B/gradnja.txt" 2>&1 || { grep -E 'error:' "$B/gradnja.txt" | head -5; stani "gradnja nije uspjela. Posalji sliku ovoga."; }
xcrun simctl boot "$D" 2>/dev/null || true
open -a "$DEVELOPER_DIR/Applications/Simulator.app"
xcrun simctl bootstatus "$D" -b >/dev/null
xcrun simctl install "$D" dd/Build/Products/Debug-iphonesimulator/App.app
xcrun simctl launch "$D" ba.lekcija.app >/dev/null
echo; echo "GOTOVO: Lekcija je otvorena u simulatoru."
