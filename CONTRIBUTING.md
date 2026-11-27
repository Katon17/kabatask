# Berkontribusi / Contributing

# 🇮🇩 Bahasa Indonesia

Terima kasih sudah tertarik! Proyek ini kecil dan sederhana, jadi aturannya juga sedikit.

## Aturan utama

1. **Tanpa dependensi eksternal.** Hanya Python standard library. Kalau PR-mu
   menambahkan `import requests` atau sejenisnya, PR itu akan ditolak — bukan
   karena tidak bagus, tapi karena seluruh alasan proyek ini ada adalah nol dependensi.
2. **Dua bahasa wajib.** Setiap string baru harus punya entri `id` **dan** `en`
   di `STRINGS`. `guitest.py` akan gagal kalau ada yang kurang.
3. **Jalankan tes sebelum kirim PR.** Wajib hijau.

## Alur kerja

```bash
git clone https://github.com/Katon17/kabatask.git
cd kabatask
python3 guitest.py            # harus "Semua tes GUI lolos"
python3 selftest.py --ticks 3 # harus "SELFTEST SELESAI"
```

## Menambah string yang bisa diterjemahkan

Tambahkan ke `STRINGS` di `src/kabatask.py`:

```python
"nama_kunci": {"id": "Teks Indonesia", "en": "English text"},
```

Lalu pakai di kode:

```python
label = tk.Label(parent, text=t("nama_kunci"), ...)
```

Jangan pernah menulis teks yang tampil ke pengguna secara langsung (hardcode).
Termasuk nama tombol, judul kolom, dan pesan status.

## Menambah bahasa baru

1. Tambahkan kode bahasa ke `LANGS`, misalnya `LANGS = ("id", "en", "jv")`.
2. Tambahkan `LANG_FLAG` dan `LANG_NAMES`.
3. Lengkapi semua entri `STRINGS[...]["jv"]`.
4. `guitest.py` akan menolak kalau ada kunci yang belum diterjemahkan.

## Istilah teknis yang tidak diterjemahkan

`CPU`, `PID`, `Status`, `Swap`, `Driver`, `Cache`, `Total`, `Wi-Fi`, `GPU`, `Disk`,
`I/O`, `SIGKILL`, `SIGTERM` — ini istilah baku dan tetap sama di kedua bahasa.

## Gaya kode

- Baris maksimal 96 karakter.
- `snake_case` untuk fungsi dan variabel, `PascalCase` untuk kelas.
- Type hint dipakai bila membantu (`def f(x: int) -> str:`), tidak wajib di mana-mana.
- Komentar singkat, bahasa Indonesia atau Inggris sama-sama boleh.

## Melaporkan bug

Sertakan:

```
kabatask --about                        # versi
uname -r                                # kernel
echo $XDG_CURRENT_DESKTOP               # desktop
cat /proc/$(pgrep -f kabatask)/status | grep VmRSS
```

Plus screenshot bila menyangkut tampilan.

---

## Merilis versi baru

Catatan rilis **tidak ditulis manual** — dibuat dari sumber:

```bash
# 1. naikkan versi di src/kabatask.py
VERSION = "1.5.2"

# 2. tambahkan bagian baru di CHANGELOG.md (wajib ada heading 🇮🇩 dan 🇬🇧)
## [1.5.2] — 2026-12-01
### 🇮🇩 Diperbaiki
...
### 🇬🇧 Fixed
...

# 3. cek
python3 tools/release_notes.py --check

# 4. lihat hasilnya
python3 tools/release_notes.py

# 5. commit + push -> CI membangun .deb dan membuat Release otomatis
git add -A && git commit -m "feat: ... (v1.5.2)" && git push
```

Generator akan **gagal dengan pesan jelas** kalau changelog belum punya bagian
untuk versi itu, atau kalau heading bahasanya tidak lengkap. Jadi tidak mungkin
lagi rilis dengan catatan versi yang salah.

---

# 🇬🇧 English

Thanks for caring! This project is small and simple, so the rules are few.

## Ground rules

1. **No external dependencies.** Standard library only. If your PR adds
   `import requests` or similar it will be declined — not because it is bad, but
   because zero dependencies is the entire reason this project exists.
2. **Two languages required.** Every new string must have both an `id` **and** an
   `en` entry in `STRINGS`. `guitest.py` fails if one is missing.
3. **Run the tests before sending a PR.** They must pass.

## Workflow

```bash
git clone https://github.com/Katon17/kabatask.git
cd kabatask
python3 guitest.py            # expect "Semua tes GUI lolos"
python3 selftest.py --ticks 3 # expect "SELFTEST SELESAI"
```

## Releasing a new version

Release notes are **not written by hand** — they are generated:

```bash
# 1. bump the version in src/kabatask.py
VERSION = "1.5.2"

# 2. add a new section to CHANGELOG.md (both 🇮🇩 and 🇬🇧 headings required)
## [1.5.2] — 2026-12-01
### 🇮🇩 Diperbaiki
...
### 🇬🇧 Fixed
...

# 3. validate
python3 tools/release_notes.py --check

# 4. preview
python3 tools/release_notes.py

# 5. commit + push -> CI builds the .deb and creates the Release automatically
git add -A && git commit -m "feat: ... (v1.5.2)" && git push
```

The generator **fails with a clear message** if the changelog has no section for
that version, or if either language heading is missing. It is no longer possible
to ship a release with notes for the wrong version.

## Adding a translatable string

Add it to `STRINGS` in `src/kabatask.py`:

```python
"my_key": {"id": "Teks Indonesia", "en": "English text"},
```

Then use it in code:

```python
label = tk.Label(parent, text=t("my_key"), ...)
```

Never hardcode user-facing text — including button labels, column headers, and
status messages.

## Adding a new language

1. Add the language code to `LANGS`, e.g. `LANGS = ("id", "en", "jv")`.
2. Add entries to `LANG_FLAG` and `LANG_NAMES`.
3. Fill in every `STRINGS[...]["jv"]` entry.
4. `guitest.py` will reject the change if any key is untranslated.

## Technical terms left untranslated

`CPU`, `PID`, `Status`, `Swap`, `Driver`, `Cache`, `Total`, `Wi-Fi`, `GPU`, `Disk`,
`I/O`, `SIGKILL`, `SIGTERM` — these are standard terms and stay identical in both
languages.

## Code style

- Maximum line length 96 characters.
- `snake_case` for functions and variables, `PascalCase` for classes.
- Type hints where they help (`def f(x: int) -> str:`), not everywhere.
- Short comments; Indonesian or English are both fine.

## Reporting a bug

Include:

```
kabatask --about                        # version
uname -r                                # kernel
echo $XDG_CURRENT_DESKTOP               # desktop
cat /proc/$(pgrep -f kabatask)/status | grep VmRSS
```

Plus a screenshot if it concerns the interface.
