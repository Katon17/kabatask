#!/usr/bin/env bash
# perbarui-rilis.sh — Bangun .deb, hitung checksum, lalu segarkan GitHub Release
# untuk versi yang sedang ada di src/kabatask.py — tanpa menunggu CI.
#
# Yang dikerjakan:
#   1. baca VERSION dari src/kabatask.py
#   2. bangun kabatask_<versi>_amd64.deb
#   3. buat SHA256SUMS (hanya untuk versi ini — tidak ada sisa versi lama)
#   4. buat catatan rilis lewat tools/release_notes.py
#   5. gh release edit  + gh release upload --clobber
#
# Pemakaian:
#   tools/perbarui-rilis.sh              # versi dari src/kabatask.py
#   tools/perbarui-rilis.sh --uji        # latihan: tidak menyentuh GitHub
#   tools/perbarui-rilis.sh --versi 1.5.1
#
# Butuh: dpkg-deb (bawaan Debian/Mint) dan gh (GitHub CLI) yang sudah login.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SRC="src/kabatask.py"
REPO="Katon17/kabatask"
MERAH=$'\033[31m'; HIJAU=$'\033[32m'; KUNING=$'\033[33m'; TEBAL=$'\033[1m'; RESET=$'\033[0m'

info()  { printf '%s\n' "${HIJAU}✓${RESET} $*"; }
warn()  { printf '%s\n' "${KUNING}!${RESET} $*"; }
fail()  { printf '%s\n' "${MERAH}✗${RESET} $*" >&2; exit 1; }
judul() { printf '\n%s\n' "${TEBAL}$*${RESET}"; }

UJI=0; VERSI=""
while [ $# -gt 0 ]; do
  case "$1" in
    --uji|--dry-run) UJI=1; shift ;;
    --versi) VERSI="${2:-}"; [ -n "$VERSI" ] || fail "--versi butuh nilai, contoh: --versi 1.5.1"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) fail "Argumen tidak dikenal: $1 (pakai --uji atau --versi x.y.z)" ;;
  esac
done

# ---------- 1. versi ----------
if [ -z "$VERSI" ]; then
  [ -f "$SRC" ] || fail "Tidak menemukan $SRC — jalankan dari dalam repo kabatask."
  VERSI="$(grep -oP '^VERSION\s*=\s*"\K[0-9]+\.[0-9]+\.[0-9]+' "$SRC" | head -1)"
fi
[ -n "$VERSI" ] || fail "Tidak bisa membaca VERSION dari $SRC."
TAG="v$VERSI"
DEB="kabatask_${VERSI}_amd64.deb"
info "Versi: ${TEBAL}$VERSI${RESET}  (tag $TAG)"

# ---------- 2. perkakas ----------
command -v dpkg-deb >/dev/null 2>&1 || fail "dpkg-deb tidak ada. Pasang: sudo apt install dpkg-dev"
if [ "$UJI" = "0" ]; then
  command -v gh >/dev/null 2>&1 || fail "gh (GitHub CLI) tidak ada. Pasang: sudo apt install gh  lalu  gh auth login"
  gh auth status >/dev/null 2>&1 || fail "gh belum login. Jalankan: gh auth login"
  info "gh siap dan sudah login"
else
  warn "Mode --uji: GitHub tidak akan disentuh"
fi

# ---------- 3. changelog harus valid dulu ----------
judul "Validasi catatan rilis"
python3 tools/release_notes.py --check || fail "Catatan rilis tidak valid — perbaiki CHANGELOG.md dulu."
info "Catatan rilis valid"

# ---------- 4. bangun .deb ----------
judul "Bangun paket"
[ -f build-kabatask-deb.sh ] || fail "Tidak menemukan build-kabatask-deb.sh"
chmod +x build-kabatask-deb.sh
VERSAI_SEBELUM="$(ls -1 kabatask_*_amd64.deb 2>/dev/null | tr '\n' ' ' || true)"
./build-kabatask-deb.sh
[ -f "$DEB" ] || fail "Build selesai tapi $DEB tidak ada. Cek keluaran build di atas."
info "Paket: $DEB ($(stat -c%s "$DEB") bita)"

