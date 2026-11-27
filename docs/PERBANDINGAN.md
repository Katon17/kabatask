# Perbandingan / Comparison — KabaTask vs Manager Tugas XFCE

# 🇮🇩 Bahasa Indonesia

Diukur di **ThinkPad X270** (i7-7600U, 2 core / 4 thread, 7.5 GB RAM),
**Linux Mint 22.3 XFCE**, kedua aplikasi berjalan bersamaan.
Angka dibaca dari kolom Manager Tugas XFCE sendiri.

| Metrik | Manager Tugas XFCE | **KabaTask** | Selisih |
|---|---|---|---|
| **RSS** (memori fisik) | 44.2 MiB | **36.4 MiB** | **18 % lebih hemat** |
| **CPU** | 3 % | **1 %** | **3× lebih ringan** |
| **VSZ** (alamat virtual) | 460.9 MiB | **74.6 MiB** | **6.2× lebih kecil** |
| Proses terpantau | 239 | 240 | seri |

**Kesimpulan: KabaTask lebih ringan di ketiga metrik.**

## ⚠️ Koreksi: VSZ bukan RSS

Angka 460.9 MB itu **VSZ** (Virtual Set Size — total ruang alamat virtual),
*bukan* RSS. Angka RSS sebenarnya **44.2 MiB**.

Perbandingan VSZ vs RSS selalu menyesatkan, karena VSZ menghitung memori yang
*dipesan* (termasuk yang belum tentu dipakai) sementara RSS menghitung yang
benar-benar menempel di RAM.

Perbandingan yang benar: **44.2 MiB vs 36.4 MiB** — KabaTask lebih hemat 18 %.
Bukan 20×. Masih menang, tapi cukup tipis.

## Rincian fitur

| | Manager Tugas XFCE | KabaTask |
|---|---|---|
| Bahasa | C + GTK3 | Python + Tkinter |
| Toolkit | GTK3 + tema + pixbuf | Tk 8.6 |
| Grafik riwayat | 2 mini chart | 5 kartu + grafik 60 detik |
| Detail CPU | tidak ada | 12 field (kecepatan, cache, virtualisasi) |
| Detail GPU | tidak ada | penggunaan, frekuensi, mesin, driver |
| Dua bahasa | tidak | ID / EN, ganti tanpa restart |
| Integrasi desktop | resmi XFCE | baru, belum teruji lama |

**Yang tidak bisa diklaim:** KabaTask belum teruji selama Manager Tugas XFCE.
Dia bagian resmi XFCE dan sudah dipakai jutaan orang. KabaTask baru v1.5.0.

## Rincian RSS 36.4 MiB — ke mana saja?

Diukur bertahap (headless, tanpa jendela):

```
1. python3 kosong            :  8 MB
2. + impor kabatask.py       : 14 MB
3. + sampel 240 proses       : 15 MB
4. Tk + jendela + 240 baris  : +18-21 MB  -> total ~36 MB
```

**Tk menyumbang lebih dari separuh.** Kode sampling-nya sendiri hanya ~1 MB.

RSS di Linux menghitung halaman yang dipetakan proses, termasuk library bersama
(libc, libX11, font). Untuk perbandingan lebih adil, pakai **PSS** yang membagi
halaman bersama secara proporsional:

```bash
grep -E '^(Rss|Pss):' /proc/$(pgrep -f kabatask | head -1)/smaps_rollup
```

PSS KabaTask biasanya **25-30 MB**, lebih rendah dari RSS 36 MB.

## Riwayat penurunan CPU

| Versi | CPU | Perubahan |
|---|---|---|
| v1.4.2 | 5.7 % | render ulang semua baris setiap tick |
| **v1.4.3** | **1 %** | baris yang nilainya tidak berubah tidak ditulis ulang |

Penyebab CPU tinggi di v1.4.2: `tree.item(iid, values=...)` dipanggil untuk semua
~240 baris setiap detik, padahal yang berubah hanya beberapa. Setiap panggilan
adalah satu perjalanan Tcl. Sejak v1.4.3 nilai terakhir disimpan per baris dan
baris identik dilewati — nol operasi tulis saat data diam.

## Cara mengukur sendiri

