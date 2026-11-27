#!/usr/bin/env bash
# rilis-baru.sh — Siapkan rilis baru dalam satu perintah.
#
# Yang dikerjakan:
#   1. naikkan VERSION di src/kabatask.py
#   2. sisipkan kerangka bagian baru di CHANGELOG.md (heading 🇮🇩 dan 🇬🇧)
#   3. buka CHANGELOG di editor supaya kamu isi poin perubahannya
#   4. jalankan `release_notes.py --check` (gagal kalau kerangka belum lengkap)
#   5. commit + push  ->  CI membangun .deb dan membuat GitHub Release
#
# Pemakaian:
#   tools/rilis-baru.sh 1.5.2            # naik ke versi 1.5.2
#   tools/rilis-baru.sh 1.6.0 --tanpa-push   # siapkan saja, push manual
#   tools/rilis-baru.sh patch            # otomatis: patch / minor / major
#
# Aman dijalankan berulang: kalau versi sudah ada, skrip berhenti tanpa mengubah apa pun.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SRC="src/kabatask.py"
CHANGELOG="CHANGELOG.md"
MERAH=$'\033[31m'; HIJAU=$'\033[32m'; KUNING=$'\033[33m'; TEBAL=$'\033[1m'; RESET=$'\033[0m'

info()  { printf '%s\n' "${HIJAU}✓${RESET} $*"; }
warn()  { printf '%s\n' "${KUNING}!${RESET} $*"; }
fail()  { printf '%s\n' "${MERAH}✗${RESET} $*" >&2; exit 1; }
judul() { printf '\n%s\n' "${TEBAL}$*${RESET}"; }