# ---------- 5. checksum (hanya versi ini) ----------
sha256sum "$DEB" > SHA256SUMS
info "SHA256SUMS dibuat: $(cut -c1-16 SHA256SUMS)… $(awk '{print $2}' SHA256SUMS)"
if [ -n "${VERSAI_SEBELUM// /}" ]; then
  lain="$(printf '%s\n' $VERSAI_SEBELUM | grep -v "^${DEB}$" || true)"
  if [ -n "$lain" ]; then
    warn "Ada .deb versi lain di folder ini (tidak ikut diunggah): $(printf '%s ' $lain)"
  fi
fi

# ---------- 6. catatan rilis ----------
# pakai berkas sementara di luar repo supaya direktori kerja tetap bersih
CATATAN="$(mktemp -t kabatask-notes.XXXXXX.md)"
trap 'rm -f "$CATATAN"' EXIT
python3 tools/release_notes.py -o "$CATATAN"
# hanya baris "sha256  namaberkas" (64 heksadesimal di awal baris) yang dihitung
jumlah_cs="$(grep -cE '^[0-9a-f]{64}  kabatask_[0-9]+\.[0-9]+\.[0-9]+_amd64\.deb$' "$CATATAN" || true)"
jumlah_cs="${jumlah_cs:-0}"
# baris itu muncul dua kali (bagian Indonesia + Inggris) — itu benar
if [ "$jumlah_cs" -ne 2 ]; then
  warn "Jumlah baris checksum: $jumlah_cs (diharapkan 2: satu di bagian 🇮🇩, satu di 🇬🇧)"
  grep -nE '^[0-9a-f]{64}' "$CATATAN" | sed 's/^/    /' || true
else
  info "Checksum versi ini muncul di kedua bagian bahasa, tanpa sisa versi lama"
fi
# jangan sampai ada checksum versi lain
if grep -qE '^[0-9a-f]{64}  kabatask_' "$CATATAN" && \
   grep -E '^[0-9a-f]{64}  kabatask_' "$CATATAN" | grep -qv "kabatask_${VERSI}_"; then
  fail "Ada checksum versi lain di catatan rilis — generator gagal menyaring."
fi
info "Tidak ada checksum versi lama"

judul "Pratinjau bagian Verifikasi unduhan"
awk '/Verifikasi unduhan/,/^$/' "$CATATAN" | sed 's/^/    /'

# ---------- 7. kirim ke GitHub ----------
judul "Segarkan Release $TAG"
if [ "$UJI" = "1" ]; then
  warn "Mode --uji: berhenti di sini. Perintah yang akan dijalankan:"
  printf '%s\n' "    gh release edit $TAG --title \"KabaTask $TAG\" --notes-file <berkas sementara>"
  printf '%s\n' "    gh release upload $TAG $DEB SHA256SUMS --clobber"
  exit 0
fi

if ! gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
  warn "Release $TAG belum ada — akan dibuat baru."
  gh release create "$TAG" --repo "$REPO" \
     --title "KabaTask $TAG" --notes-file "$CATATAN" \
     "$DEB" SHA256SUMS
else
  gh release edit "$TAG" --repo "$REPO" --title "KabaTask $TAG" --notes-file "$CATATAN"
  info "Catatan rilis diperbarui"
  gh release upload "$TAG" --repo "$REPO" "$DEB" SHA256SUMS --clobber
  info "Aset diperbarui (.deb + SHA256SUMS)"
fi

# ---------- 8. verifikasi ----------
judul "Verifikasi"
gh release view "$TAG" --repo "$REPO" --json tagName,name,assets,updatedAt \
  --jq '"  tag     : \(.tagName)\n  judul   : \(.name)\n  diperbarui: \(.updatedAt)\n  aset    : " + ([.assets[] | "\(.name) (\(.size) B)"] | join(", "))'

printf '\n%s\n' "  Buka: https://github.com/$REPO/releases/tag/$TAG"
info "Selesai"
