#!/usr/bin/env bash
# perbaiki-author.sh — Perbaiki email author commit supaya terhubung ke akun Katon17.
#
# Masalah: commit memakai email "katon@users.noreply.github.com".
# Itu bukan alamat balasan GitHub-mu — alamat yang benar untuk akun Katon17
# (user id 225383610) adalah:
#
#     225383610+Katon17@users.noreply.github.com
#
# Karena emailnya tidak cocok, GitHub tidak mengaitkan commit ke profilmu,
# sehingga halaman profil menampilkan "doesn't have any public repositories"
# dan kontribusinya nol.
#
# Skrip ini menulis ulang author+committer SEMUA commit di repo lokal.
# Isi berkas tidak berubah sama sekali — hanya metadata penulisnya.
#
# Pemakaian:
#   bash perbaiki-author.sh
#   git push --force-with-lease
#
# Aman diulang: kalau email sudah benar, tidak ada yang diubah.

set -euo pipefail

EXPECTED_NAME="Katon Bagaskoro"
EXPECTED_EMAIL="225383610+Katon17@users.noreply.github.com"

say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[!] %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m[x] %s\033[0m\n' "$*" >&2; exit 1; }

[ -d .git ] || die "Jalankan di dalam folder repo (~/kabatask). Sekarang: $(pwd)"
command -v git >/dev/null || die "git tidak ditemukan"

say "Kondisi sekarang"
git log --format='    %h  %an <%ae>' | head -10
printf '    total commit: %s\n' "$(git rev-list --count HEAD)"

CURRENT=$(git log --format='%ae' | sort -u | tr '\n' ' ')
say "Email yang dipakai: ${CURRENT}"

if [ "$CURRENT" = "$EXPECTED_EMAIL " ]; then
    say "Email sudah benar — tidak ada yang perlu diubah."
    exit 0
fi

say "Menulis ulang author & committer semua commit"
warn "Isi berkas TIDAK berubah. Hanya nama+email penulis yang diperbaiki."
printf '    nama  : %s\n    email : %s\n\n' "$EXPECTED_NAME" "$EXPECTED_EMAIL"

git config user.name  "$EXPECTED_NAME"
git config user.email "$EXPECTED_EMAIL"

# -r = ikut pindahkan juga commit yang jadi induk dari commit lain
# --root = mulai dari commit pertama
git rebase -r --root --exec 'git commit --amend --no-edit --reset-author' \
    >/dev/null 2>&1 || die "Rebase gagal. Coba 'git rebase --abort' lalu laporkan outputnya."

say "Selesai — hasilnya:"
git log --format='    %h  %an <%ae>' | head -10
printf '\n'
printf '    committer juga sudah diperbaiki:\n'
git log --format='    %h  %cn <%ce>' | head -3

say "Verifikasi cepat"
git status --short | head -5
python3 guitest.py 2>/dev/null | tail -1 || warn "guitest.py tidak dijalankan (bukan blocker)."

cat <<'EOF'

──────────────────────────────────────────────────────────────
Langkah terakhir — push paksa (WAJIB, karena riwayat ditulis ulang):

    git push --force-with-lease

Lalu buka https://github.com/Katon17/kabatask/commits/main
Commit harus menampilkan avatar dan nama akunmu, bukan huruf abu-abu.
Profil https://github.com/Katon17 juga akan mulai menghitung kontribusi
(perlu beberapa menit untuk refresh).

CATATAN SOAL 2026:
Kalau setelah ini profil tetap menampilkan 0 kontribusi, itu bukan salah
commit-mu. Grafik kontribusi GitHub hanya menghitung tanggal yang sudah
berjalan. Kalau jam sistemmu (atau tanggal di repo) berada di tahun depan
dibanding waktu server GitHub, kontribusinya tidak akan muncul sampai
tanggal itu tiba. Commit-nya tetap sah dan tetap terhubung ke akunmu.
──────────────────────────────────────────────────────────────
EOF