# ---------- 0. argumen ----------
[ $# -ge 1 ] || fail "Pemakaian: tools/rilis-baru.sh <versi|patch|minor|major> [--tanpa-push]"
TARGET="$1"; PUSH=1
for a in "$@"; do [ "$a" = "--tanpa-push" ] && PUSH=0; done

# ---------- 1. versi sekarang ----------
[ -f "$SRC" ] || fail "Tidak menemukan $SRC — jalankan dari dalam repo kabatask."
SEKARANG="$(grep -oP '^VERSION\s*=\s*"\K[0-9]+\.[0-9]+\.[0-9]+' "$SRC" | head -1)"
[ -n "$SEKARANG" ] || fail "Tidak menemukan baris VERSION = \"x.y.z\" di $SRC."
info "Versi sekarang: ${TEBAL}$SEKARANG${RESET}"

# ---------- 2. tentukan versi tujuan ----------
IFS=. read -r MA MI PA <<<"$SEKARANG"
case "$TARGET" in
  patch) BARU="$MA.$MI.$((PA + 1))" ;;
  minor) BARU="$MA.$((MI + 1)).0" ;;
  major) BARU="$((MA + 1)).0.0" ;;
  *)
    [[ "$TARGET" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] \
      || fail "Versi tidak valid: '$TARGET' (contoh: 1.5.2, patch, minor, major)."
    BARU="$TARGET" ;;
esac

# versi harus lebih tinggi
python3 - "$SEKARANG" "$BARU" <<'PY' || fail "Versi $BARU tidak lebih tinggi dari $SEKARANG."
import sys
a = tuple(int(x) for x in sys.argv[1].split("."))
b = tuple(int(x) for x in sys.argv[2].split("."))
sys.exit(0 if b > a else 1)
PY
info "Versi baru:    ${TEBAL}$BARU${RESET}"

# ---------- 3. cegah dobel ----------
if grep -qE "^##\s*\[$BARU\]" "$CHANGELOG"; then
  fail "CHANGELOG.md sudah punya bagian \"## [$BARU]\". Batalkan dulu, atau pakai versi lain."
fi

# ---------- 4. kerja di direktori yang bersih ----------
if [ -n "$(git status --porcelain)" ]; then
  warn "Ada perubahan yang belum di-commit:"
  git status --short | sed 's/^/    /'
  fail "Commit atau stash dulu supaya rilisnya bersih (git stash)."
fi
info "Direktori kerja bersih"

# ---------- 5. naikkan VERSION ----------
python3 - "$SRC" "$SEKARANG" "$BARU" <<'PY'
import re, sys
path, lama, baru = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(path, encoding="utf-8").read()
s2, n = re.subn(r'^VERSION\s*=\s*"' + re.escape(lama) + r'"',
                f'VERSION = "{baru}"', s, count=1, flags=re.MULTILINE)
if n != 1:
    sys.exit("Gagal mengganti VERSION di " + path)
open(path, "w", encoding="utf-8").write(s2)
PY
info "VERSION: $SEKARANG → $BARU"

# ---------- 6. sisipkan kerangka CHANGELOG ----------
TANGGAL="$(date +%Y-%m-%d)"
python3 - "$CHANGELOG" "$BARU" "$TANGGAL" <<'PY'
import sys
path, ver, tgl = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(path, encoding="utf-8").read()

kerangka = f"""## [{ver}] — {tgl}

### 🇮🇩 Ditambahkan
- Tulis perubahan dalam Bahasa Indonesia di sini.

### 🇬🇧 Added
- Write the changes in English here.

"""

# sisipkan tepat sebelum bagian versi tertinggi yang ada
import re
m = re.search(r"^##\s*\[[0-9]+\.[0-9]+\.[0-9]+\]", s, re.MULTILINE)
if m:
    s = s[:m.start()] + kerangka + s[m.start():]
else:
    s = s.rstrip("\n") + "\n\n" + kerangka
open(path, "w", encoding="utf-8").write(s)
PY
info "Kerangka CHANGELOG untuk $BARU disisipkan (tanggal $TANGGAL)"

# ---------- 7. buka editor ----------
EDITOR_CMD="${VISUAL:-${EDITOR:-}}"
if [ -z "$EDITOR_CMD" ]; then
  for e in nano micro vim vi; do command -v "$e" >/dev/null 2>&1 && EDITOR_CMD="$e" && break; done
fi
judul "Isi poin perubahan di CHANGELOG.md"
printf '%s\n' "  Bagian yang baru ada di paling atas. Ganti kalimat contohnya."
printf '%s\n\n' "  Wajib menyisakan heading 🇮🇩 dan 🇬🇧 — kalau dihapus, validasi akan gagal."
read -rp "Buka CHANGELOG sekarang dengan ${EDITOR_CMD:-editor}? [Y/n] " jawab
if [[ ! "$jawab" =~ ^[Nn] ]]; then
  ${EDITOR_CMD:-nano} "$CHANGELOG"
fi

# ---------- 8. validasi ----------
judul "Validasi catatan rilis"
if ! python3 tools/release_notes.py --check; then
  fail "Kerangka belum lengkap. Perbaiki CHANGELOG.md lalu jalankan skrip ini lagi."
fi
info "Catatan rilis valid"

# masih ada kalimat contoh? peringatkan
if grep -q "Tulis perubahan dalam Bahasa Indonesia di sini" "$CHANGELOG"; then
  warn "CHANGELOG masih berisi kalimat contoh — jangan rilis sebelum diganti."
  read -rp "Lanjut commit juga? [y/N] " lanjut
  [[ "$lanjut" =~ ^[Yy] ]] || fail "Dibatalkan. Isi CHANGELOG dulu."
fi

# ---------- 9. pratinjau ----------
judul "Pratinjau catatan rilis"
python3 tools/release_notes.py | head -16 | sed 's/^/    /'
printf '%s\n' "    ... (potong, lihat lengkap: python3 tools/release_notes.py)"

# ---------- 10. commit + push ----------
judul "Commit"
git add -A
git commit -q -m "release: v$BARU"
info "Commit dibuat: release: v$BARU"

if [ "$PUSH" = "1" ]; then
  printf '\n'
  read -rp "Push sekarang? CI akan membangun .deb + membuat Release v$BARU. [Y/n] " dorong
  if [[ ! "$dorong" =~ ^[Nn] ]]; then
    git push
    info "Sudah di-push. Pantau CI: https://github.com/Katon17/kabatask/actions"
  else
    warn "Belum di-push. Jalankan sendiri: git push"
  fi
else
  warn "Mode --tanpa-push: commit dibuat, belum di-push."
fi

judul "Selesai"
printf '%s\n' "  Versi    : $SEKARANG → ${TEBAL}$BARU${RESET}"
printf '%s\n' "  Berikutnya: CI membuat Release otomatis."
printf '%s\n' "  Kalau rilis perlu disegarkan dari laptop: tools/perbarui-rilis.sh"
