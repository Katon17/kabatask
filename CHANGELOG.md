# Changelog / Riwayat Versi

Semua perubahan penting pada KabaTask.
All notable changes to KabaTask.

Format mengikuti [Keep a Changelog](https://keepachangelog.com/) ·
Versi mengikuti [Semantic Versioning](https://semver.org/).

---

## [1.5.3] — 2026-11-28

### 🇮🇩 Diperbaiki
- **Total memori grup terlalu besar karena menjumlahkan RSS.** RSS menghitung
  halaman memori bersama (library, binary) secara penuh di setiap proses,
  sehingga grup dengan banyak proses tampak jauh lebih besar daripada
  kenyataan.
  - Baris **per proses tetap memakai RSS** (cepat, dari `/proc/<pid>/statm`).
  - **Total grup dan total bagian kini memakai PSS** dari
    `/proc/<pid>/smaps_rollup`, yang membagi halaman bersama secara
    proporsional. Hasil ukur: PSS 1,2 GB berbanding RSS 1,7 GB.
  - PSS dibaca bergiliran dengan anggaran **8 ms per tick** dan nilai sah
    3 detik, jadi biaya tetap di bawah 1 % CPU walau ada 200 proses.
  - Bila PSS suatu proses belum terbaca, total memakai RSS-nya sebagai
    gantian — angka tidak pernah kosong.
- **`.gitignore`: komentar di baris yang sama dengan pola tidak berlaku.**
  Baris `*.save  # cadangan editor` membuat git membaca seluruh baris sebagai
  pola, sehingga cadangan editor ikut ter-commit. Komentar kini di baris
  sendiri.
- **Tes rotasi PSS tidak lagi bergantung pada izin baca.** Tes lama memaksa
  semua nilai kedaluwarsa lalu menuntut setiap PID dibaca ulang; pada mesin
  yang punya proses tak terbaca (milik user lain) tes itu gagal palsu. Tes
  sekarang memakai PID palsu dan menguji penunjuk rotasi.

### 🇬🇧 Fixed
- **Group memory totals were inflated because RSS values were summed.** RSS
  counts shared pages (libraries, binaries) in full in every process, so a group
  with many processes looked much larger than reality.
  - **Per-process rows still use RSS** (cheap, from `/proc/<pid>/statm`).
  - **Group totals and section totals now use PSS** from
    `/proc/<pid>/smaps_rollup`, which shares out common pages proportionally.
    Measured: PSS 1.2 GB versus RSS 1.7 GB.
  - PSS is read in rotation with an **8 ms per-tick budget** and values stay
    valid for 3 seconds, keeping cost below 1 % CPU even with 200 processes.
  - If a process has no PSS yet, its RSS is used as a fallback — numbers are
    never blank.
- **`.gitignore`: a comment on the same line as a pattern is ignored by git.**
  The line `*.save  # editor backup` made git read the whole line as the
  pattern, so editor backups were committed. Comments now live on their own
  line.
- **The PSS rotation test no longer depends on read permissions.** The old test
  expired every value then demanded each PID be re-read; on machines with
  unreadable processes (owned by other users) it failed falsely. It now uses
  fake PIDs and tests the rotation pointer instead.

---

## [1.5.2] — 2026-11-27

### 🇮🇩 Ditambahkan & diperbaiki
**Ditambahkan**
- **`tools/rilis-baru.sh`** — menyiapkan rilis baru dalam satu perintah:
  menaikkan `VERSION`, menyisipkan kerangka bagian CHANGELOG (heading 🇮🇩 dan 🇬🇧),
  membuka editor, memvalidasi, lalu commit `release: vX.Y.Z` dan push.
  Menerima `patch` / `minor` / `major` atau versi eksplisit.
- **`tools/perbarui-rilis.sh`** — membangun `.deb`, membuat `SHA256SUMS` hanya
  untuk versi itu, lalu memperbarui Release dengan `gh release edit` dan
  `upload --clobber`. Ada mode `--uji` yang tidak menyentuh GitHub.
- **Topik repositori** untuk memudahkan penemuan di GitHub.

**Diperbaiki**
- **Nomor versi `.deb` bisa tertinggal dari `VERSION`.**
  `build-kabatask-deb.sh` menyimpan `VER="1.5.1"` secara hardcode, jadi setelah
  `VERSION` dinaikkan, paket yang dibangun tetap bernomor lama sementara Release
  memakai versi baru. Sekarang skrip membaca `VERSION` dari `src/kabatask.py`
  (satu sumber kebenaran), dan CI punya langkah penjaga yang **gagal** kalau
  nama berkas `.deb` tidak memuat versi yang benar.

### 🇬🇧 Added & fixed
**Added**
- **`tools/rilis-baru.sh`** — prepares a new release in one command: bumps
  `VERSION`, inserts a CHANGELOG section skeleton (both 🇮🇩 and 🇬🇧 headings),
  opens your editor, validates, then commits `release: vX.Y.Z` and pushes.
  Accepts `patch` / `minor` / `major` or an explicit version.
- **`tools/perbarui-rilis.sh`** — builds the `.deb`, writes a `SHA256SUMS` for
  that version only, then refreshes the Release with `gh release edit` and
  `upload --clobber`. Ships a `--uji` dry-run mode that never touches GitHub.
- **Repository topics** to make the project easier to find on GitHub.

**Fixed**
- **The `.deb` version number could lag behind `VERSION`.**
  `build-kabatask-deb.sh` hardcoded `VER="1.5.1"`, so after bumping `VERSION`
  the built package kept the old number while the Release used the new one. The
  script now reads `VERSION` from `src/kabatask.py` (single source of truth), and
  CI has a guard step that **fails** if the `.deb` filename does not carry the
  correct version.

---

## [1.5.1] — 2026-11-27

### 🇮🇩 Diperbaiki
- **CPU per proses terlalu besar sebesar jumlah core.** Rumus CPU proses tidak
  dibagi `ncpu`, sehingga skalanya "100 % = satu core" sementara CPU sistem
  memakai "100 % = seluruh mesin". Di laptop 4 thread, QEMU yang aslinya 8 %
  tampil ~20 %.
  - Sekarang semua nilai CPU konsisten: **100 % = seluruh mesin** (sama dengan
    `top` dan Manager Tugas XFCE).
  - Rumus dipindah ke fungsi murni `cpu_pct()` supaya bisa diuji deterministik.
  - Tes baru memverifikasi ncpu 1/2/4/8 dan **terbukti gagal** dengan rumus lama.

### 🇬🇧 Fixed
- **Per-process CPU was inflated by the number of cores.** The per-process CPU
  formula was not divided by `ncpu`, so its scale was "100 % = one core" while
  system CPU used "100 % = the whole machine". On a 4-thread laptop, QEMU using
  8 % showed up as ~20 %.
  - All CPU values are now consistent: **100 % = the whole machine**.
  - The formula moved into a pure `cpu_pct()` function, testable deterministically.
  - The new test verifies ncpu 1/2/4/8 and **provably fails** with the old formula.

---

## [1.5.0] — 2026-11-27

### 🇮🇩 Ditambahkan
- **Terjemahan Indonesia lengkap.** Sebelumnya mode Indonesia masih menyisakan
  istilah Inggris (`Processes`, `Running`, `Cores`, `Cached`, `Enabled`, `Live`).
  Sekarang seluruh 104 kunci bersih di kedua bahasa.
- Kunci terjemahan baru: `self_label`, `license`.
- Tes otomatis yang **memindai semua kunci dan menolak bahasa campur**.

### Diubah
- Sidebar: `Processes` → `Proses`, `Performance` → `Performa`, `About` → `Tentang`.
- Kolom tabel: `User` → `Pengguna`, `Memory` → `Memori`, `Name` → `Nama`.
- Grup: `Apps` → `Aplikasi`, `Background` → `Latar belakang`, `System` → `Sistem`.
- Status proses: `Running` → `Berjalan`, `Sleeping` → `Tidur`, `Idle` → `Menganggur`,
  `Suspended` → `Ditangguhkan`, `Zombie` → `Zombi`, `Dead` → `Mati`.
- Halaman Performa: `Utilization` → `Penggunaan`, `In use` → `Terpakai`,
  `Cores` → `Inti`, `Read` → `Baca`, `Receive` → `Terima`, `Up time` → `Waktu nyala`.
- Status bar: `Live` → `Langsung`, `Paused` → `Dijeda`, `up` → `nyala`.
- `print_about()` memakai kunci terjemahan, bukan literal `if` `License`/`Lisensi`.

### 🇬🇧 Added
- **Complete Indonesian translation.** The Indonesian mode previously still leaked
  English terms (`Processes`, `Running`, `Cores`, `Cached`, `Enabled`, `Live`).
  All 104 keys are now clean in both languages.
- New translation keys: `self_label`, `license`.
- An automated test that **scans every key and rejects mixed-language strings**.

### Changed
- Sidebar: `Processes` → `Proses`, `Performance` → `Performa`, `About` → `Tentang`.
- Table columns: `User` → `Pengguna`, `Memory` → `Memori`, `Name` → `Nama`.
- Groups: `Apps` → `Aplikasi`, `Background` → `Latar belakang`, `System` → `Sistem`.
- Process states: `Running` → `Berjalan`, `Sleeping` → `Tidur`, `Zombie` → `Zombi`.
- Performance page: `Utilization` → `Penggunaan`, `Cores` → `Inti`, `Read` → `Baca`.
- Status bar: `Live` → `Langsung`, `Paused` → `Dijeda`, `up` → `nyala`.
- `print_about()` now uses translation keys instead of a literal `if` branch.

---

## [1.4.4] — 2026-11-27

### 🇮🇩 Diperbaiki
- Proses KabaTask sendiri tampil sebagai `python3.12` di tabel, membuat bingung
  seolah ada proses Python berat yang tidak dikenal. Sekarang ditandai
  **"KabaTask (aplikasi ini)"**, warna aksen biru, dan diletakkan paling atas
  sebagai grup terpisah.

### 🇬🇧 Fixed
- KabaTask's own process showed up as `python3.12` in the table, making it look
  like a heavy unknown Python process. It is now labelled
  **"KabaTask (this app)"**, tinted with the accent colour, and pinned to the top
  as its own group.

---

## [1.4.3] — 2026-11-27

### 🇮🇩 Diubah
- **Optimasi render**: baris tabel yang nilainya tidak berubah tidak lagi ditulis
  ulang. CPU turun dari **5.7 % → 1 %**.
  Hasil ukur pada 240 baris: render identik = **0 operasi tulis** (sebelumnya 241).

### 🇬🇧 Changed
- **Render optimisation**: table rows whose values did not change are no longer
  rewritten. CPU dropped from **5.7 % → 1 %**.
  Measured on 240 rows: an identical render now costs **0 write operations**
  (previously 241).

---

## [1.4.2] — 2026-11-27

### 🇮🇩 Ditambahkan
- Status bar menampilkan **CPU KabaTask sendiri** (`RSS · CPU · interval`),
  supaya bisa dibandingkan adil dengan task manager lain.

### 🇬🇧 Added
- Status bar now shows **KabaTask's own CPU** (`RSS · CPU · interval`), so it can
  be compared fairly against other task managers.

---

## [1.4.1] — 2026-11-27

### 🇮🇩 Ditambahkan
- **Ikon baru**: kartu biru bergradien + grafik dua lapis + Tux.
- 9 ukuran PNG (16–512) + SVG, semuanya dipasang ke `hicolor`.
- **Ikon jendela** lewat `root.iconphoto()` — sebelumnya tampil kotak putih.
- Ikon cadangan yang digambar murni dengan Tk bila tidak ada file ikon.

### Diperbaiki
- `Image.paste()` dengan mask menimpa isi kartu jadi transparan; diganti
  `alpha_composite` + `ImageChops.multiply`.

### 🇬🇧 Added
- **New icon**: gradient blue card + two-layer graph + Tux.
- 9 PNG sizes (16–512) plus SVG, all installed into `hicolor`.
- **Window icon** via `root.iconphoto()` — previously a blank white square.
- A pure-Tk fallback icon for when no icon file is found.

### Fixed
- `Image.paste()` with a mask wiped the card contents to transparent; replaced
  with `alpha_composite` + `ImageChops.multiply`.

---

## [1.4.0] — 2026-11-27

### 🇮🇩 Ditambahkan
- **Internasionalisasi: Indonesia + Inggris**, 100+ kunci terjemahan.
- Pemilih bahasa `ID` / `EN` di sidebar — berganti langsung tanpa restart.
- Preferensi disimpan di `~/.config/kabatask/prefs.json` (penulisan atomik).
- Flag `--lang id|en` dan variabel lingkungan `PH_LANG`.

### 🇬🇧 Added
- **Internationalisation: Indonesian + English**, 100+ translation keys.
- `ID` / `EN` language picker in the sidebar — switches live without restart.
- Preferences stored in `~/.config/kabatask/prefs.json` (atomic write).
- `--lang id|en` flag and `PH_LANG` environment variable.

---

## [1.3.0] — 2026-11-27

### 🇮🇩 Diubah
- Rebranding total: **ProcHarbor → KabaTask**. Nama lama tidak dipakai lagi.
- Paket `.deb` berganti nama; `Conflicts/Replaces/Provides: procharbor-nano`
  agar upgrade dari versi lama berjalan mulus.
- `.desktop` baru `io.github.kabako.kabatask.desktop`, launcher, ikon baru.

### Ditambahkan
- Dialog **Tentang** dengan kredit pembuat, 19 model AI, dan tautan donasi.
- Mode terminal `kabatask --about`.

### 🇬🇧 Changed
- Full rebrand: **ProcHarbor → KabaTask**. The old name is no longer used.
- Renamed `.deb`; `Conflicts/Replaces/Provides: procharbor-nano` so upgrades from
  the old version work cleanly.
- New `io.github.kabako.kabatask.desktop`, launcher, and icon.

### Added
- **About** dialog with author credit, 19 AI models, and donation links.
- Terminal mode `kabatask --about`.

---

## [1.2.0] — 2026-11-26

### 🇮🇩 Ditambahkan
- Indikator **GPU**: penggunaan, frekuensi, mesin, memori, ID PCI, driver.
- Rantai sumber GPU: `engine/*` (i915) → `rc6_residency_ms` → `gpu_busy_percent`
  (amdgpu) → `fdinfo`.

### Diperbaiki
- Kartu kecil di kolom kiri tampil tanpa angka, sesuai permintaan.
- `ProcessTable` diubah dari `ttk.Frame` ke `tk.Frame` (opsi warna klasik ditolak).

### 🇬🇧 Added
- **GPU** indicator: utilization, frequency, engine, memory, PCI ID, driver.
- GPU source chain: `engine/*` (i915) → `rc6_residency_ms` → `gpu_busy_percent`
  (amdgpu) → `fdinfo`.

### Fixed
- Small cards in the left column show no numbers, as requested.
- `ProcessTable` switched from `ttk.Frame` to `tk.Frame` (classic colour options rejected).

---

## [1.1.2] — 2026-11-26

### 🇮🇩 Diperbaiki
- Layout halaman Performa disusun ulang mengikuti Windows Task Manager.
- `page_title` mengikuti halaman yang aktif.

### 🇬🇧 Fixed
- Performance page layout reworked to follow Windows Task Manager.
- `page_title` now follows the active page.

---

## [1.0.0] — 2026-11-26

### 🇮🇩 Rilis pertama
- Task manager ditulis ulang dari nol dengan Python stdlib saja.
- Teknologi GTK4 + PyGObject ditinggalkan karena tidak bisa mencapai 44 MB.
- Tabel proses: kelompok per aplikasi, cari, filter proses sistem.
- Halaman Performa: CPU, memori, disk, jaringan.

### 🇬🇧 First release
- Task manager rewritten from scratch using only the Python standard library.
- GTK4 + PyGObject abandoned because it could not reach 44 MB.
- Process table: grouping per application, search, system-process filter.
- Performance page: CPU, memory, disk, network.
