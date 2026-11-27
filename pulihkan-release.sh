#!/usr/bin/env bash
# pulihkan-release.sh — Membuat ulang Release v1.5.0 (beserta .deb + SHA256SUMS)
# tanpa menunggu CI, langsung dari laptopmu.
#
# Kenapa perlu skrip ini:
#   `gh release delete v1.5.0 --cleanup-tag --yes` menghapus rilis DAN tag-nya.
#   Rilis baru hanya dibuat otomatis kalau ada PUSH baru ke main.
#   Kalau push tidak terjadi (mis. `git commit --allow-empty` gagal / dibatalkan),
#   rilisnya tidak pernah kembali. Skrip ini membuatnya langsung.
#
# Pemakaian:
#   cd ~/kabatask
#   bash pulihkan-release.sh
#
# Butuh: gh (GitHub CLI) yang sudah login. Kalau belum:
#   sudo apt install gh && gh auth login

set -euo pipefail

TAG="v1.5.0"
TITLE="KabaTask $TAG"

say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[!] %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m[x] %s\033[0m\n' "$*" >&2; exit 1; }

[ -d .git ] || die "Jalankan di dalam folder repo (~/kabatask). Sekarang: $(pwd)"
[ -f src/kabatask.py ] || die "src/kabatask.py tidak ditemukan — folder ini bukan repo KabaTask?"
[ -f .github/RELEASE_NOTES.md ] || die ".github/RELEASE_NOTES.md tidak ditemukan."

VER=$(grep -oP '^VERSION = "\K[0-9.]+' src/kabatask.py)
say "Versi di source: $VER (tag: $TAG)"
[ "$TAG" = "v$VER" ] || warn "Tag tidak sama dengan VERSION — periksa dulu."

# ------------------------------------------------------------------ gh?
if ! command -v gh >/dev/null 2>&1; then
    cat <<'EOF'

GitHub CLI (gh) belum terpasang. Pilih salah satu:

  A. Pasang gh lalu jalankan skrip ini lagi:
       sudo apt install gh
       gh auth login
       bash pulihkan-release.sh

  B. Tanpa gh — pakai browser (2 menit):
       1. Buka https://github.com/Katon17/kabatask/releases/new
       2. "Choose a tag"  -> ketik  v1.5.0  -> klik "Create new tag on publish"
       3. Target branch   -> main
       4. Title           -> KabaTask v1.5.0
       5. Description     -> salin isi .github/RELEASE_NOTES.md
       6. Attach binary   -> seret kabatask_1.5.0_amd64.deb dan SHA256SUMS
       7. Publish release

EOF
    exit 1
fi

gh auth status >/dev/null 2>&1 || die "gh belum login. Jalankan: gh auth login"

# ------------------------------------------------------------------ build
say "Membangun paket .deb"
if [ -x build-kabatask-deb.sh ]; then
    ./build-kabatask-deb.sh
else
    chmod +x build-kabatask-deb.sh
    ./build-kabatask-deb.sh
fi

DEB=$(ls -1t kabatask_*.deb 2>/dev/null | head -1)
[ -n "$DEB" ] || die "Build gagal — tidak ada kabatask_*.deb"
printf '    %s (%s)\n' "$DEB" "$(du -h "$DEB" | cut -f1)"

say "Menghitung checksum"
sha256sum "$DEB" > SHA256SUMS
cat SHA256SUMS

# ------------------------------------------------------------------ release
if gh release view "$TAG" >/dev/null 2>&1; then
    warn "Release $TAG sudah ada — hanya mengunggah ulang asetnya."
    gh release upload "$TAG" "$DEB" SHA256SUMS --clobber
else
    say "Membuat release $TAG pada branch main"
    gh release create "$TAG" \
        --target main \
        --title "$TITLE" \
        --notes-file .github/RELEASE_NOTES.md \
        "$DEB" SHA256SUMS
fi

say "Selesai"
printf '    Release : https://github.com/Katon17/kabatask/releases/tag/%s\n' "$TAG"
printf '    Unduhan : https://github.com/Katon17/kabatask/releases/download/%s/%s\n' "$TAG" "$DEB"
printf '\n    Cek:\n      gh release view %s\n' "$TAG"
