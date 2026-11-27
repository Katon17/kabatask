## 🇮🇩 Bahasa Indonesia

Task manager super ringan untuk laptop tua — **Python stdlib saja, nol dependensi**.

### Yang baru di v1.5.0
- **Terjemahan Indonesia lengkap** — tidak ada lagi bahasa campur
  (sebelumnya `Processes`, `Running`, `Cores`, `Cached`, `Enabled`, `Live`
  masih tersisa di mode Indonesia)
- 104 kunci terjemahan, ganti bahasa **tanpa restart**
- Tes otomatis menolak string yang bahasanya campur

### Performa
| Metrik | Manager Tugas XFCE | **KabaTask** |
|---|---|---|
| RSS | 44.2 MiB | **36.4 MiB** |
| CPU | 3 % | **1 %** |
| VSZ | 460.9 MiB | **74.6 MiB** |

### Instalasi
```bash
sudo apt install ./kabatask_1.5.0_amd64.deb
kabatask
```

**Butuh:** `python3` (≥ 3.8) dan `python3-tk`. Tidak ada yang lain.

### Uji cepat
```bash
sha256sum -c SHA256SUMS
```

---

## 🇬🇧 English

A lightweight task manager for older laptops — **Python stdlib only, zero dependencies**.

### What's new in v1.5.0
- **Complete Indonesian translation** — no more mixed language
  (previously `Processes`, `Running`, `Cores`, `Cached`, `Enabled`, `Live`
  still leaked into Indonesian mode)
- 104 translation keys, switch language **without restarting**
- Automated test rejects strings that mix languages

### Performance
| Metric | XFCE Task Manager | **KabaTask** |
|---|---|---|
| RSS | 44.2 MiB | **36.4 MiB** |
| CPU | 3 % | **1 %** |
| VSZ | 460.9 MiB | **74.6 MiB** |

### Installation
```bash
sudo apt install ./kabatask_1.5.0_amd64.deb
kabatask
```

**Requires:** `python3` (≥ 3.8) and `python3-tk`. Nothing else.

### Quick check
```bash
sha256sum -c SHA256SUMS
```

---

**Made in Semarang, with coffee and plenty of patience.** ☕🐧
