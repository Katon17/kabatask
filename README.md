<div align="center">

<img src="docs/screenshots/ikon-512.png" width="120" alt="KabaTask">

# KabaTask

**Task manager super ringan untuk laptop tua.**
*A lightweight task manager for older laptops.*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Tests](https://github.com/Katon17/kabatask/actions/workflows/test.yml/badge.svg)](https://github.com/Katon17/kabatask/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/python-3.8%2B-yellow.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](#-instalasi--installation)
[![VSZ](https://img.shields.io/badge/VSZ-74.6%20MiB-success.svg)](#-performa--performance)
[![RSS](https://img.shields.io/badge/RSS-36.4%20MiB-success.svg)](#-performa--performance)
[![CPU](https://img.shields.io/badge/CPU-1%25-success.svg)](#-performa--performance)

[[Bahasa Indonesia]](#-bahasa-indonesia) · [[English]](#-english) · [[Screenshots]](#-tangkapan-layar--screenshots) · [[Credits]](#-kredit)

</div>

---

## 🇮🇩 Bahasa Indonesia

Task manager yang ditulis **hanya dengan Python standard library**: `tkinter` untuk
antarmuka, `/proc` dan `/sys` untuk data. **Tanpa** PyGObject, GTK, cairo, glib,
atau subprocess.

- **Dibuat oleh:** Katon Bagaskoro
- **Lisensi:** MIT
- **Dua bahasa:** Indonesia & Inggris, bisa diganti langsung tanpa restart

### ✨ Fitur

| Fitur | Keterangan |
|---|---|
| **Proses** | Dikelompokkan per aplikasi, bisa dibuka/tutup, cari, filter proses sistem |
| **Performa** | Grafik CPU 60 detik, memori, disk I/O, jaringan, dan **GPU** |
| **Detail CPU** | 12 field: kecepatan, inti, prosesor logis, virtualisasi, cache L1/L2/L3 |
| **Detail GPU** | Penggunaan, frekuensi, mesin, memori, ID PCI, driver |
| **Hentikan task** | SIGTERM atau paksa SIGKILL dari menu klik kanan |
| **Dua bahasa** | Tombol `ID` / `EN` di sidebar, langsung berganti, pilihan tersimpan |
| **Mode jendela tersembunyi** | Saat minimize, sampling turun ke 5 detik — hemat baterai |
| **Ikon jendela & tema gelap** | Tampilan mirip Windows Task Manager, ikon 9 ukuran + SVG |

### 📸 Tangkapan layar / Screenshots

<div align="center">

<table>
<tr>
<td width="50%"><a href="docs/screenshots/processes.png"><img src="docs/screenshots/processes.png" alt="Halaman Proses"></a><br>
<sub><b>Proses</b> — dikelompokkan per aplikasi; KabaTask sendiri ditandai di paling atas<br>
<i>Processes — grouped per application; KabaTask itself pinned at the top</i></sub></td>
<td width="50%"><a href="docs/screenshots/performance-cpu.png"><img src="docs/screenshots/performance-cpu.png" alt="Performa: CPU"></a><br>
<sub><b>Performa — CPU</b> — grafik 60 detik + 12 field detail<br>
<i>Performance — CPU: 60-second graph + 12 detail fields</i></sub></td>
</tr>
<tr>
<td width="50%"><a href="docs/screenshots/performance-memory.png"><img src="docs/screenshots/performance-memory.png" alt="Performa: Memori"></a><br>
<sub><b>Performa — Memori</b> — terpakai, tersedia, cache, swap<br>
<i>Performance — Memory: used, available, cached, swap</i></sub></td>
<td width="50%"><a href="docs/screenshots/performance-wifi.png"><img src="docs/screenshots/performance-wifi.png" alt="Performa: Wi-Fi"></a><br>
<sub><b>Performa — Wi-Fi</b> — kecepatan kirim/terima + beban<br>
<i>Performance — Wi-Fi: send/receive speed + load</i></sub></td>
</tr>
</table>

</div>

<div align="center">
<sub>Klik gambar untuk ukuran penuh · <i>Click any image for full size</i></sub>
</div>

### 📦 Instalasi

**Cara 1 — paket .deb (disarankan, Linux Mint / Ubuntu / Debian):**

```bash
# unduh dari halaman Releases, lalu:
sudo apt install ./kabatask_1.5.2_amd64.deb
kabatask
```

**Cara 2 — langsung dari source (tanpa install):**

```bash
git clone https://github.com/Katon17/kabatask.git
cd kabatask
python3 src/kabatask.py
```

**Dependensi:** `python3` (≥ 3.8) dan `python3-tk`. Tidak ada yang lain.
Diuji otomatis di Python 3.9, 3.10, 3.12, dan 3.13 lewat GitHub Actions.

```bash
sudo apt install python3-tk      # kalau belum ada
```

### ⌨️ Pemakaian

```bash
kabatask                    # buka GUI
kabatask --lang en          # sekali jalan dalam bahasa Inggris
kabatask --about            # teks About di terminal
kabatask --about --lang en  # About versi Inggris
PH_LANG=en kabatask         # bahasa lewat environment
```

**Variabel lingkungan:**

| Variabel | Default | Fungsi |
|---|---|---|
| `PH_LANG` | `id` | Bahasa awal: `id` atau `en` |
| `PH_TICK_MS` | `1000` | Interval sampling saat jendela terlihat (ms) |
| `PH_TICK_HIDDEN_MS` | `5000` | Interval sampling saat minimize (ms) |
| `PH_HIDE_SYSTEM` | `0` | `1` = sembunyikan proses sistem saat mulai |
| `PH_GPU_EVERY_S` | `5` | Interval pembacaan GPU (detik) |

**Prioritas bahasa:** `--lang` → `PH_LANG` → `~/.config/kabatask/prefs.json` → `id`

### 🚀 Performa

Diukur di ThinkPad X270 (i7-7600U, 2C/4T, 7.5 GB RAM), Linux Mint 22.3 XFCE,
kedua aplikasi berjalan bersamaan, angka dibaca oleh Manager Tugas XFCE sendiri:

| Metrik | Manager Tugas XFCE | **KabaTask** | Selisih |
|---|---|---|---|
| **RSS** (memori fisik) | 44.2 MiB | **36.4 MiB** | **18 % lebih hemat** |
| **CPU** | 3 % | **1 %** | **3× lebih ringan** |
| **VSZ** (alamat virtual) | 460.9 MiB | **74.6 MiB** | **6.2× lebih kecil** |
| Proses terpantau | 239 | 240 | seri |

**Kenapa bisa lebih ringan dari aplikasi C + GTK3?** Tk 8.6 hanya memetakan
sedikit library, sementara GTK3 memetakan ratusan. Sampling `/proc` 240 proses
hanya butuh ~1.7 ms/detik, dan sejak v1.4.3 baris tabel yang nilainya tidak
berubah tidak ditulis ulang — jadi nol biaya render saat data diam.

<details>
<summary><b>Rincian RSS 36.4 MiB</b></summary>

```
1. python3 kosong            :  8 MB
2. + impor kabatask.py       : 14 MB
3. + sampel 240 proses       : 15 MB
4. Tk + jendela + 240 baris  : +18-21 MB  -> total ~36 MB
```

**Tk menyumbang lebih dari separuh.** Kode sampling-nya sendiri hanya ~1 MB.
Untuk perbandingan yang lebih adil pakai PSS (membagi halaman library bersama):

```bash
grep -E '^(Rss|Pss):' /proc/$(pgrep -f kabatask | head -1)/smaps_rollup
```

</details>

### 🖼️ Ikon

Dibuat oleh `make-icon.py` (butuh Pillow): kartu biru bergradien, grafik dua lapis
ala Windows Task Manager, plus **Tux** di pojok kanan bawah.

```bash
python3 make-icon.py    # hasil: pkg/icon{16..512}.png + pkg/kabatask.svg
```

### 🧪 Tes

```bash
python3 guitest.py                # 52 asersi GUI (pakai Tk tiruan, tanpa X)
python3 selftest.py --ticks 3     # benchmark sampler headless
```

`guitest.py` menolak antara lain: string yang bahasa Indonesianya masih tercampur
Inggris, ikon jendela yang tidak terpasang, dan baris tabel yang ditulis ulang
padahal datanya sama.

### 🗑️ Menggantikan Manager Tugas XFCE

KabaTask **tidak** bergantung pada `xfce4-taskmanager`, jadi paket itu boleh dihapus.
**Tapi jangan langsung `apt autoremove`** — baca dulu
[PANDUAN-UNINSTALL.md](docs/PANDUAN-UNINSTALL.md).

Pintasan keyboard `Ctrl+Shift+Esc`:

```bash
xfconf-query -c xfce4-keyboard-shortcuts \
  -p "/commands/custom/<Primary><Shift>Escape" -n -t string -s "kabatask"
```

### 🔧 Build paket .deb sendiri

```bash
./build-kabatask-deb.sh      # hasil: kabatask_1.5.2_amd64.deb
```

### 👤 Kredit

<table>
<tr>
<td width="32%"><b>Pembuat &amp; pengelola</b><br><i>Author &amp; maintainer</i></td>
<td><b>Katon Bagaskoro</b> (<a href="https://github.com/Katon17">@Katon17</a>)<br>
Konsep, desain antarmuka, pengujian di perangkat nyata, dan seluruh keputusan produk.</td>
</tr>
<tr>
<td><b>Dibantu oleh 19 model AI</b><br><i>Assisted by 19 AI models</i></td>
<td><code>Claude</code> <code>Gemini</code> <code>GPT</code> <code>Muse</code> <code>Qwen</code>
<code>Hy</code> <code>Kimi</code> <code>Inkling</code> <code>Grok</code> <code>MiMo</code>
<code>DeepSeek</code> <code>GLM</code> <code>MiniMax</code> <code>Step</code>
<code>Mistral</code> <code>Beam</code> <code>Spark</code> <code>Nemotron</code>
<code>Solar</code><br>
Berperan dalam penulisan kode, penelusuran bug, dan penyusunan dokumentasi.</td>
</tr>
<tr>
<td><b>Perangkat uji</b><br><i>Test hardware</i></td>
<td>ThinkPad X270 — Intel Core i7-7600U, Intel HD Graphics 620, 7.5 GB RAM,
Linux Mint 22.3 XFCE</td>
</tr>
<tr>
<td><b>Lisensi</b><br><i>License</i></td>
<td>MIT — lihat <a href="LICENSE">LICENSE</a></td>
</tr>
</table>

<div align="center">
<sub>Tanpa dukungan model-model di atas, proyek ini tidak akan sampai ke versi ini.<br>
<i>Without the support of the models above, this project would not have reached this version.</i></sub>
</div>

### 📄 Lisensi

MIT — lihat [LICENSE](LICENSE).

Dukung pengembangan: [Saweria](https://saweria.co/kabako) · [Ko-fi](https://ko-fi.com/katonbagaskoro)

---

## 🇬🇧 English

A task manager written using **only the Python standard library**: `tkinter` for
the interface, `/proc` and `/sys` for the data. **No** PyGObject, GTK, cairo,
glib, or subprocess.

- **Created by:** Katon Bagaskoro
- **License:** MIT
- **Two languages:** Indonesian & English, switchable instantly without restart

### ✨ Features

| Feature | Description |
|---|---|
| **Processes** | Grouped per application, expandable, searchable, system-process filter |
| **Performance** | 60-second CPU graph, memory, disk I/O, network, and **GPU** |
| **CPU details** | 12 fields: speed, cores, logical processors, virtualization, L1/L2/L3 cache |
| **GPU details** | Utilization, frequency, engine, memory, PCI ID, driver |
| **End task** | SIGTERM or force SIGKILL from the right-click menu |
| **Two languages** | `ID` / `EN` buttons in the sidebar, instant switch, choice remembered |
| **Hidden-window mode** | While minimized, sampling drops to 5 seconds — saves battery |
| **Window icon & dark theme** | Windows Task Manager-like look, 9 icon sizes + SVG |

### 📦 Installation

**Option 1 — .deb package (recommended, Linux Mint / Ubuntu / Debian):**

```bash
# download from the Releases page, then:
sudo apt install ./kabatask_1.5.2_amd64.deb
kabatask
```

**Option 2 — straight from source (no install):**

```bash
git clone https://github.com/Katon17/kabatask.git
cd kabatask
python3 src/kabatask.py
```

**Dependencies:** `python3` (≥ 3.8) and `python3-tk`. Nothing else.
Automatically tested on Python 3.9, 3.10, 3.12, and 3.13 via GitHub Actions.

```bash
sudo apt install python3-tk      # if missing
```

### ⌨️ Usage

```bash
kabatask                    # open the GUI
kabatask --lang en          # run in English for this session
kabatask --about            # print About in the terminal
kabatask --about --lang en  # English About text
PH_LANG=en kabatask         # language via environment
```

**Environment variables:**

| Variable | Default | Purpose |
|---|---|---|
| `PH_LANG` | `id` | Initial language: `id` or `en` |
| `PH_TICK_MS` | `1000` | Sampling interval while visible (ms) |
| `PH_TICK_HIDDEN_MS` | `5000` | Sampling interval while minimized (ms) |
| `PH_HIDE_SYSTEM` | `0` | `1` = hide system processes on start |
| `PH_GPU_EVERY_S` | `5` | GPU polling interval (seconds) |

**Language priority:** `--lang` → `PH_LANG` → `~/.config/kabatask/prefs.json` → `id`

### 🚀 Performance

Measured on a ThinkPad X270 (i7-7600U, 2C/4T, 7.5 GB RAM), Linux Mint 22.3 XFCE,
with both applications running side by side, numbers read by XFCE Task Manager itself:

| Metric | XFCE Task Manager | **KabaTask** | Difference |
|---|---|---|---|
| **RSS** (physical memory) | 44.2 MiB | **36.4 MiB** | **18 % less** |
| **CPU** | 3 % | **1 %** | **3× lighter** |
| **VSZ** (virtual address space) | 460.9 MiB | **74.6 MiB** | **6.2× smaller** |
| Processes tracked | 239 | 240 | tie |

**Why is it lighter than a C + GTK3 application?** Tk 8.6 maps far fewer libraries,
while GTK3 maps hundreds. Sampling 240 processes from `/proc` costs only ~1.7 ms
per second, and since v1.4.3 unchanged table rows are not rewritten — so rendering
cost is zero while the data sits still.

### 🖼️ Icon

Generated by `make-icon.py` (requires Pillow): a gradient blue card, a two-layer
graph in Windows Task Manager style, plus **Tux** in the bottom-right corner.

```bash
python3 make-icon.py    # output: pkg/icon{16..512}.png + pkg/kabatask.svg
```

### 🧪 Tests

```bash
python3 guitest.py                # 52 GUI assertions (fake Tk, no X needed)
python3 selftest.py --ticks 3     # headless sampler benchmark
```

`guitest.py` rejects, among other things: Indonesian strings contaminated with
English, a missing window icon, and table rows rewritten when the data is identical.

### 🗑️ Replacing XFCE Task Manager

KabaTask does **not** depend on `xfce4-taskmanager`, so that package can be removed.
**But do not run `apt autoremove` right away** — read
[UNINSTALL-GUIDE.md](docs/UNINSTALL-GUIDE.md) first.

`Ctrl+Shift+Esc` keyboard shortcut:

```bash
xfconf-query -c xfce4-keyboard-shortcuts \
  -p "/commands/custom/<Primary><Shift>Escape" -n -t string -s "kabatask"
```

### 🔧 Building the .deb yourself

```bash
./build-kabatask-deb.sh      # output: kabatask_1.5.2_amd64.deb
```

### 👤 Credits

<table>
<tr>
<td width="32%"><b>Author &amp; maintainer</b></td>
<td><b>Katon Bagaskoro</b> (<a href="https://github.com/Katon17">@Katon17</a>)<br>
Concept, interface design, testing on real hardware, and every product decision.</td>
</tr>
<tr>
<td><b>Assisted by 19 AI models</b></td>
<td><code>Claude</code> <code>Gemini</code> <code>GPT</code> <code>Muse</code> <code>Qwen</code>
<code>Hy</code> <code>Kimi</code> <code>Inkling</code> <code>Grok</code> <code>MiMo</code>
<code>DeepSeek</code> <code>GLM</code> <code>MiniMax</code> <code>Step</code>
<code>Mistral</code> <code>Beam</code> <code>Spark</code> <code>Nemotron</code>
<code>Solar</code><br>
Contributing to code, bug hunting, and documentation.</td>
</tr>
<tr>
<td><b>Test hardware</b></td>
<td>ThinkPad X270 — Intel Core i7-7600U, Intel HD Graphics 620, 7.5 GB RAM,
Linux Mint 22.3 XFCE</td>
</tr>
<tr>
<td><b>License</b></td>
<td>MIT — see <a href="LICENSE">LICENSE</a></td>
</tr>
</table>

<div align="center">
<sub>Without the support of the models above, this project would not have reached this version.</sub>
</div>

### 📄 License

MIT — see [LICENSE](LICENSE).

Support development: [Saweria](https://saweria.co/kabako) · [Ko-fi](https://ko-fi.com/katonbagaskoro)

---

<div align="center">

**Made in Semarang, with coffee and plenty of patience.** ☕🐧
*Dibuat di Semarang, dengan kopi dan banyak kesabaran.*

</div>
