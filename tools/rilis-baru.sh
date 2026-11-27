#!/usr/bin/env bash
# rilis-baru.sh — Siapkan rilis baru dalam satu perintah.
#
# Pemakaian:
#   tools/rilis-baru.sh patch            # 1.5.2 -> 1.5.3
#   tools/rilis-baru.sh minor            # 1.5.2 -> 1.6.0
#   tools/rilis-baru.sh 1.6.0            # versi eksplisit
#   tools/rilis-baru.sh --lanjutkan      # selesaikan perubahan yang tertunda
#   tools/rilis-baru.sh --batalkan       # kembalikan VERSION & CHANGELOG ke HEAD
#
# Aman dari kondisi "setengah jadi":
#   * kalau kamu membatalkan (Ctrl-C / jawab tidak / validasi gagal),
#     semua perubahan skrip ini otomatis dikembalikan
#   * kalau perubahan tertunda ditemukan, skrip menawarkan melanjutkan
#     alih-alih menolak dengan "direktori kerja kotor"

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

versi_dari() {   # versi_dari <berkas-atau-"-">
  if [ "$1" = "-" ]; then cat; else cat "$1"; fi |
    sed -n 's/^VERSION *= *"\([0-9][0-9.]*\)".*/\1/p' | head -1
}

# ============================================================
# 0. Rollback — kembalikan berkas yang diubah skrip ini
# ============================================================
kembalikan() {
  git checkout -- "$SRC" "$CHANGELOG" 2>/dev/null || true
  rm -f "$CHANGELOG".save
  info "Perubahan skrip dibatalkan; $SRC dan $CHANGELOG kembali ke HEAD"
}

if [ "${1:-}" = "--batalkan" ]; then
  judul "Batalkan perubahan tertunda"
  git diff --stat -- "$SRC" "$CHANGELOG" | sed 's/^/    /' || true
  kembalikan
  printf '\n%s\n' "  Status sekarang:"
  git status --short | grep -v '^$' | sed 's/^/    /' || echo "    (bersih)"
  exit 0
fi

# ============================================================
# 1. Baca keadaan repo
# ============================================================
[ -f "$SRC" ] || fail "Tidak menemukan $SRC — jalankan dari dalam repo kabatask."

V_HEAD="$(git show "HEAD:$SRC" 2>/dev/null | versi_dari -)"
V_KINI="$(versi_dari "$SRC")"
[ -n "$V_KINI" ] || fail "Tidak bisa membaca VERSION dari $SRC."

CHANGELOG_BERSIH=1
git diff --quiet -- "$CHANGELOG" 2>/dev/null || CHANGELOG_BERSIH=0

# berkas lain yang kotor (selain dua berkas yang dikelola skrip ini)
LAIN="$(git status --porcelain | grep -vE "^( M|M |MM) (${SRC}|${CHANGELOG})$" || true)"

judul "Keadaan repo"
printf '%s\n' "  VERSION di HEAD : ${V_HEAD:-?}"
printf '%s\n' "  VERSION di kerja: $V_KINI"

# ============================================================
# 2. Mode "lanjutkan" — perubahan tertunda dari run sebelumnya
# ============================================================
TERTUNDA=0
if [ "$V_KINI" != "$V_HEAD" ] || [ "$CHANGELOG_BERSIH" = "0" ]; then
  TERTUNDA=1
fi

if [ "${1:-}" = "--lanjutkan" ]; then
  [ "$TERTUNDA" = "1" ] || fail "Tidak ada perubahan tertunda untuk dilanjutkan."
  [ "$V_KINI" != "$V_HEAD" ] || fail "VERSION belum dinaikkan — jalankan tanpa --lanjutkan."
  MODE="lanjut"
  TARGET="$V_KINI"
elif [ "$TERTUNDA" = "1" ]; then
  warn "Ada perubahan tertunda dari percobaan rilis sebelumnya:"
  printf '%s\n' "    VERSION: ${V_HEAD} -> $V_KINI"
  [ "$CHANGELOG_BERSIH" = "0" ] && printf '%s\n' "    $CHANGELOG sudah memuat kerangka $V_KINI"
  printf '\n%s\n' "  Pilih:"
  printf '%s\n' "    1) lanjutkan rilis $V_KINI  (isi changelog lalu commit)"
  printf '%s\n' "    2) batalkan                 (kembalikan ke HEAD)"
  read -rp "  Pilihan [1/2]: " pilih
  case "$pilih" in
    1) MODE="lanjut"; TARGET="$V_KINI" ;;
    *) kembalikan; exit 0 ;;
  esac