```bash
for i in $(seq 36); do
  printf "%s  kabatask=" "$(date +%H:%M:%S)"
  ps -o rss=,pcpu= -p "$(pgrep -f src/kabatask.py | head -1)" 2>/dev/null | tr -s ' '
  printf "  xfce="
  ps -o rss=,pcpu= -p "$(pgrep -x xfce4-taskmanager | head -1)" 2>/dev/null | tr -s ' '
  sleep 5
done | tee /tmp/perbandingan.txt
```

`rss` dalam KB, `pcpu` dalam persen (rata-rata sejak proses mulai).

---

# 🇬🇧 English

Measured on a **ThinkPad X270** (i7-7600U, 2 cores / 4 threads, 7.5 GB RAM),
**Linux Mint 22.3 XFCE**, with both applications running side by side.
Numbers read from XFCE Task Manager's own columns.

| Metric | XFCE Task Manager | **KabaTask** | Difference |
|---|---|---|---|
| **RSS** (physical memory) | 44.2 MiB | **36.4 MiB** | **18 % less** |
| **CPU** | 3 % | **1 %** | **3× lighter** |
| **VSZ** (virtual address space) | 460.9 MiB | **74.6 MiB** | **6.2× smaller** |
| Processes tracked | 239 | 240 | tie |

**Conclusion: KabaTask is lighter on all three metrics.**

## ⚠️ Correction: VSZ is not RSS

That 460.9 MB figure is **VSZ** (Virtual Set Size — total virtual address space),
*not* RSS. The actual RSS is **44.2 MiB**.

Comparing VSZ against RSS is always misleading, because VSZ counts memory that is
*reserved* (including pages that may never be used) while RSS counts what is
actually resident in RAM.

The correct comparison: **44.2 MiB vs 36.4 MiB** — KabaTask uses 18 % less.
Not 20×. Still a win, but a modest one.

## Feature breakdown

| | XFCE Task Manager | KabaTask |
|---|---|---|
| Language | C + GTK3 | Python + Tkinter |
| Toolkit | GTK3 + theme + pixbuf | Tk 8.6 |
| History graphs | 2 mini charts | 5 cards + 60-second graph |
| CPU details | none | 12 fields (speed, cache, virtualization) |
| GPU details | none | utilization, frequency, engine, driver |
| Two languages | no | ID / EN, switch without restart |
| Desktop integration | official XFCE | new, not yet battle-tested |

**What cannot be claimed:** KabaTask has not been battle-tested as long as XFCE
Task Manager. That one is an official XFCE component used by millions. KabaTask
is only at v1.5.0.

## Where the 36.4 MiB RSS goes

Measured step by step (headless, no window):

```
1. bare python3              :  8 MB
2. + import kabatask.py      : 14 MB
3. + sample 240 processes    : 15 MB
4. Tk + window + 240 rows    : +18-21 MB  -> ~36 MB total
```

**Tk accounts for more than half.** The sampling code itself costs only ~1 MB.

RSS on Linux counts every page a process maps, including shared libraries
(libc, libX11, fonts). For a fairer comparison use **PSS**, which splits shared
pages proportionally:

```bash
grep -E '^(Rss|Pss):' /proc/$(pgrep -f kabatask | head -1)/smaps_rollup
```

KabaTask's PSS is typically **25-30 MB**, lower than the 36 MB RSS.

## CPU reduction history

| Version | CPU | Change |
|---|---|---|
| v1.4.2 | 5.7 % | rewrote every row on every tick |
| **v1.4.3** | **1 %** | unchanged rows are no longer rewritten |

The cause of the high CPU in v1.4.2: `tree.item(iid, values=...)` was called for
all ~240 rows every second, even though only a few changed. Every call is one Tcl
round-trip. Since v1.4.3 the last value is cached per row and identical rows are
skipped — zero write operations while the data sits still.

## Measuring it yourself

```bash
for i in $(seq 36); do
  printf "%s  kabatask=" "$(date +%H:%M:%S)"
  ps -o rss=,pcpu= -p "$(pgrep -f src/kabatask.py | head -1)" 2>/dev/null | tr -s ' '
  printf "  xfce="
  ps -o rss=,pcpu= -p "$(pgrep -x xfce4-taskmanager | head -1)" 2>/dev/null | tr -s ' '
  sleep 5
done | tee /tmp/comparison.txt
```

`rss` is in KB, `pcpu` is a percentage averaged since process start.
