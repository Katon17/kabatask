#!/usr/bin/env python3
"""
release_notes.py — Membuat catatan rilis dari SUMBER KEBENARAN, bukan teks statis.

Sumber:
  1. VERSION          -> dibaca dari src/kabatask.py
  2. Isi perubahan    -> diambil dari bagian ## [X.Y.Z] di CHANGELOG.md
  3. Kerangka         -> .github/RELEASE_NOTES.tpl.md (berisi placeholder)

Placeholder yang dikenali:
  {{VERSION}}        versi tanpa "v"
  {{TAG}}            v + versi
  {{DATE}}           tanggal bagian changelog (mis. 2026-11-27)
  {{DATE_TODAY}}     tanggal hari ini (YYYY-MM-DD)
  {{CHANGELOG_ID}}   isi bagian Indonesia (di bawah heading 🇮🇩)
  {{CHANGELOG_EN}}   isi bagian Inggris  (di bawah heading 🇬🇧)
  {{SHA256}}         isi berkas SHA256SUMS, kalau ada

Pemakaian:
  python3 tools/release_notes.py                  # cetak ke stdout
  python3 tools/release_notes.py -o notes.md      # tulis ke berkas
  python3 tools/release_notes.py --check          # validasi saja (exit 1 kalau gagal)

Keluar dengan kode 1 (dan pesan jelas) kalau:
  * VERSION tidak ada
  * CHANGELOG tidak punya bagian untuk versi itu
  * bagian changelog tidak memuat heading 🇮🇩 atau 🇬🇧
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "src", "kabatask.py")
CHANGELOG = os.path.join(ROOT, "CHANGELOG.md")
TEMPLATE = os.path.join(ROOT, ".github", "RELEASE_NOTES.tpl.md")
SUMS = os.path.join(ROOT, "SHA256SUMS")


def die(msg: str) -> None:
    print(f"[x] {msg}", file=sys.stderr)
    sys.exit(1)


def read_version() -> str:
    if not os.path.exists(SRC):
        die(f"Tidak menemukan {SRC}")
    with open(SRC, encoding="utf-8") as fh:
        m = re.search(r'^VERSION\s*=\s*"([0-9][0-9.]*)"', fh.read(), re.MULTILINE)
    if not m:
        die('Tidak menemukan baris VERSION = "x.y.z" di src/kabatask.py')
    return m.group(1)


def changelog_section(version: str) -> tuple[str, str, str]:
    """Kembalikan (tanggal, blok_indonesia, blok_inggris) untuk versi ini."""
    if not os.path.exists(CHANGELOG):
        die(f"Tidak menemukan {CHANGELOG}")
    with open(CHANGELOG, encoding="utf-8") as fh:
        text = fh.read()

    # cari heading "## [1.5.1] — 2026-11-27" (pemisah boleh em dash / tanda hubung)
    pattern = re.compile(
        r"^##\s*\[" + re.escape(version) + r"\]\s*(?:—|-|–)?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})?\s*$",
        re.MULTILINE)
    m = pattern.search(text)
    if not m:
        die(f"CHANGELOG.md tidak punya bagian \"## [{version}]\".\n"
            f"    Tambahkan dulu entri untuk versi {version}, lalu jalankan ulang.")
    date = (m.group(1) or "").strip()

    body_start = m.end()
    nxt = re.search(r"^##\s", text[body_start:], re.MULTILINE)
    body = text[body_start: body_start + nxt.start()] if nxt else text[body_start:]
    body = body.strip("\n")
    # buang garis pemisah --- di akhir bagian
    body = re.sub(r"\n?-{3,}\s*$", "", body).strip()

    # pisahkan bagian ID dan EN berdasarkan heading bendera
    parts = re.split(r"^###\s*.*?(?:🇮🇩|🇬🇧).*?$", body, flags=re.MULTILINE)
    flags = re.findall(r"^###\s*.*?(🇮🇩|🇬🇧).*?$", body, flags=re.MULTILINE)
    id_part = en_part = ""
    if "🇮🇩" in flags:
        idx = flags.index("🇮🇩")
        id_part = parts[idx + 1].strip() if idx + 1 < len(parts) else ""
    if "🇬🇧" in flags:
        idx = flags.index("🇬🇧")
        en_part = parts[idx + 1].strip() if idx + 1 < len(parts) else ""

    if not id_part:
        die(f"Bagian changelog {version} tidak memuat heading 🇮🇩 (Indonesia).")
    if not en_part:
        die(f"Bagian changelog {version} tidak memuat heading 🇬🇧 (English).")

    return date, id_part, en_part


def build(version: str) -> str:
    if not os.path.exists(TEMPLATE):
        die(f"Tidak menemukan template {TEMPLATE}")
    with open(TEMPLATE, encoding="utf-8") as fh:
        tpl = fh.read()

    # buang blok komentar HTML (berisi dokumentasi placeholder, bukan untuk rilis)
    tpl = re.sub(r"<!--.*?-->\s*", "", tpl, flags=re.DOTALL)

    date, id_part, en_part = changelog_section(version)

    sums = ""
    if os.path.exists(SUMS):
        with open(SUMS, encoding="utf-8") as fh:
            # hanya tampilkan baris untuk versi ini (abaikan sisa build lama)
            keep = [l for l in fh.read().splitlines()
                    if re.search(r"kabatask_" + re.escape(version) + r"_", l)]
        sums = "\n".join(keep).strip()

    out = (tpl
           .replace("{{VERSION}}", version)
           .replace("{{TAG}}", f"v{version}")
           .replace("{{DATE}}", date)
           .replace("{{DATE_TODAY}}", datetime.date.today().isoformat())
           .replace("{{CHANGELOG_ID}}", id_part)
           .replace("{{CHANGELOG_EN}}", en_part)
           .replace("{{SHA256}}", sums))

    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        die(f"Placeholder belum terisi: {', '.join(sorted(set(left)))}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Buat catatan rilis dari VERSION + CHANGELOG")
    ap.add_argument("-o", "--output", help="tulis ke berkas (default: stdout)")
    ap.add_argument("--check", action="store_true",
                    help="hanya validasi; tidak mencetak apa pun kecuali ringkasan")
    args = ap.parse_args()

    version = read_version()
    notes = build(version)

    if args.check:
        print(f"Catatan rilis v{version}: OK ({len(notes.splitlines())} baris, "
              f"{len(notes)} karakter)")
        return 0

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(notes + "\n")
        print(f"Ditulis: {args.output}  (v{version})")
    else:
        print(notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
