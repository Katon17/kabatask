# Panduan Uninstall — Menggantikan Manager Tugas XFCE

# 🇮🇩 Bahasa Indonesia

KabaTask **tidak** bergantung pada `xfce4-taskmanager`. Paket itu boleh dihapus —
tapi ada satu jebakan yang harus kamu hindari.

## Hasil cek di Linux Mint 22.3 (terverifikasi)

```
apt-get -s remove xfce4-taskmanager

xfce4-taskmanager
Reverse Depends:
  xfce4-goodies
  procharbor-nano

The following packages will be REMOVED:
  xfce4-goodies  xfce4-taskmanager

0 upgraded, 0 newly installed, 2 to remove and 31 not upgraded.
```

`xfce4-goodies` adalah **metapackage** — sekadar daftar isi, tanpa file program.
Menghapusnya **tidak** menghapus isinya. Paket yang benar-benar hilang hanya
`xfce4-taskmanager`.

## ⚠️ JEBAKAN: jangan jalankan `autoremove`

Setelah `xfce4-goodies` hilang, 13 paket goodies berubah status menjadi
*"automatically installed and no longer required"*:

```
mousepad ristretto xfburn xfce4-battery-plugin xfce4-clipman
xfce4-cpugraph-plugin xfce4-diskperf-plugin xfce4-fsguard-plugin
xfce4-genmon-plugin xfce4-netload-plugin xfce4-sensors-plugin
xfce4-smartbookmark-plugin xfce4-wavelan-plugin libmousepad0
```

`apt autoremove` akan **mencabut semuanya**. Kalau `xfce4-cpugraph-plugin` atau
`xfce4-netload-plugin` ada di panelmu, panelnya bisa kosong.

## Prosedur aman — 3 langkah

### 1. Lindungi paket goodies dulu

```bash
sudo apt-mark manual mousepad ristretto xfburn libmousepad0 \
  xfce4-battery-plugin xfce4-clipman xfce4-cpugraph-plugin \
  xfce4-diskperf-plugin xfce4-fsguard-plugin xfce4-genmon-plugin \
  xfce4-netload-plugin xfce4-sensors-plugin xfce4-smartbookmark-plugin \
  xfce4-wavelan-plugin
```

### 2. Hapus Task Manager XFCE + sisa ProcHarbor lama

```bash
sudo apt remove procharbor-nano xfce4-taskmanager
```

`procharbor-nano` (ProcHarbor versi lama) justru **dialah yang menarik
`xfce4-taskmanager`** sebagai dependensi. Menghapusnya sekalian membuat
`xfce4-goodies` tidak lagi ikut tercabut.

### 3. Verifikasi

```bash
dpkg -l xfce4-taskmanager          # harus "un" atau "rc"
dpkg -l mousepad xfburn ristretto  # harus "ii" (masih terpasang)
apt-get -s autoremove | tail -5    # harus pendek, bukan daftar panjang
```

Kalau baris terakhir masih panjang, **jangan** jalankan `autoremove`.

## Alternatif: sembunyikan saja

Tidak perlu menghapus apa pun — klik kanan menu aplikasi → **Edit Applications** →
hapus centang *Manager Tugas*. Programnya tetap terpasang dan bisa dipanggil
kapan saja lewat `xfce4-taskmanager` bila diperlukan.

## Jaring pengaman

`top` selalu ada di sistem dan tidak bisa hilang. KabaTask bisa dipasang ulang kapan saja:

```bash
sudo apt install --reinstall ./kabatask_1.5.0_amd64.deb
```

---

# 🇬🇧 English

KabaTask does **not** depend on `xfce4-taskmanager`. That package can be removed —
but there is one trap you must avoid.

## What the check on Linux Mint 22.3 showed (verified)

```
apt-get -s remove xfce4-taskmanager

xfce4-taskmanager
Reverse Depends:
  xfce4-goodies
  procharbor-nano

The following packages will be REMOVED:
  xfce4-goodies  xfce4-taskmanager

0 upgraded, 0 newly installed, 2 to remove and 31 not upgraded.
```

`xfce4-goodies` is a **metapackage** — just a contents list, with no program files.
Removing it does **not** remove its contents. The only package actually lost is
`xfce4-taskmanager`.

## ⚠️ THE TRAP: do not run `autoremove`

Once `xfce4-goodies` is gone, 13 goodies packages flip to
*"automatically installed and no longer required"*:

```
mousepad ristretto xfburn xfce4-battery-plugin xfce4-clipman
xfce4-cpugraph-plugin xfce4-diskperf-plugin xfce4-fsguard-plugin
xfce4-genmon-plugin xfce4-netload-plugin xfce4-sensors-plugin
xfce4-smartbookmark-plugin xfce4-wavelan-plugin libmousepad0
```

`apt autoremove` will **pull all of them out**. If `xfce4-cpugraph-plugin` or
`xfce4-netload-plugin` sits in your panel, the panel may end up empty.

## Safe procedure — 3 steps

### 1. Protect the goodies packages first

```bash
sudo apt-mark manual mousepad ristretto xfburn libmousepad0 \
  xfce4-battery-plugin xfce4-clipman xfce4-cpugraph-plugin \
  xfce4-diskperf-plugin xfce4-fsguard-plugin xfce4-genmon-plugin \
  xfce4-netload-plugin xfce4-sensors-plugin xfce4-smartbookmark-plugin \
  xfce4-wavelan-plugin
```

### 2. Remove XFCE Task Manager + the old ProcHarbor leftovers

```bash
sudo apt remove procharbor-nano xfce4-taskmanager
```

`procharbor-nano` (an older ProcHarbor) is actually **the package that pulls
`xfce4-taskmanager`** in as a dependency. Removing it as well means
`xfce4-goodies` no longer gets dragged out.

### 3. Verify

```bash
dpkg -l xfce4-taskmanager          # should be "un" or "rc"
dpkg -l mousepad xfburn ristretto  # should be "ii" (still installed)
apt-get -s autoremove | tail -5    # should be short, not a long list
```

If the last line is still long, do **not** run `autoremove`.

## Alternative: just hide it

No need to remove anything — right-click the application menu → **Edit Applications** →
uncheck *Task Manager*. It stays installed and can still be launched via
`xfce4-taskmanager` whenever you need it.

## Safety net

`top` is always present and cannot go missing. KabaTask can be reinstalled any time:

```bash
sudo apt install --reinstall ./kabatask_1.5.0_amd64.deb
```
