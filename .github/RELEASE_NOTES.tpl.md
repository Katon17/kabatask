<!--
  Template catatan rilis KabaTask.
  JANGAN tulis nomor versi di sini — semua diisi otomatis oleh
  tools/release_notes.py dari src/kabatask.py + CHANGELOG.md.

  Placeholder: {{VERSION}} {{TAG}} {{DATE}} {{DATE_TODAY}}
               {{CHANGELOG_ID}} {{CHANGELOG_EN}} {{SHA256}}
-->

## 🇮🇩 Bahasa Indonesia

**KabaTask {{TAG}}** — task manager super ringan untuk laptop tua.
Python stdlib saja, **nol dependensi**.

### Perubahan
{{CHANGELOG_ID}}

### Instalasi
```bash
sudo apt install ./kabatask_{{VERSION}}_amd64.deb
kabatask
```

Butuh `python3` (≥ 3.8) dan `python3-tk`. Tidak ada yang lain.

### Verifikasi unduhan
```bash
sha256sum -c SHA256SUMS
```
{{SHA256}}

---

## 🇬🇧 English

**KabaTask {{TAG}}** — a lightweight task manager for older laptops.
Python standard library only, **zero dependencies**.

### Changes
{{CHANGELOG_EN}}

### Installation
```bash
sudo apt install ./kabatask_{{VERSION}}_amd64.deb
kabatask
```

Requires `python3` (≥ 3.8) and `python3-tk`. Nothing else.

### Verify the download
```bash
sha256sum -c SHA256SUMS
```
{{SHA256}}

---

<div align="center">

**Made in Semarang, with coffee and plenty of patience.** ☕🐧
*Dibuat di Semarang, dengan kopi dan banyak kesabaran.*

Rilis ini dibuat otomatis pada {{DATE_TODAY}} · This release was generated automatically on {{DATE_TODAY}}

</div>
