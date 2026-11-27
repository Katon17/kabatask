#!/usr/bin/env bash
# buat-repo.sh — Buat repo GitHub + push KabaTask, langsung dari terminal.
#
# Pemakaian:
#   bash buat-repo.sh
#
# Skrip ini menawarkan dua jalur:
#   1. GitHub CLI (gh)  — paling mudah, sekali login langsung jalan
#   2. curl + token     — tanpa install apa pun, cukup tempel Personal Access Token
#
# Aman dijalankan berulang: kalau repo sudah ada, ia tidak menimpanya.

set -u

USER_NAME="Katon17"
REPO_NAME="kabatask"
VISIBILITY="${1:-public}"      # public | private
DESC_ID="Task manager super ringan untuk laptop tua — Python stdlib saja, nol dependensi"
DESC_EN="A lightweight task manager for older laptops — Python stdlib only, zero dependencies"

say()  { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[!] %s\033[0m\n' "$*"; }
die()  { printf '\033[1;31m[x] %s\033[0m\n' "$*" >&2; exit 1; }

# ---------------------------------------------------------------- prasyarat
command -v git >/dev/null 2>&1 || die "git tidak ditemukan. Pasang dulu: sudo apt install git"

[ -d .git ] || die "Jalankan skrip ini di dalam folder repo (~/kabatask). Sekarang: $(pwd)"
[ -f README.md ] || die "README.md tidak ada. Patch belum diterapkan? Coba: git am < ~/Downloads/kabatask-v1.5.0.patch"

if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
    die "Belum ada commit. Terapkan patch dulu:
    cd ~/kabatask
    git am < ~/Downloads/kabatask-v1.5.0.patch"
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo main)"
[ "$BRANCH" = "HEAD" ] && BRANCH="main"

say "Repo lokal siap"
printf '    folder   : %s\n' "$(pwd)"
printf '    branch   : %s\n' "$BRANCH"
printf '    commit   : %s\n' "$(git log --oneline -1)"
printf '    berkas   : %s\n' "$(git ls-files | wc -l)"
printf '    target   : https://github.com/%s/%s (%s)\n' "$USER_NAME" "$REPO_NAME" "$VISIBILITY"

# ---------------------------------------------------------------- jalur 1: gh
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    say "GitHub CLI terdeteksi & sudah login — memakai jalur gh"
    if gh repo view "$USER_NAME/$REPO_NAME" >/dev/null 2>&1; then
        warn "Repo $USER_NAME/$REPO_NAME sudah ada, melewati pembuatan."
    else
        gh repo create "$USER_NAME/$REPO_NAME" \
            "--$VISIBILITY" \
            --description "$DESC_ID | $DESC_EN" \
            --source=. --remote=origin --push || die "gh repo create gagal"
        say "Repo dibuat & kode sudah di-push"
        gh repo view "$USER_NAME/$REPO_NAME" --web >/dev/null 2>&1 || true
        exit 0
    fi
else
    say "GitHub CLI tidak ada / belum login"
fi

# ---------------------------------------------------------------- jalur 2: curl
say "Jalur manual: butuh Personal Access Token (scope: repo)"
cat <<'EOF'
    Buat token di: https://github.com/settings/tokens/new
      - Note        : buat-repo kabatask
      - Expiration  : 30 days (atau sesuai selera)
      - Scopes      : centang  [x] repo
    Lalu salin token (diawali ghp_ atau github_pat_)

EOF

if [ -t 0 ]; then
    printf 'Tempel token (tidak akan ditampilkan): '
    stty -echo; read -r TOKEN; stty echo; echo
else
    read -r TOKEN
fi
[ -n "${TOKEN:-}" ] || die "Token kosong — dibatalkan."

say "Membuat repo di GitHub…"
HTTP=$(curl -sS -o /tmp/gh_create.json -w '%{http_code}' \
    -X POST https://api.github.com/user/repos \
    -H "Authorization: token $TOKEN" \
    -H "Accept: application/vnd.github+json" \
    -d "{\"name\":\"$REPO_NAME\",\"description\":\"$DESC_ID | $DESC_EN\",\"private\":$([ "$VISIBILITY" = private ] && echo true || echo false)}")

case "$HTTP" in
  201) say "Repo berhasil dibuat: https://github.com/$USER_NAME/$REPO_NAME" ;;
  422) warn "Repo sepertinya sudah ada (HTTP 422) — lanjut ke push." ;;
  401) die "Token tidak valid atau kedaluwarsa (HTTP 401)." ;;
  *)   printf 'Respons GitHub:\n'; cat /tmp/gh_create.json; die "Gagal membuat repo (HTTP $HTTP)" ;;
esac

# ---------------------------------------------------------------- push
say "Menyiapkan remote & push"
if git remote get-url origin >/dev/null 2>&1; then
    git remote set-url origin "https://github.com/$USER_NAME/$REPO_NAME.git"
else
    git remote add origin "https://github.com/$USER_NAME/$REPO_NAME.git"
fi

# pakai token hanya untuk push ini, tidak disimpan di config
git -c credential.helper= \
    push "https://$TOKEN@github.com/$USER_NAME/$REPO_NAME.git" "$BRANCH:$BRANCH" \
  || die "Push gagal. Cek: git log --oneline  (harus ada commit)"

# setelah berhasil, set upstream normal (tanpa token)
git config "branch.$BRANCH.remote" origin
git config "branch.$BRANCH.merge" "refs/heads/$BRANCH"

say "Selesai"
printf '    Repo    : https://github.com/%s/%s\n' "$USER_NAME" "$REPO_NAME"
printf '    Actions : https://github.com/%s/%s/actions\n' "$USER_NAME" "$REPO_NAME"
printf '\n    Langkah berikutnya (opsional):\n'
printf '      - push berikutnya cukup: git push\n'
printf '      - buat Release v1.5.0 lalu unggah kabatask_1.5.0_amd64.deb\n'