else
  MODE="baru"
fi

# ============================================================
# 3. Tentukan versi tujuan (mode baru)
# ============================================================
if [ "$MODE" = "baru" ]; then
  [ $# -ge 1 ] || fail "Pemakaian: tools/rilis-baru.sh <versi|patch|minor|major> [--tanpa-push]"
  PUSH=1
  for a in "$@"; do [ "$a" = "--tanpa-push" ] && PUSH=0; done
  ARG="${1:-}"

  IFS=. read -r MA MI PA <<<"$V_KINI"
  case "$ARG" in
    patch) TARGET="$MA.$MI.$((PA + 1))" ;;
    minor) TARGET="$MA.$((MI + 1)).0" ;;
    major) TARGET="$((MA + 1)).0.0" ;;
    *)
      [[ "$ARG" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] \
        || fail "Versi tidak valid: '$ARG' (contoh: 1.5.3, patch, minor, major)."
      TARGET="$ARG" ;;
  esac

  python3 - "$V_KINI" "$TARGET" <<'PY' || fail "Versi $TARGET tidak lebih tinggi dari $V_KINI."
import sys
a = tuple(int(x) for x in sys.argv[1].split("."))
b = tuple(int(x) for x in sys.argv[2].split("."))
sys.exit(0 if b > a else 1)
PY

  if grep -qE "^##\s*\[$TARGET\]" "$CHANGELOG"; then
    fail "$CHANGELOG sudah punya bagian \"## [$TARGET]\". Pakai versi lain."
  fi

  # direktori kerja harus bersih — kalau tidak, commit rilis akan ikut memuat
  # perubahan lain yang tidak ada hubungannya
  if [ -n "$(git status --porcelain)" ]; then
    warn "Ada perubahan yang belum di-commit di luar kendali skrip ini:"
    git status --short | sed 's/^/    /'
    fail "Simpan dulu (\`git stash\` atau \`git commit\`), lalu jalankan lagi."
  fi
  info "Direktori kerja bersih"
else
  PUSH=1
  for a in "$@"; do [ "$a" = "--tanpa-push" ] && PUSH=0; done
  if [ -n "$LAIN" ]; then
    warn "Ada perubahan lain di luar $SRC/$CHANGELOG:"
    printf '%s\n' "$LAIN" | sed 's/^/    /'
  fi
  info "Melanjutkan rilis $TARGET yang tertunda"
fi

# ============================================================
# 4. Pasang jaring pengaman
# ============================================================
DIUBAH=0
bersihkan() {
  local kode=$?
  if [ "$DIUBAH" = "1" ] && [ "$kode" != "0" ]; then
    printf '\n%s\n' "${MERAH}✗ Dibatalkan.${RESET} Mengembalikan $SRC dan $CHANGELOG…" >&2
    git checkout -- "$SRC" "$CHANGELOG" 2>/dev/null || true
    rm -f "$CHANGELOG".save
    printf '%s\n' "${HIJAU}✓${RESET} Repo kembali bersih." >&2
  fi
}
trap bersihkan EXIT INT TERM

# ============================================================
# 5. Naikkan VERSION (hanya mode baru)
# ============================================================
if [ "$MODE" = "baru" ]; then
  python3 - "$SRC" "$V_KINI" "$TARGET" <<'PY'
import re, sys
path, lama, baru = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(path, encoding="utf-8").read()
s2, n = re.subn(r'^VERSION\s*=\s*"' + re.escape(lama) + r'"',
                f'VERSION = "{baru}"', s, count=1, flags=re.MULTILINE)
if n != 1:
    sys.exit("Gagal mengganti VERSION di " + path)
open(path, "w", encoding="utf-8").write(s2)
PY
  DIUBAH=1
  info "VERSION: $V_KINI → $TARGET"

  # ==========================================================
  # 6. Sisipkan kerangka CHANGELOG
  # ==========================================================
  TANGGAL="$(date +%Y-%m-%d)"
  python3 - "$CHANGELOG" "$TARGET" "$TANGGAL" <<'PY'
import re, sys
path, ver, tgl = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(path, encoding="utf-8").read()
kerangka = f"""## [{ver}] — {tgl}

### 🇮🇩 Ditambahkan
- Tulis perubahan dalam Bahasa Indonesia di sini.

### 🇬🇧 Added
- Write the changes in English here.

"""
m = re.search(r"^##\s*\[[0-9]+\.[0-9]+\.[0-9]+\]", s, re.MULTILINE)
if m:
    s = s[:m.start()] + kerangka + s[m.start():]
else:
    s = s.rstrip("\n") + "\n\n" + kerangka
open(path, "w", encoding="utf-8").write(s)
PY
  info "Kerangka CHANGELOG untuk $TARGET disisipkan (tanggal $TANGGAL)"
else
  DIUBAH=1
  info "VERSION sudah $TARGET, kerangka CHANGELOG sudah ada — langsung ke editor"
fi

# ============================================================
# 7. Editor
# ============================================================
EDITOR_CMD="${VISUAL:-${EDITOR:-}}"
if [ -z "$EDITOR_CMD" ]; then
  for e in nano micro vim vi; do command -v "$e" >/dev/null 2>&1 && EDITOR_CMD="$e" && break; done
fi
judul "Isi poin perubahan di $CHANGELOG"
printf '%s\n' "  Bagian $TARGET ada di paling atas. Ganti kalimat contohnya."
printf '%s\n\n' "  Wajib menyisakan heading 🇮🇩 dan 🇬🇧 — kalau dihapus, validasi gagal."
read -rp "Buka $CHANGELOG sekarang dengan ${EDITOR_CMD:-editor}? [Y/n] " jawab
if [[ "$jawab" =~ ^[Nn] ]]; then
  warn "Editor dilewati."
else
  ${EDITOR_CMD:-nano} "$CHANGELOG"
  rm -f "$CHANGELOG".save      # cadangan editor (micro) tidak perlu di repo
fi

# ============================================================
# 8. Validasi
# ============================================================
judul "Validasi catatan rilis"
python3 tools/release_notes.py --check \
  || fail "Kerangka belum lengkap. Perbaiki $CHANGELOG lalu jalankan: tools/rilis-baru.sh --lanjutkan"
info "Catatan rilis valid"

if grep -q "Tulis perubahan dalam Bahasa Indonesia di sini" "$CHANGELOG"; then
  warn "CHANGELOG masih berisi kalimat contoh."
  read -rp "Lanjut commit juga? [y/N] " lanjut
  [[ "$lanjut" =~ ^[Yy] ]] || fail "Dibatalkan. Isi $CHANGELOG dulu, lalu: tools/rilis-baru.sh --lanjutkan"
fi

# ============================================================
# 9. Pratinjau
# ============================================================
judul "Pratinjau catatan rilis"
python3 tools/release_notes.py | head -16 | sed 's/^/    /'
printf '%s\n' "    ... (lengkap: python3 tools/release_notes.py)"

# ============================================================
# 10. Commit
# ============================================================
judul "Commit"
rm -f "$CHANGELOG".save
git add "$SRC" "$CHANGELOG"
git commit -q -m "release: v$TARGET"
DIUBAH=0        # sudah aman: perubahan tersimpan di commit
info "Commit dibuat: release: v$TARGET"

if [ "$PUSH" = "1" ]; then
  printf '\n'
  read -rp "Push sekarang? CI akan menerbitkan Release v$TARGET. [Y/n] " dorong
  if [[ "$dorong" =~ ^[Nn] ]]; then
    warn "Belum di-push. Jalankan sendiri: git push"
  else
    git push
    info "Sudah di-push. Pantau: https://github.com/Katon17/kabatask/actions"
  fi
else
  warn "Mode --tanpa-push: commit dibuat, belum di-push."
fi

judul "Selesai"
printf '%s\n' "  Versi: $V_HEAD → ${TEBAL}$TARGET${RESET}"
printf '%s\n' "  Kalau rilis perlu disegarkan dari laptop: tools/perbarui-rilis.sh"
