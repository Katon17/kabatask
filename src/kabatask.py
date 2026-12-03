#!/usr/bin/env python3
"""
ProcHarbor Nano — task manager ringan, tampilan ala Windows Task Manager.

Python stdlib saja: tkinter + /proc. Tanpa PyGObject, GTK4, cairo, atau subprocess.
Target ThinkPad X270 (i7-7600U): RSS ~28-35 MB, CPU idle <2%.

Perubahan v1.1:
  * FIX: kolom Name selebar konten -> sekarang membentang mengisi sisa lebar
  * FIX: uptime 0:00:00 (salah parse /proc/loadavg)
  * BARU: sidebar navigasi + halaman Performance bergaya WTM (kartu kiri + grafik besar)
  * BARU: detail CPU (speed, core, cache, virtualisasi), Memory, Disk, Network
"""

from __future__ import annotations

import os
import pwd
import re
import signal
import sys
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

# ===========================================================================
# BRANDING — ubah di sini saja kalau mau ganti nama / kredit / link donasi
# ===========================================================================
APP_NAME = "KabaTask"
APP_TAGLINE = "Task manager ringan untuk laptop tua"
VERSION = "1.5.3"
AUTHOR = "Katon Bagaskoro"
LICENSE = "MIT"
DESCRIPTION = (
    "Task manager yang ditulis ulang dari nol dengan Python stdlib saja:\n"
    "tkinter + pembacaan /proc langsung. Tanpa PyGObject, GTK4, cairo, atau subprocess.\n"
    "Target perangkat: ThinkPad X270 (i7-7600U, Intel HD 620, 8 GB)."
)
CREDITS_DEV = "Katon Bagaskoro"
LANG = "id"          # bahasa UI: "id" atau "en" (bisa diubah dari About / env PH_LANG)
ICON_NAME = "io.github.kabako.kabatask"
CREDITS_AI = (
    "Claude", "Gemini", "GPT", "Muse", "Qwen", "Hy", "Kimi", "Inkling",
    "Grok", "MiMo", "DeepSeek", "GLM", "MiniMax", "Step", "Mistral",
    "Beam", "Spark", "Nemotron", "Solar",
)
DONATIONS = (
    ("Saweria", "https://saweria.co/kabako", "#e8a33d"),
    ("Ko-fi", "https://ko-fi.com/katonbagaskoro", "#ff5f5f"),
)
THANKS = "thanks"   # kunci terjemahan; lihat STRINGS["thanks"]
CLK = os.sysconf("SC_CLK_TCK")
PAGE = os.sysconf("SC_PAGE_SIZE")
MY_UID = os.getuid()
MY_PID = os.getpid()
HIST = 60

# ------------------------------------------------------------------ tema WTM
BG = "#1c1c1c"          # latar utama
PANEL = "#252526"       # sidebar
CARD = "#2a2a2a"        # kartu performance
LIST = "#1c1c1c"        # area tabel
BORDER = "#3a3a3a"
FG = "#eaeaea"
FG_DIM = "#a8a8a8"
FG_FAINT = "#787878"
ACCENT = "#4cc2ff"
GREEN = "#5bc236"
AMBER = "#f0b429"
ORANGE = "#f28c28"
RED = "#ef5350"
SEL = "#2b4f66"
GRID = "#383838"

STATE_KEYS = ("R", "S", "D", "I", "T", "t", "Z", "X", "W")


def state_label(code: str) -> str:
    """Label status proses sesuai bahasa aktif."""
    if code in STATE_KEYS:
        return t(f"state_{code}")
    return code

SYSTEM_NAMES = {
    "systemd", "kthreadd", "kworker", "ksoftirqd", "migration", "rcu_sched",
    "rcu_bh", "watchdog", "kdevtmpfs", "kauditd", "khungtaskd", "ksmd",
    "kcompactd", "kswapd", "khugepaged", "jbd2", "systemd-journal",
    "systemd-udevd", "systemd-logind", "dbus-daemon", "cron", "rsyslogd",
    "avahi-daemon", "NetworkManager", "wpa_supplicant", "thermald",
    "irqbalance", "polkitd", "udisksd", "upowerd", "accounts-daemon",
    "ModemManager", "cupsd", "acpid", "bluetoothd", "lightdm", "gdm",
}


# ------------------------------------------------------------------ format


# ===========================================================================
# i18n — dua bahasa: Indonesia (id) dan Inggris (en)
# ===========================================================================
LANGS = ("id", "en")
LANG_NAMES = {"id": "Indonesia", "en": "English"}
LANG_FLAG = {"id": "ID", "en": "EN"}

STRINGS = {
    # --- umum
    "app_tagline": {
        "id": "Task manager ringan untuk laptop tua",
        "en": "A lightweight task manager for older laptops",
    },
    "description": {
        "id": ("Task manager yang ditulis ulang dari nol dengan Python stdlib saja:\n"
               "Tkinter untuk antarmuka, /proc untuk data. Tanpa dependensi eksternal,\n"
               "tanpa GTK, tanpa PyGObject."),
        "en": ("A task manager rewritten from scratch using only the Python standard\n"
               "library: Tkinter for the interface, /proc for the data. No external\n"
               "dependencies, no GTK, no PyGObject."),
    },
    "thanks": {
        "id": "Dibuat di Semarang, dengan kopi dan banyak kesabaran",
        "en": "Made in Semarang, with coffee and plenty of patience",
    },
    # --- navigasi
    "nav_processes": {"id": "Proses", "en": "Processes"},
    "nav_performance": {"id": "Performa", "en": "Performance"},
    "about": {"id": "Tentang", "en": "About"},
    "language": {"id": "Bahasa", "en": "Language"},
    # --- tombol
    "pause": {"id": "Jeda", "en": "Pause"},
    "resume": {"id": "Lanjutkan", "en": "Resume"},
    "end_task": {"id": "Hentikan task", "en": "End task"},
    "search": {"id": "Cari", "en": "Search"},
    "show_system": {"id": "Tampilkan sistem", "en": "Show System"},
    # --- tabel
    "col_name": {"id": "Nama", "en": "Name"},
    "col_pid": {"id": "PID", "en": "PID"},
    "col_user": {"id": "Pengguna", "en": "User"},
    "col_status": {"id": "Status", "en": "Status"},
    "col_cpu": {"id": "CPU", "en": "CPU"},
    "col_memory": {"id": "Memori", "en": "Memory"},
    "col_threads": {"id": "Thread", "en": "Threads"},
    "group_self": {"id": "KabaTask (aplikasi ini)", "en": "KabaTask (this app)"},
    "self_label": {"id": "{app} (ini aplikasi ini)", "en": "{app} (this app)"},
    "group_apps": {"id": "Aplikasi", "en": "Apps"},
    "group_background": {"id": "Latar belakang", "en": "Background"},
    "group_system": {"id": "Sistem", "en": "System"},
    "n_processes": {"id": "{n} proses", "en": "{n} processes"},
    "n_proc": {"id": "{n} proses", "en": "{n} proc"},
    # --- status proses (istilah kernel Linux; Indonesia memakai padanan resmi)
    "state_R": {"id": "Berjalan", "en": "Running"},
    "state_S": {"id": "Tidur", "en": "Sleeping"},
    "state_D": {"id": "Tidur disk", "en": "Disk sleep"},
    "state_I": {"id": "Menganggur", "en": "Idle"},
    "state_T": {"id": "Ditangguhkan", "en": "Suspended"},
    "state_t": {"id": "Ditangguhkan", "en": "Suspended"},
    "state_Z": {"id": "Zombi", "en": "Zombie"},
    "state_X": {"id": "Mati", "en": "Dead"},
    "state_W": {"id": "Paging", "en": "Paging"},
    # --- halaman performa: judul kartu
    "perf_cpu": {"id": "CPU", "en": "CPU"},
    "perf_memory": {"id": "Memori", "en": "Memory"},
    "perf_disk": {"id": "Disk", "en": "Disk"},
    "perf_wifi": {"id": "Wi-Fi", "en": "Wi-Fi"},
    "perf_gpu": {"id": "GPU", "en": "GPU"},
    # --- caption grafik
    "cap_utilization": {"id": "% Penggunaan", "en": "% Utilization"},
    "cap_memory": {"id": "% Penggunaan memori", "en": "% Memory usage"},
    "cap_disk": {"id": "Kecepatan baca / tulis", "en": "Read / write speed"},
    "cap_net": {"id": "Kecepatan kirim / terima", "en": "Send / receive speed"},
    "disk_io_all": {"id": "Disk I/O (semua perangkat)", "en": "Disk I/O (all devices)"},
    "iface": {"id": "Antarmuka: {name}", "en": "Interface: {name}"},
    "total": {"id": "{v} total", "en": "{v} total"},
    "gpu_none": {"id": "Tidak ada GPU terdeteksi", "en": "No GPU detected"},
    "gpu_none_short": {"id": "tidak terdeteksi", "en": "not detected"},
    "gpu_none_hint": {
        "id": "Tidak terdeteksi di /sys/class/drm",
        "en": "Not detected in /sys/class/drm",
    },
    # --- label detail
    "f_utilization": {"id": "Penggunaan", "en": "Utilization"},
    "f_speed": {"id": "Kecepatan", "en": "Speed"},
    "f_processes": {"id": "Proses", "en": "Processes"},
    "f_threads": {"id": "Thread", "en": "Threads"},
    "f_uptime": {"id": "Waktu nyala", "en": "Up time"},
    "f_base_speed": {"id": "Kecepatan dasar", "en": "Base speed"},
    "f_cores": {"id": "Inti", "en": "Cores"},
    "f_logical": {"id": "Prosesor logis", "en": "Logical processors"},
    "f_virtualization": {"id": "Virtualisasi", "en": "Virtualization"},
    "f_l1": {"id": "Cache L1", "en": "L1 cache"},
    "f_l2": {"id": "Cache L2", "en": "L2 cache"},
    "f_l3": {"id": "Cache L3", "en": "L3 cache"},
    "f_in_use": {"id": "Terpakai", "en": "In use"},
    "f_available": {"id": "Tersedia", "en": "Available"},
    "f_cached": {"id": "Ter-cache", "en": "Cached"},
    "f_free": {"id": "Kosong", "en": "Free"},
    "f_swap_used": {"id": "Swap terpakai", "en": "Swap in use"},
    "f_swap_total": {"id": "Swap total", "en": "Swap total"},
    "f_read": {"id": "Baca", "en": "Read"},
    "f_write": {"id": "Tulis", "en": "Write"},
    "f_receive": {"id": "Terima", "en": "Receive"},
    "f_send": {"id": "Kirim", "en": "Send"},
    "f_load": {"id": "Beban", "en": "Load"},
    "f_frequency": {"id": "Frekuensi", "en": "Frequency"},
    "f_source": {"id": "Sumber data", "en": "Data source"},
    "f_engine": {"id": "Mesin", "en": "Engine"},
    "f_gpu_mem": {"id": "Memori GPU", "en": "GPU memory"},
    "f_pci": {"id": "ID PCI", "en": "PCI ID"},
    "f_driver": {"id": "Driver", "en": "Driver"},
    "f_integrated": {"id": "Integrasi", "en": "Integration"},
    "integrated_val": {
        "id": "Terintegrasi (RAM bersama)",
        "en": "Integrated (shared RAM)",
    },
    "src_waiting": {"id": "menunggu sampel", "en": "waiting for sample"},
    "enabled": {"id": "Aktif", "en": "Enabled"},
    "disabled": {"id": "Nonaktif", "en": "Disabled"},
    "chart_seconds": {"id": "{n} detik", "en": "{n} seconds"},
    # --- status bar
    "live": {"id": "Langsung", "en": "Live"},
    "paused": {"id": "Dijeda", "en": "Paused"},
    "summary": {
        "id": "{procs} proses · {threads} thread · CPU {cpu}% · RAM {mem}% · nyala {up}",
        "en": "{procs} processes · {threads} threads · CPU {cpu}% · RAM {mem}% · up {up}",
    },
    # --- menu klik kanan
    "m_end_pid": {"id": "Hentikan task  (PID {pid})", "en": "End task  (PID {pid})"},
    "m_force": {"id": "Paksa hentikan (SIGKILL)", "en": "Force kill (SIGKILL)"},
    "m_copy_pid": {"id": "Salin PID", "en": "Copy PID"},
    "m_expand": {"id": "Buka", "en": "Expand"},
    "m_collapse": {"id": "Tutup", "en": "Collapse"},
    "m_end_all": {"id": "Hentikan semua ({n})", "en": "End all ({n})"},
    # --- About
    "about_title": {"id": "Tentang {app}", "en": "About {app}"},
    "version": {"id": "versi {v}", "en": "version {v}"},
    "made_by": {"id": "Dibuat oleh", "en": "Created by"},
    "license": {"id": "Lisensi", "en": "License"},
    "license_thanks": {
        "id": "Lisensi {lic}  ·  {thanks}",
        "en": "License {lic}  ·  {thanks}",
    },
    "helped_by": {
        "id": "Dibantu oleh model AI berikut",
        "en": "Assisted by the following AI models",
    },
    "support": {"id": "Dukung pengembangan", "en": "Support development"},
    "copy_about": {"id": "Salin teks Tentang", "en": "Copy About text"},
    "copied": {"id": "Tersalin ✓", "en": "Copied ✓"},
    "close": {"id": "Tutup", "en": "Close"},
    "need_display": {
        "id": ("Butuh sesi grafis (DISPLAY tidak diset). "
               "Jalankan dari desktop, atau pakai --about."),
        "en": ("A graphical session is required (DISPLAY is not set). "
               "Run it from the desktop, or use --about."),
    },
}


def current_lang() -> str:
    env = os.environ.get("PH_LANG", "").strip().lower()
    if env in LANGS:
        return env
    return LANG


def t(key: str, **kw) -> str:
    """Ambil string UI sesuai bahasa aktif."""
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(current_lang()) or entry.get("id") or key
    if kw:
        try:
            return text.format(**kw)
        except (KeyError, IndexError):
            return text
    return text


def set_lang(lang: str) -> None:
    global LANG
    if lang in LANGS:
        LANG = lang


# ---- preferensi (disimpan di ~/.config/kabatask/prefs.json) ----------------
PREFS_DIR = os.path.join(os.path.expanduser("~"), ".config", "kabatask")
PREFS_FILE = os.path.join(PREFS_DIR, "prefs.json")


def load_prefs() -> dict:
    try:
        import json
        with open(PREFS_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_prefs(**kw) -> None:
    """Simpan preferensi tanpa pernah melempar error (mis. HOME read-only)."""
    try:
        import json
        data = load_prefs()
        data.update({k: v for k, v in kw.items() if v is not None})
        os.makedirs(PREFS_DIR, exist_ok=True)
        tmp = PREFS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, PREFS_FILE)
    except (OSError, ValueError, ImportError):
        pass


def cpu_pct(ticks_delta: float, dt: float, ncpu: int) -> float:
    """CPU % dengan skala 100% = SELURUH mesin (sama dengan top / XFCE Task Manager).

    ticks_delta : selisih (utime+stime) dalam jiffies
    dt          : selang waktu nyata dalam detik
    ncpu        : jumlah core logis
    """
    if dt <= 0 or ncpu <= 0:
        return 0.0
    return max(0.0, ticks_delta / CLK / dt * 100.0 / ncpu)


def fmt_bytes(n: float) -> str:
    n = float(n or 0)
    if n < 1024:
        return f"{n:.0f} B"
    for unit in ("KB", "MB", "GB", "TB"):
        n /= 1024.0
        if n < 1024:
            return f"{n:.1f} {unit}" if n < 100 else f"{n:.0f} {unit}"
    return f"{n:.0f} PB"


def fmt_rate(n: float) -> str:
    return fmt_bytes(n) + "/s"


def fmt_uptime(sec: float) -> str:
    sec = int(sec or 0)
    d, sec = divmod(sec, 86400)
    h, sec = divmod(sec, 3600)
    m, s = divmod(sec, 60)
    if d:
        return f"{d}:{h:02d}:{m:02d}:{s:02d}"
    return f"{h}:{m:02d}:{s:02d}"


def fmt_cache(size: str) -> str:
    """Ubah ukuran cache dari /sys ("32K", "4096K") jadi enak dibaca."""
    if not size:
        return "—"
    size = size.strip()
    m = re.match(r"^(\d+)([KMG]?)$", size, re.I)
    if not m:
        return size
    n = int(m.group(1))
    unit = (m.group(2) or "").upper()
    mult = {"": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3}[unit]
    return fmt_bytes(n * mult)


def icon_candidates(size: int):
    """Lokasi file ikon PNG: sistem (hicolor), folder paket, lalu folder kerja."""
    here = os.path.dirname(os.path.abspath(__file__))
    return (
        f"/usr/share/icons/hicolor/{size}x{size}/apps/{ICON_NAME}.png",
        os.path.join(here, "..", "pkg", f"icon{size}.png"),
        os.path.join(here, "..", "..", "share", "icons", "hicolor",
                     f"{size}x{size}", "apps", f"{ICON_NAME}.png"),
        os.path.join(here, f"icon{size}.png"),
    )


def draw_fallback_icon(size: int = 32):
    """Ikon cadangan murni Tk (tanpa file/Pillow), untuk tray bila paket belum pasang ikon."""
    img = tk.PhotoImage(width=size, height=size)
    top = (8, 94, 188)
    bot = (26, 130, 226)
    front = (108, 187, 245)
    rows = []
    for y in range(size):
        t = y / max(1, size - 1)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        row = []
        for x in range(size):
            # sudut membulat sederhana
            corner = ((x < 2 or x > size - 3) and (y < 2 or y > size - 3))
            if corner:
                row.append("#%02x%02x%02x" % col)
                continue
            # bentuk grafik: naik-turun sederhana
            peak = size * 0.55 + (size * 0.16) * (
                1 if x < size * 0.28 else -0.6 if x < size * 0.45
                else 1.4 if x < size * 0.68 else 0.2)
            if y > peak:
                row.append("#%02x%02x%02x" % front)
            else:
                row.append("#%02x%02x%02x" % col)
        rows.append("{" + " ".join(row) + "}")
    try:
        img.put(" ".join(rows))
    except tk.TclError:
        pass
    return img


def glob_paths(pattern: str):
    import glob as _glob
    return _glob.glob(pattern)


def read(path: str, limit=1 << 20) -> str:
    try:
        with open(path, "rb") as fh:
            return fh.read(limit).decode("utf-8", "replace")
    except OSError:
        return ""


# ------------------------------------------------------------------ sampler
class Proc:
    __slots__ = ("pid", "ppid", "name", "state", "utime", "stime", "rss", "vsz",
                 "threads", "nice", "start", "cpu", "mem_pct", "user", "cmdline",
                 "app", "category", "pss")

    def __init__(self):
        self.app = ""
        self.category = "background"
        self.pss = 0            # 0 = belum dibaca; lihat Sampler.sample_pss()


def read_pss(pid: int) -> int:
    """PSS proses dalam bita dari /proc/<pid>/smaps_rollup (0 kalau tidak ada).

    PSS membagi halaman bersama (library, binary) secara proporsional, jadi
    jumlah PSS beberapa proses tidak melebih-lebihkan memori terpakai —
    berbeda dengan RSS yang menghitung halaman bersama penuh di setiap proses.
    Butuh izin baca; proses milik user lain akan mengembalikan 0.
    """
    try:
        with open(f"/proc/{pid}/smaps_rollup", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.startswith("Pss:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return 0


class Sampler:
    def __init__(self):
        self.prev = {}
        self.prev_ts = 0.0
        self.procs: list[Proc] = []
        # Semua nilai CPU memakai skala "100% = seluruh mesin" (seperti top),
        # bukan "100% = satu core" (seperti ps). Konsisten di seluruh aplikasi.
        self.ncpu = os.cpu_count() or 1
        self.total_mem = 1
        self.cpu_util = 0.0
        self.per_core: list[float] = []
        self.mem = {}
        self.swap = {}
        self.load = (0.0, 0.0, 0.0)
        self.uptime = 0.0
        # PSS: dibaca bergiliran (bukan tiap tick) supaya tetap murah.
        # smaps_rollup ~8x lebih mahal daripada statm, jadi rotasi per tick
        # dengan kedaluwarsa 3 detik memberi akurasi cukup pada beban minimal.
        self._pss: dict[int, tuple[float, int, int]] = {}   # pid -> (waktu, start, pss)
        self._pss_idx = 0
        self.pss_ttl = 3.0            # detik; PSS dianggap sah selama ini
        self.pss_ttl_gagal = 30.0     # detik; proses tak terbaca dicoba ulang jarang
        self.pss_anggaran_ms = 8.0    # anggaran waktu baca PSS per tick
        self.hist = {"cpu": [], "mem": [], "disk_r": [], "disk_w": [],
                     "rx": [], "tx": []}
        self.hist_gpu: list[float] = []
        self.disk_prev = ()
        self.net_prev = ()
        self.disk_rate = (0.0, 0.0)
        self.net_rate = (0.0, 0.0)
        self._prev_cpu = None
        self._prev_cores: list[tuple] = []
        # CPU & RSS proses sendiri (untuk dibandingkan dengan Task Manager lain)
        self.self_rss = 0
        self.self_cpu = 0.0
        self._self_prev = None
        self.user_cache = {}
        self.prev_meta = {}
        self._meta_ts = 0.0
        # statis
        self.cpu_model = self._cpu_model()
        self.kernel = os.uname().release
        self.host = os.uname().nodename
        self.distro = self._distro()
        self.boot = self._btime()
        self.net_iface = self._main_iface()
        self.phys_cores = self._phys_cores()
        self.cpu_flags = self._flags()
        self.speed_ghz = 0.0
        # --- GPU ---------------------------------------------------------
        self.gpu_name, self.gpu_pci = self._find_gpu()
        self.gpu_engine_paths = self._gpu_engine_paths()
        self.gpu_rc6_path = self._gpu_rc6_path()
        self.gpu_freq_paths = self._gpu_freq_paths()
        self.gpu_vram_total = self._gpu_vram()
        self.gpu_source = ""
        self.gpu_util = 0.0
        self.gpu_freq_mhz = 0.0
        self.gpu_vram_used = 0
        self.gpu_engine_name = ""
        self._gpu_prev = {}
        self._gpu_prev_ts = 0.0
        self._gpu_rc6_prev = None
        self._gpu_slow = (os.environ.get("PH_GPU_SLOW", "1") == "1")
        self._gpu_slow_ts = 0.0
        self._gpu_slow_val = 0.0
        self.base_ghz = self._base_ghz()
        self.max_ghz = self._max_ghz()
        self.caches = self._caches()

    # ---- static info ------------------------------------------------------
    def _cpu_model(self):
        for line in read("/proc/cpuinfo").splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
        return "CPU"

    def _flags(self):
        for line in read("/proc/cpuinfo").splitlines():
            if line.startswith("flags"):
                return set(line.split(":", 1)[1].split())
        return set()

    def _phys_cores(self):
        ids = set()
        for i in range(self.ncpu):
            p = f"/sys/devices/system/cpu/cpu{i}/topology/core_id"
            v = read(p, 32).strip()
            if v:
                ids.add(v)
        return len(ids) or self.ncpu

    def _distro(self):
        for line in read("/etc/os-release").splitlines():
            if line.startswith("PRETTY_NAME="):
                return line.split("=", 1)[1].strip().strip('"')
        return "Linux"

    def _btime(self):
        for line in read("/proc/stat").splitlines():
            if line.startswith("btime"):
                return float(line.split()[1])
        return time.time()

    def _main_iface(self):
        best, best_val = None, -1
        for name in sorted(os.listdir("/sys/class/net")):
            if name == "lo":
                continue
            try:
                val = int(read(f"/sys/class/net/{name}/statistics/rx_bytes", 64) or 0)
            except ValueError:
                val = 0
            if val > best_val:
                best, best_val = name, val
        return best or "—"

    def _khz(self, path):
        v = read(path, 32).strip()
        try:
            return int(v) / 1_000_000.0
        except ValueError:
            return 0.0

    def _base_ghz(self):
        return (self._khz("/sys/devices/system/cpu/cpu0/cpufreq/base_frequency")
                or self._khz("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_min_freq"))

    def _max_ghz(self):
        return self._khz("/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq")

    # ---- GPU -------------------------------------------------------------
    def _find_gpu(self):
        """Cari GPU dari /sys/class/drm/card*/device (vendor:device)."""
        best = (None, None)
        for path in sorted(glob_paths("/sys/class/drm/card[0-9]*")):
            name = os.path.basename(path)
            if "-" in name:          # card0-DP-1 (konektor), bukan kartu
                continue
            dev = os.path.join(path, "device")
            if not os.path.isdir(dev):
                continue
            vendor = read(os.path.join(dev, "vendor"), 16).strip()
            device = read(os.path.join(dev, "device"), 16).strip()
            if not vendor:
                continue
            label = self._gpu_label(vendor, device)
            # utamakan GPU Intel/NVIDIA/AMD diskrit kalau ada lebih dari satu
            if best[0] is None or vendor not in ("0x8086",):
                best = (label, f"{vendor}:{device}")
        return best

    def _gpu_label(self, vendor, device):
        names = {
            "0x8086": "Intel",
            "0x10de": "NVIDIA",
            "0x1002": "AMD",
            "0x1022": "AMD",
            "0x1af4": "Virtio",
            "0x1234": "QEMU",
        }
        base = names.get(vendor, vendor)
        # nama model dari pci.ids kalau tersedia (tanpa dependency tambahan)
        for ids in ("/usr/share/hwdata/pci.ids", "/usr/share/misc/pci.ids"):
            if not os.path.exists(ids):
                continue
            try:
                with open(ids, "r", errors="replace") as fh:
                    cur_vendor = False
                    for line in fh:
                        if line.startswith("#") or not line.strip():
                            continue
                        if not line.startswith("\t"):
                            cur_vendor = line.split()[0].lower() == vendor[2:].lower()
                        elif cur_vendor and line.startswith("\t") and not line.startswith("\t\t"):
                            parts = line.strip().split(None, 1)
                            if parts and parts[0].lower() == device[2:].lower() and len(parts) > 1:
                                return f"{base} {parts[1].strip()}"
            except OSError:
                pass
            break
        return base

    def _gpu_engine_paths(self):
        """Lokasi engine busyness. Urutan: i915 (card/engine), drm/device, amdgpu."""
        out = []
        for pat in ("/sys/class/drm/card[0-9]*/engine/*",
                    "/sys/class/drm/card[0-9]*/device/drm/card[0-9]*/engine/*",
                    "/sys/class/drm/card[0-9]*/device/gpu_busy_percent"):
            out.extend(sorted(glob_paths(pat)))
        return out

    def _gpu_rc6_path(self):
        for path in sorted(glob_paths("/sys/class/drm/card[0-9]*/gt_act_freq_mhz")):
            return None
        for path in sorted(glob_paths("/sys/class/drm/card[0-9]*/power/rc6_residency_ms")):
            return path
        return None

    def _gpu_freq_paths(self):
        cands = []
        for pat in ("/sys/class/drm/card[0-9]*/gt_cur_freq_mhz",
                    "/sys/class/drm/card[0-9]*/gt_act_freq_mhz",
                    "/sys/class/drm/card[0-9]*/device/gt_cur_freq_mhz",
                    "/sys/class/drm/card[0-9]*/device/tile*/gt*/freq*/cur_freq",
                    "/sys/class/drm/card[0-9]*/device/pp_dpm_sclk",
                    "/sys/class/drm/card[0-9]*/device/hwmon/hwmon*/freq1_input"):
            cands.extend(sorted(glob_paths(pat)))
        return cands

    def _gpu_vram(self):
        for pat in ("/sys/class/drm/card[0-9]*/device/mem_info_vram_total",
                    "/sys/class/drm/card[0-9]*/device/mem_info_gtt_total"):
            for path in sorted(glob_paths(pat)):
                try:
                    return int(read(path, 32).strip() or 0)
                except ValueError:
                    continue
        return 0

    def _gpu_freq_now(self):
        for path in self.gpu_freq_paths:
            raw = read(path, 64).strip()
            if not raw:
                continue
            if path.endswith("pp_dpm_sclk"):
                # pp_dpm_sclk: baris aktif ditandai tanda bintang
                for line in raw.splitlines():
                    if line.strip().endswith("*"):
                        m = re.search(r"(\d+)\s*Mhz", line, re.I)
                        if m:
                            return float(m.group(1))
                continue
            try:
                v = float(raw)
            except ValueError:
                continue
            return v / 1_000_000.0 if v > 100_000 else v      # Hz -> MHz
        return 0.0

    def sample_self(self):
        """Ukur konsumsi KabaTask sendiri: RSS (byte) + CPU (% dari satu core)."""
        raw = read("/proc/self/stat", 4096)
        if raw:
            end = raw.rfind(")")
            f = raw[end + 2:].split()
            if len(f) > 21:
                try:
                    ticks = int(f[11]) + int(f[12])
                    self.self_rss = int(f[21]) * PAGE
                    now = time.time()
                    if self._self_prev:
                        dt = now - self._self_prev[0]
                        if dt > 0:
                            self.self_cpu = cpu_pct(
                                ticks - self._self_prev[1], dt, os.cpu_count() or 1)
                    self._self_prev = (now, ticks)
                except (ValueError, IndexError):
                    pass

    def _sample_gpu(self, now):
        """Hitung utilisasi GPU. Sumber dicoba berurutan, yang termurah dulu."""
        # 1) engine busy dari /sys/class/drm (akurat, murah)
        for path in self.gpu_engine_paths:
            raw = read(path, 32).strip()
            prev = self._gpu_prev.get(path)
            try:
                val = int(raw)
            except ValueError:
                continue
            self._gpu_prev[path] = val
            if prev is not None and now > self._gpu_prev_ts:
                dt = now - self._gpu_prev_ts
                pct = (val - prev) / (dt * 1e9) * 100.0
                if pct >= 0:
                    self.gpu_util = max(0.0, min(100.0, pct))
                    self.gpu_engine_name = os.path.basename(path)
                    self.gpu_source = "sysfs-engine"
                    break
        self._gpu_prev_ts = now

        # 2) RC6 residency (persentase waktu GPU tidak idle) — cukup akurat
        if not self.gpu_source and self.gpu_rc6_path:
            try:
                val = int(read(self.gpu_rc6_path, 32).strip())
            except ValueError:
                val = None
            if val is not None and self._gpu_rc6_prev is not None:
                dt = now - self._gpu_rc6_prev[0]
                dv = val - self._gpu_rc6_prev[1]
                if dt > 0 and dv >= 0:
                    idle = min(100.0, dv / (dt * 1000.0) * 100.0)
                    self.gpu_util = max(0.0, 100.0 - idle)
                    self.gpu_source = "rc6 (perkiraan)"
            if val is not None:
                self._gpu_rc6_prev = (now, val)

        # 3) fdinfo semua proses — mahal, dibatasi tiap N detik
        if not self.gpu_source and self._gpu_slow:
            if now - self._gpu_slow_ts >= float(os.environ.get("PH_GPU_EVERY_S", "5")):
                self._gpu_slow_ts = now
                self._gpu_slow_val = self._scan_gpu_fdinfo(now)
                if self._gpu_slow_val:
                    self.gpu_source = "fdinfo (perkiraan)"

        # freq
        f = self._gpu_freq_now()
        if f:
            self.gpu_freq_mhz = f
        # VRAM terpakai dari fdinfo sudah dihitung di _scan_gpu_fdinfo
        self.hist_gpu.append(self.gpu_util)
        if len(self.hist_gpu) > HIST:
            del self.hist_gpu[:-HIST]

    def _scan_gpu_fdinfo(self, now):
        """Fallback: baca drm-engine dari fdinfo semua proses. Kembalikan total %."""
        total_ns = 0
        seen = {}
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            fdinfo = f"/proc/{entry}/fdinfo"
            try:
                names = os.listdir(fdinfo)
            except OSError:
                continue
            for nm in names:
                try:
                    data = read(os.path.join(fdinfo, nm), 8192)
                except OSError:
                    continue
                if "drm-engine-" not in data:
                    continue
                key = (entry, nm)
                busy = 0
                for line in data.splitlines():
                    if line.startswith("drm-engine-"):
                        try:
                            busy = max(busy, int(line.split(":")[1].split()[0]))
                        except (IndexError, ValueError):
                            continue
                seen[key] = busy
        total = 0
        for key, val in seen.items():
            prev = self._gpu_prev.get(key)
            if prev is not None and now > self._gpu_prev_ts:
                d = max(0, val - prev)
                total += d
        self._gpu_prev = seen
        self._gpu_prev_ts = now
        if total <= 0:
            return 0.0
        return min(100.0, total / (float(os.environ.get("PH_GPU_EVERY_S", "5")) * 1e9) * 100.0)

    def _caches(self):
        out = {}
        for idx in sorted(os.listdir("/sys/devices/system/cpu/cpu0/cache") or []):
            if not idx.startswith("index"):
                continue
            base = f"/sys/devices/system/cpu/cpu0/cache/{idx}/"
            lvl = read(base + "level", 8).strip()
            size = read(base + "size", 16).strip()
            if lvl and size:
                out.setdefault(f"L{lvl}", size)
        return out

    def _cur_ghz(self):
        vals = []
        for i in range(self.ncpu):
            v = self._khz(f"/sys/devices/system/cpu/cpu{i}/cpufreq/scaling_cur_freq")
            if v:
                vals.append(v)
        return sum(vals) / len(vals) if vals else 0.0

    # ---- user -------------------------------------------------------------
    def user_name(self, uid: int) -> str:
        name = self.user_cache.get(uid)
        if name is None:
            try:
                name = pwd.getpwuid(uid).pw_name
            except (KeyError, OSError):
                name = str(uid)
            self.user_cache[uid] = name
        return name

    # ---- system sample ----------------------------------------------------
    def sample_system(self):
        now = time.time()
        stat = read("/proc/stat")
        # total cpu
        for line in stat.splitlines():
            if line.startswith("cpu "):
                v = [int(x) for x in line.split()[1:8]]
                idle = v[3] + v[4]
                total = sum(v)
                if self._prev_cpu:
                    dt = total - self._prev_cpu[0]
                    di = idle - self._prev_cpu[1]
                    if dt > 0:
                        self.cpu_util = max(0.0, min(100.0, (1 - di / dt) * 100))
                self._prev_cpu = (total, idle)
                break
        # per core
        cores = []
        for line in stat.splitlines():
            if len(line) > 3 and line.startswith("cpu") and line[3].isdigit():
                v = [int(x) for x in line.split()[1:8]]
                cores.append((sum(v), v[3] + v[4]))
        if len(cores) == len(self._prev_cores) and cores:
            self.per_core = [
                max(0.0, min(100.0, (1 - (c[1] - p[1]) / (c[0] - p[0])) * 100))
                if c[0] - p[0] > 0 else 0.0
                for c, p in zip(cores, self._prev_cores)
            ]
        else:
            self.per_core = [0.0] * len(cores)
        self._prev_cores = cores
        # memory
        mi = {}
        for line in read("/proc/meminfo").splitlines():
            k, _s, v = line.partition(":")
            try:
                mi[k] = int(v.split()[0]) * 1024
            except (ValueError, IndexError):
                pass
        self.total_mem = mi.get("MemTotal", 1)
        avail = mi.get("MemAvailable", mi.get("MemFree", 0))
        used = self.total_mem - avail
        self.mem = {
            "total": self.total_mem, "used": used, "avail": avail,
            "free": mi.get("MemFree", 0), "cached": mi.get("Cached", 0),
            "pct": used / self.total_mem * 100 if self.total_mem else 0.0,
        }
        st, sf = mi.get("SwapTotal", 0), mi.get("SwapFree", 0)
        self.swap = {"total": st, "used": st - sf,
                     "pct": ((st - sf) / st * 100) if st else 0.0}
        # load + uptime (FIX: dulu diambil dari field ke-4 /proc/loadavg)
        try:
            la = read("/proc/loadavg").split()
            self.load = (float(la[0]), float(la[1]), float(la[2]))
        except (ValueError, IndexError):
            pass
        try:
            self.uptime = float(read("/proc/uptime", 64).split()[0])
        except (ValueError, IndexError):
            self.uptime = 0.0
        # disk
        rd = wr = 0
        for line in read("/proc/diskstats").splitlines():
            f = line.split()
            if len(f) < 10:
                continue
            if re.match(r"^(sd[a-z]+|nvme\d+n\d+|mmcblk\d+|vd[a-z]+)$", f[2]):
                try:
                    rd += int(f[5]) * 512
                    wr += int(f[9]) * 512
                except (ValueError, IndexError):
                    pass
        if self.disk_prev and now > self.disk_prev[0]:
            dt = now - self.disk_prev[0]
            self.disk_rate = (max(0, rd - self.disk_prev[1]) / dt,
                              max(0, wr - self.disk_prev[2]) / dt)
        self.disk_prev = (now, rd, wr)
        # net
        rx = tx = 0
        if self.net_iface != "—":
            base = f"/sys/class/net/{self.net_iface}/statistics/"
            try:
                rx = int(read(base + "rx_bytes", 64) or 0)
                tx = int(read(base + "tx_bytes", 64) or 0)
            except ValueError:
                pass
        if self.net_prev and now > self.net_prev[0]:
            dt = now - self.net_prev[0]
            self.net_rate = (max(0, rx - self.net_prev[1]) / dt,
                             max(0, tx - self.net_prev[2]) / dt)
        self.net_prev = (now, rx, tx)
        # freq
        g = self._cur_ghz()
        if g:
            self.speed_ghz = g
        # history
        self.hist["cpu"].append(self.cpu_util)
        self.hist["mem"].append(self.mem["pct"])
        self.hist["disk_r"].append(self.disk_rate[0])
        self.hist["disk_w"].append(self.disk_rate[1])
        self.hist["rx"].append(self.net_rate[1])
        self.hist["tx"].append(self.net_rate[0])
        for k in self.hist:
            if len(self.hist[k]) > HIST:
                del self.hist[k][:-HIST]
        try:
            self._sample_gpu(now)
        except Exception:      # GPU tidak boleh mematikan aplikasi
            self.gpu_util = 0.0

    # ---- process sample ---------------------------------------------------
    def sample_pss(self, procs: list[Proc], now: float) -> None:
        """Perbarui pss tiap proses secara bergiliran.

        Membaca smaps_rollup ~8x lebih mahal daripada statm, jadi tidak mungkin
        untuk semua proses setiap detik. Di sini pembacaan dirotasi dengan
        anggaran waktu tetap (~8 ms per tick = di bawah 1 % CPU) dan nilai sah
        selama PSS_TTL detik. Hasilnya: PSS semua proses diperbarui bergiliran
        dalam beberapa detik, sementara biaya tiap tick tetap kecil.

        Proses yang tidak boleh dibaca (milik user lain) dicatat sebagai 0 dan
        hanya dicoba ulang tiap PSS_TTL_GAGAL detik, supaya tidak membuang
        syscall berulang kali.
        """
        if not procs:
            return
        batas = time.perf_counter() + self.pss_anggaran_ms / 1000.0

        # buang catatan PID yang sudah mati
        hidup = {p.pid for p in procs}
        for pid in [k for k in self._pss if k not in hidup]:
            del self._pss[pid]

        n = len(procs)
        mulai = self._pss_idx % n
        dicoba = 0
        for off in range(n):
            i = (mulai + off) % n
            p = procs[i]
            dicoba = off + 1
            catat = self._pss.get(p.pid)
            if catat and catat[1] == p.start:
                batas_umur = self.pss_ttl if catat[2] else self.pss_ttl_gagal
                if (now - catat[0]) < batas_umur:
                    p.pss = catat[2]
                    continue
            p.pss = read_pss(p.pid)
            self._pss[p.pid] = (now, p.start, p.pss)
            if time.perf_counter() > batas:
                break
        # maju satu putaran penuh: putaran berikutnya mulai dari titik ini,
        # bukan mengulang dari awal (dulu macet di indeks 0)
        self._pss_idx = (mulai + dicoba) % n

        # sisa proses memakai nilai terakhir yang diketahui (bisa 0 = belum ada)
        for p in procs:
            if not p.pss:
                catat = self._pss.get(p.pid)
                if catat and catat[1] == p.start:
                    p.pss = catat[2]

    def pss_coverage(self) -> tuple[int, int]:
        """(jumlah proses yang punya PSS, jumlah proses yang belum pernah dicoba)."""
        punya = sum(1 for p in self.procs if p.pss)
        return punya, len(self.procs)

    def sample_processes(self):
        now = time.time()
        dt = max(1e-3, now - self.prev_ts) if self.prev_ts else 0.0
        cur = {}
        procs = []
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            pid = int(entry)
            raw = read(f"/proc/{pid}/stat", 4096)
            if not raw:
                continue
            end = raw.rfind(")")
            start = raw.find("(")
            if end < 0 or start < 0:
                continue
            name = raw[start + 1:end]
            f = raw[end + 2:].split()
            if len(f) < 22:
                continue
            try:
                p = Proc()
                p.pid = pid
                p.name = name
                p.state = f[0]
                p.ppid = int(f[1])
                p.utime = int(f[11])
                p.stime = int(f[12])
                p.nice = int(f[16])
                p.threads = int(f[17])
                p.start = int(f[19])
                p.vsz = int(f[20])
                p.rss = int(f[21]) * PAGE
            except (ValueError, IndexError):
                continue
            ticks = p.utime + p.stime
            cpu = 0.0
            old = self.prev.get(pid)
            if old and old[0] == p.start and dt > 0:
                cpu = cpu_pct(ticks - old[1], dt, self.ncpu)
            cur[pid] = (p.start, ticks)
            p.cpu = cpu
            p.mem_pct = (p.rss / self.total_mem * 100) if self.total_mem else 0.0
            p.app = name
            procs.append(p)
        self.prev = cur
        self.prev_ts = now
        self._fill_meta(procs, now)
        self.sample_pss(procs, now)
        procs.sort(key=lambda x: -x.cpu)
        self.procs = procs

    def _fill_meta(self, procs, now):
        refresh = (now - self._meta_ts) > 15
        if refresh:
            self._meta_ts = now
        my_uid_name = self.user_name(MY_UID)
        for p in procs:
            m = self.prev_meta.get(p.pid)
            if m and m[0] == p.start and not refresh:
                p.user, p.cmdline, p.app = m[1], m[2], m[3]
            else:
                try:
                    uid = os.stat(f"/proc/{p.pid}").st_uid
                except OSError:
                    uid = 0
                p.user = self.user_name(uid)
                p.cmdline = read(f"/proc/{p.pid}/cmdline", 4096).replace("\x00", " ").strip()[:300]
                try:
                    exe = os.path.basename(os.readlink(f"/proc/{p.pid}/exe"))
                except OSError:
                    exe = ""
                if p.pid == MY_PID:
                    # jangan tampil sebagai "python3.12" — ini KabaTask sendiri
                    p.app = t("self_label", app=APP_NAME)
                else:
                    p.app = exe or p.name
                self.prev_meta[p.pid] = (p.start, p.user, p.cmdline, p.app)
            p.category = self._category(p, my_uid_name)
        if len(self.prev_meta) > len(procs) * 2:
            keep = {p.pid for p in procs}
            self.prev_meta = {k: v for k, v in self.prev_meta.items() if k in keep}

    def _category(self, p: Proc, my_name: str) -> str:
        if p.pid == MY_PID:
            return "self"
        if p.user != my_name:
            return "system"
        base = p.app.lower()
        if base in SYSTEM_NAMES or base.startswith(("kworker", "ksoftirq", "kthread", "rcu")):
            return "system"
        if base in ("sh", "bash", "dash", "zsh", "python3", "python", "node", "perl") \
                or base.endswith(("-daemon", "-service", "-server", "-agent", "-helper")):
            return "background"
        return "app"


# ------------------------------------------------------------------ widgets
class Chart(tk.Canvas):
    """Grafik isi (area) ala Task Manager dengan grid + label sumbu."""

    def __init__(self, master, height=200, y_max=100.0, unit="%", color=ACCENT,
                 labels=True, **kw):
        super().__init__(master, height=height, bg=BG, highlightthickness=0, **kw)
        self.y_max = y_max
        self.unit = unit
        self.color = color
        self.labels = labels
        self.series: list[float] = []
        self.fixed_max = y_max is not None
        self.bind("<Configure>", lambda e: self.redraw())

    def set_data(self, series, y_max=None):
        self.series = list(series)[-HIST:]
        if y_max is not None:
            self.y_max = y_max
            self.fixed_max = True
        elif not self.fixed_max:
            self.y_max = max(1.0, max(self.series or [1.0]) * 1.25)
        self.redraw()

    def redraw(self):
        w, h = self.winfo_width(), self.winfo_height()
        if w <= 4 or h <= 4:
            return
        self.delete("all")
        if self.labels:
            # grafik besar: grid penuh + label sumbu
            pad_t, pad_b = 6, 14
            pad_l = 38          # gutter kiri untuk label sumbu Y
            gw = w - pad_l
            gh = h - pad_b
            for i in range(5):
                y = pad_t + (gh - pad_t) * i / 4
                self.create_line(pad_l, y, w, y, fill=GRID)
                val = self.y_max * (1 - i / 4)
                text = f"{val:.0f}%" if self.unit == "%" else fmt_rate(val)
                self.create_text(pad_l - 5, y, text=text, anchor="e",
                                 fill=FG_FAINT, font=("DejaVu Sans", 7))
            for i in range(11):
                x = pad_l + gw * i / 10
                self.create_line(x, pad_t, x, gh, fill=GRID)
            self.create_text(pad_l, h - 3, text=t("chart_seconds", n=HIST), anchor="sw",
                             fill=FG_FAINT, font=("DejaVu Sans", 7))
            self.create_text(w - 3, h - 3, text="0", anchor="se", fill=FG_FAINT,
                             font=("DejaVu Sans", 7))
        else:
            # kartu kecil: tanpa angka sama sekali (dulu numpuk & tidak terbaca)
            pad_t, pad_b = 3, 3
            gh = h - pad_b
            for i in (1, 2):
                y = pad_t + (gh - pad_t) * i / 3
                self.create_line(0, y, w, y, fill="#333333")
        if not self.series:
            return
        n = len(self.series)
        x0 = 38 if self.labels else 0
        span = max(1, w - x0)
        step = span / max(1, n - 1)
        pts = []
        for i, v in enumerate(self.series):
            r = 0.0 if self.y_max <= 0 else max(0.0, min(1.0, v / self.y_max))
            pts.append((x0 + i * step, gh - r * (gh - pad_t - 1)))
        flat = [c for pt in pts for c in pt]
        self.create_polygon(*flat, pts[-1][0], gh, pts[0][0], gh,
                            fill=self.color, outline="")
        self.create_line(*flat, fill=self.color, width=1)


class Sidebar(tk.Frame):
    ITEMS = [("processes", "nav_processes", "▤"), ("performance", "nav_performance", "◲")]

    def __init__(self, master, on_select, on_about=None, on_lang=None):
        super().__init__(master, bg=PANEL, width=180)
        self.on_about = on_about or (lambda: None)
        self.on_lang = on_lang or (lambda _c: None)
        self.pack_propagate(False)
        self.on_select = on_select
        self.active = "processes"
        self.buttons = {}

        head = tk.Frame(self, bg=PANEL, height=44)
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Label(head, text="☰", bg=PANEL, fg=FG, font=("DejaVu Sans", 13)).pack(
            side="left", padx=(12, 8))
        tk.Label(head, text=APP_NAME, bg=PANEL, fg=FG,
                 font=("DejaVu Sans", 10, "bold")).pack(side="left")

        for key, label, icon in self.ITEMS:
            row = tk.Frame(self, bg=PANEL, cursor="hand2")
            row.pack(fill="x", padx=6, pady=1)
            bar = tk.Frame(row, bg=PANEL, width=3)
            bar.pack(side="left", fill="y")
            inner = tk.Frame(row, bg=PANEL)
            inner.pack(side="left", fill="x", expand=True, pady=7)
            ic = tk.Label(inner, text=icon, bg=PANEL, fg=FG_DIM, font=("DejaVu Sans", 11))
            ic.pack(side="left", padx=(12, 10))
            tx = tk.Label(inner, text=t(label), bg=PANEL, fg=FG_DIM,
                          font=("DejaVu Sans", 10))
            tx.pack(side="left")
            self.buttons[key] = (row, inner, ic, tx, bar)
            for w in (row, inner, ic, tx):
                w.bind("<Button-1>", lambda _e, k=key: self.select(k))

        self.version_lbl = tk.Label(self, text=f"v{VERSION} · {CREDITS_DEV}",
                                    bg=PANEL, fg=FG_FAINT,
                                    font=("DejaVu Sans", 8), anchor="w")
        self.version_lbl.pack(side="bottom", fill="x", padx=14, pady=(0, 8))

        self.about_lbl = tk.Label(self, text=f"\u24d8  {t('about')}", bg=PANEL, fg=FG_DIM,
                                  anchor="w", font=("DejaVu Sans", 9), cursor="hand2")
        self.about_lbl.pack(side="bottom", fill="x", padx=14, pady=(2, 4))
        self.about_lbl.bind("<Button-1>", lambda _e: self.on_about())
        self.about_lbl.bind("<Enter>", lambda _e: self.about_lbl.config(fg=ACCENT))
        self.about_lbl.bind("<Leave>", lambda _e: self.about_lbl.config(fg=FG_DIM))

        # --- pemilih bahasa (ID / EN)
        self.lang_row = tk.Frame(self, bg=PANEL)
        self.lang_row.pack(side="bottom", fill="x", padx=12, pady=(2, 4))
        self.lang_head = tk.Label(self.lang_row, text=t("language"), bg=PANEL,
                                  fg=FG_FAINT, font=("DejaVu Sans", 8), anchor="w")
        self.lang_head.pack(anchor="w", padx=2)
        btns = tk.Frame(self.lang_row, bg=PANEL)
        btns.pack(fill="x", pady=(1, 0))
        self.lang_btns = {}
        for code in LANGS:
            active = current_lang() == code
            b = tk.Label(btns, text=LANG_FLAG[code], bg=CARD if active else PANEL,
                         fg=ACCENT if active else FG_DIM,
                         font=("DejaVu Sans", 8, "bold" if active else "normal"),
                         padx=9, pady=2, cursor="hand2")
            b.pack(side="left", padx=(0, 4))
            b.bind("<Button-1>", lambda _e, c=code: self.on_lang(c))
            self.lang_btns[code] = b
        self.select("processes", notify=False)

    def retranslate(self):
        """Perbarui teks sidebar setelah bahasa diganti."""
        for key, (_r, _inner, _ic, tx, _bar) in self.buttons.items():
            tx.config(text=t(self.ITEMS[[i for i, it in enumerate(self.ITEMS)
                                         if it[0] == key][0]][1]))
        self.about_lbl.config(text=f"\u24d8  {t('about')}")
        self.lang_head.config(text=t("language"))
        self._paint_lang_buttons()

    def _paint_lang_buttons(self):
        for code, b in self.lang_btns.items():
            active = current_lang() == code
            b.config(bg=CARD if active else PANEL,
                     fg=ACCENT if active else FG_DIM,
                     font=("DejaVu Sans", 8, "bold" if active else "normal"))

    def select(self, key, notify=True):
        self.active = key
        for k, (_r, inner, ic, tx, bar) in self.buttons.items():
            on = k == key
            bg = CARD if on else PANEL
            for w in (inner, ic, tx):
                w.config(bg=bg)
            self.buttons[k][0].config(bg=PANEL)
            ic.config(fg=ACCENT if on else FG_DIM)
            tx.config(fg=FG if on else FG_DIM,
                      font=("DejaVu Sans", 10, "bold" if on else "normal"))
            bar.config(bg=ACCENT if on else PANEL)
        if notify:
            self.on_select(key)


# ------------------------------------------------------------------ process list
class ProcessTable(tk.Frame):
    COLUMNS = [
        ("name", "col_name", 240, "w", 1),
        ("pid", "col_pid", 70, "e", 0),
        ("user", "col_user", 100, "w", 0),
        ("status", "col_status", 100, "w", 0),
        ("cpu", "col_cpu", 65, "e", 0),
        ("mem", "col_memory", 115, "e", 0),
        ("threads", "col_threads", 70, "e", 0),
    ]

    def retranslate(self):
        for key, title, *_rest in self.COLUMNS:
            self.tree.heading(key, text=t(title))

    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.sort_key = "cpu"
        self.sort_desc = True
        self.expanded = set()
        self.items = {}
        self._vals = {}
        self._rows_written = 0
        self._rows_total = 0
        self.rows = []
        self.depth = {}
        self._syncing = False
        self._build()

    def _build(self):
        # PENTING: ttk.Treeview TIDAK menerima opsi warna sebagai argumen widget
        # (TclError: unknown option "-background"). Warna wajib lewat ttk.Style.
        # Semua panggilan style dibungkus try/except agar tetap jalan di theme apa pun.
        style = ttk.Style()
        for theme in ("clam", "default"):
            try:
                style.theme_use(theme)
                break
            except tk.TclError:
                continue
        try:
            style.configure("Nano.Treeview", background=LIST, fieldbackground=LIST,
                            foreground=FG, rowheight=21, borderwidth=0,
                            font=("DejaVu Sans", 9))
            style.configure("Nano.Treeview.Heading", background=BG, foreground=FG_DIM,
                            relief="flat", borderwidth=0, font=("DejaVu Sans", 9))
            style.map("Nano.Treeview", background=[("selected", SEL)],
                      foreground=[("selected", "#ffffff")])
            style.map("Nano.Treeview.Heading", background=[("active", CARD)])
        except tk.TclError:
            pass

        self.tree = ttk.Treeview(self, columns=[c[0] for c in self.COLUMNS],
                                 show="headings", style="Nano.Treeview",
                                 selectmode="browse")
        # FIX: semua kolom fixed, hanya Name yang stretch -> Name mengisi sisa lebar
        for key, title, width, anchor, stretch in self.COLUMNS:
            self.tree.heading(key, text=t(title), command=lambda k=key: self.sort_by(k))
            self.tree.column(key, width=width, minwidth=width, anchor=anchor,
                             stretch=bool(stretch))
        self.tree.tag_configure("header", font=("DejaVu Sans", 9, "bold"),
                                foreground=ACCENT)
        self.tree.tag_configure("group", font=("DejaVu Sans", 9, "bold"), foreground=FG)
        self.tree.tag_configure("system", foreground=FG_FAINT)
        self.tree.tag_configure("self", foreground=ACCENT)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", self._on_double)
        self.tree.bind("<Button-3>", self._on_menu)
        self.tree.bind("<Return>", lambda _e: self.app.end_selected())

    # ---- sorting ---------------------------------------------------------
    def sort_by(self, key):
        if self.sort_key == key:
            self.sort_desc = not self.sort_desc
        else:
            self.sort_key = key
            self.sort_desc = key not in ("name", "user", "status")
        self.app.request_refresh(force=True)

    def _row_key(self, p: Proc):
        if self.sort_key == "name":
            return (p.app or "").lower()
        if self.sort_key == "user":
            return p.user
        if self.sort_key == "status":
            return state_label(p.state)
        return getattr(p, self.sort_key, 0) or 0

    def _group_key(self, kv):
        key, plist = kv
        if self.sort_key == "name":
            return (key[0] or "").lower()
        if self.sort_key == "cpu":
            return max((p.cpu for p in plist), default=0.0)
        if self.sort_key == "user":
            return plist[0].user
        if self.sort_key == "status":
            return max((p.name for p in plist), default="")
        return sum(getattr(p, self.sort_key, 0) or 0 for p in plist)

    # ---- render ----------------------------------------------------------
    def render(self, procs: list[Proc], search: str, show_system: bool):
        # baris yang benar-benar ditulis ulang disimpan di self._rows_written
        if search:
            q = search.lower()
            procs = [p for p in procs if q in p.app.lower() or q in p.cmdline.lower()
                     or q in p.user.lower() or q in str(p.pid)]
        groups: dict[tuple, list[Proc]] = {}
        for p in procs:
            groups.setdefault((p.app, p.category), []).append(p)

        rows = []
        for cat, label in (("self", "group_self"), ("app", "group_apps"),
                           ("background", "group_background"),
                           ("system", "group_system")):
            if cat == "system" and not show_system:
                continue
            section = [(k, v) for k, v in groups.items() if k[1] == cat]
            if not section:
                continue
            total = sum(len(v) for _k, v in section)
            # Total memakai PSS: halaman bersama tidak dihitung berkali-kali.
            # Kalau PSS belum terbaca (0), pakai RSS sebagai gantinya.
            tmem = sum((p.pss or p.rss) for _k, v in section for p in v)
            tproc = sum(len(v) for _k, v in section)
            cpu = sum(p.cpu for _k, v in section for p in v)
            rows.append(("header", label, total, cpu, tmem))
            section.sort(key=self._group_key, reverse=self.sort_desc)
            for key, plist in section:
                plist.sort(key=self._row_key, reverse=self.sort_desc)
                rows.append(("group", key, cat, plist))
                if key in self.expanded:
                    for p in plist:
                        rows.append(("proc", key, p, None))
        self.rows = rows
        self._sync(rows)

    def _sync(self, rows):
        self._syncing = True
        try:
            self._sync_inner(rows)
        finally:
            self._syncing = False

    def _sync_inner(self, rows):
        tree = self.tree
        want = []
        depth = {}
        for i, r in enumerate(rows):
            if r[0] == "header":
                label, total, cpu, mem = r[1], r[2], r[3], r[4]
                vals = (f"▾ {t(label)}", "", "", "",
                        f"{cpu:.0f}%", fmt_bytes(mem), "")
                want.append((f"h:{label}", ("header",), vals))
                depth[f"h:{label}"] = 0
            elif r[0] == "group":
                key, cat, plist = r[1], r[2], r[3]
                gid = f"g:{key[0]}:{cat}"
                cpu = sum(p.cpu for p in plist)
                mem = sum((p.pss or p.rss) for p in plist)
                arrow = "▾" if key in self.expanded else "▸"
                vals = (f"    {arrow} {key[0]}",
                        "", "", "", f"{cpu:.1f}%", fmt_bytes(mem), "")
                tags = ("group", "system") if cat == "system" else \
                    ("group", "self") if cat == "self" else ("group",)
                want.append((gid, tags, vals))
                depth[gid] = 1
            else:
                p = r[2]
                vals = (f"          {p.app}", str(p.pid), p.user,
                        state_label(p.state), f"{p.cpu:.1f}%",
                        f"{fmt_bytes(p.rss)} ({p.mem_pct:.0f}%)", str(p.threads))
                tags = ("system",) if p.category == "system" else \
                    ("self",) if p.category == "self" else ()
                want.append((f"p:{p.pid}", tags, vals))
                depth[f"p:{p.pid}"] = 2
        self.depth = depth
        cache = self._vals

        wanted = {w[0] for w in want}
        for iid in list(self.items):
            if iid not in wanted:
                try:
                    tree.delete(iid)
                except tk.TclError:
                    pass
                del self.items[iid]
        changed = 0
        for iid, tags, vals in want:
            prev = cache.get(iid)
            if iid in self.items:
                # lewati kalau nilai & tag identik -> hemat ribuan panggilan Tcl/detik
                if prev == (tags, vals):
                    continue
                tree.item(iid, values=vals)
                if prev is None or prev[0] != tags:
                    tree.item(iid, tags=tags)
                changed += 1
            else:
                tree.insert("", "end", iid=iid, values=vals, tags=tags)
                self.items[iid] = 1
                changed += 1
            cache[iid] = (tags, vals)
        for iid in [k for k in cache if k not in wanted]:
            cache.pop(iid, None)
        self._rows_written = changed
        self._rows_total = len(want)
        if list(tree.get_children("")) != [w[0] for w in want]:
            for idx, (iid, *_r) in enumerate(want):
                tree.move(iid, "", idx)

    # ---- events ----------------------------------------------------------
    def _toggle(self, iid):
        for r in self.rows:
            if r[0] == "group" and f"g:{r[1][0]}:{r[1][1]}" == iid:
                key = r[1]
                self.expanded.discard(key) if key in self.expanded else self.expanded.add(key)
                self.app.request_refresh(force=True)
                return

    def _on_double(self, _e):
        if self._syncing:
            return
        iid = self.tree.focus()
        if iid.startswith("g:"):
            self._toggle(iid)

    def _on_menu(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        self.tree.selection_set(iid)
        menu = tk.Menu(self, tearoff=0, bg=CARD, fg=FG, activebackground=SEL,
                       activeforeground="#fff", bd=0)
        if iid.startswith("p:"):
            pid = int(iid[2:])
            menu.add_command(label=t("m_end_pid", pid=pid),
                             command=lambda: self.app.end_task(pid))
            menu.add_command(label=t("m_force"),
                             command=lambda: self.app.end_task(pid, True))
            menu.add_separator()
            menu.add_command(label=t("m_copy_pid"), command=lambda: self._copy(str(pid)))
        elif iid.startswith("g:"):
            plist = self._procs_of(iid)
            menu.add_command(
                label=t("m_expand") if self._group_of(iid) not in self.expanded
                else t("m_collapse"),
                command=lambda: self._toggle(iid))
            menu.add_separator()
            menu.add_command(label=t("m_end_all", n=len(plist)),
                             command=lambda: [self.app.end_task(p.pid) for p in plist])
        menu.tk_popup(event.x_root, event.y_root)

    def _group_of(self, iid):
        for r in self.rows:
            if r[0] == "group" and f"g:{r[1][0]}:{r[1][1]}" == iid:
                return r[1]
        return None

    def _procs_of(self, iid):
        for r in self.rows:
            if r[0] == "group" and f"g:{r[1][0]}:{r[1][1]}" == iid:
                return r[3]
        return []

    def _copy(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)

    def selected_pid(self):
        iid = self.tree.focus()
        return int(iid[2:]) if iid.startswith("p:") else None

    def selected_group_procs(self):
        iid = self.tree.focus()
        return self._procs_of(iid) if iid.startswith("g:") else []


# ------------------------------------------------------------------ performance
class Card(tk.Frame):
    """Kartu metrik di kolom kiri halaman Performance (ala WTM)."""

    def __init__(self, master, key, title, mini_color, on_click):
        super().__init__(master, bg=CARD, highlightthickness=1,
                         highlightbackground=BORDER, cursor="hand2")
        self.key = key
        self.on_click = on_click
        self.active = False

        self.mini = Chart(self, height=46, y_max=100, color=mini_color, labels=False)
        self.mini.pack(fill="x", padx=1, pady=1)

        body = tk.Frame(self, bg=CARD)
        body.pack(fill="x", padx=9, pady=(2, 7))
        self.title_lbl = tk.Label(body, text=title, bg=CARD, fg=FG,
                                  font=("DejaVu Sans", 10), anchor="w")
        self.title_lbl.pack(fill="x")
        self.sub_lbl = tk.Label(body, text="—", bg=CARD, fg=FG_DIM,
                                font=("DejaVu Sans", 8), anchor="w", justify="left")
        self.sub_lbl.pack(fill="x")

        for w in (self, body, self.title_lbl, self.sub_lbl, self.mini):
            w.bind("<Button-1>", lambda _e: self.on_click(self.key))

    def set(self, series, sub, **kw):
        self.mini.set_data(series, **kw)
        self.sub_lbl.config(text=sub)

    def set_active(self, on):
        self.active = on
        self.config(highlightbackground=ACCENT if on else BORDER,
                    bg=CARD)
        for w in self.winfo_children():
            w.config(bg=CARD)


class PerformanceView(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.metric = "cpu"
        s = app.sampler

        left = tk.Frame(self, bg=BG, width=215)
        left.pack(side="left", fill="y", padx=(10, 8), pady=8)
        left.pack_propagate(False)
        # area kartu yang bisa di-scroll (kalau layar pendek)
        self._cards_wrap = tk.Frame(left, bg=BG)
        self._cards_wrap.pack(fill="both", expand=True)
        left = self._cards_wrap

        self.cards = {}
        gpu_title = (f"{t('perf_gpu')} · {s.gpu_name}" if s.gpu_name
                     else t("perf_gpu"))
        for key, title, color in (("cpu", t("perf_cpu"), ACCENT),
                                  ("mem", t("perf_memory"), "#8f7fd6"),
                                  ("disk", t("perf_disk"), AMBER),
                                  ("net", f"{t('perf_wifi')} · {s.net_iface}", GREEN),
                                  ("gpu", gpu_title, "#d98cc0")):
            c = Card(left, key, title, color, self.select_metric)
            c.pack(fill="x", pady=(0, 6))
            self.cards[key] = c

        right = tk.Frame(self, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=8)

        head = tk.Frame(right, bg=BG)
        head.pack(fill="x")
        self.big_title = tk.Label(head, text=t("perf_cpu"), bg=BG, fg=FG,
                                  font=("DejaVu Sans", 18, "bold"), anchor="w")
        self.big_title.pack(side="left")
        self.big_right = tk.Label(head, text="", bg=BG, fg=FG,
                                  font=("DejaVu Sans", 9), anchor="e")
        self.big_right.pack(side="right")

        self.sub_caption = tk.Label(right, text=t("cap_utilization"), bg=BG, fg=FG_DIM,
                                    font=("DejaVu Sans", 8), anchor="w")
        self.sub_caption.pack(fill="x", pady=(4, 0))

        self.chart = Chart(right, height=210, y_max=100, color=ACCENT)
        self.chart.pack(fill="both", expand=True, pady=(2, 6))

        # detail: 6 kolom x 2 baris = 12 field (ala WTM)
        self.detail = tk.Frame(right, bg=BG)
        self.detail.pack(fill="x", pady=(2, 0))
        self.fields = []
        for idx in range(12):
            r, c = divmod(idx, 6)
            cell = tk.Frame(self.detail, bg=BG)
            cell.grid(row=r, column=c, sticky="nw", padx=(0, 18), pady=(2, 2))
            key_lbl = tk.Label(cell, text="", bg=BG, fg=FG_DIM,
                               font=("DejaVu Sans", 8), anchor="w")
            key_lbl.grid(row=0, column=0, sticky="w")
            val_lbl = tk.Label(cell, text="", bg=BG, fg=FG,
                               font=("DejaVu Sans", 11), anchor="w")
            val_lbl.grid(row=1, column=0, sticky="w")
            self.fields.append((cell, key_lbl, val_lbl))
        self.select_metric("cpu")

    def retranslate(self, s=None):
        """Perbarui semua teks halaman Performance setelah bahasa diganti."""
        s = s or self.app.sampler
        gpu_title = (f"{t('perf_gpu')} · {s.gpu_name}" if s.gpu_name else t("perf_gpu"))
        names = {"cpu": t("perf_cpu"), "mem": t("perf_memory"),
                 "disk": t("perf_disk"), "net": f"{t('perf_wifi')} · {s.net_iface}",
                 "gpu": gpu_title}
        for key, card in self.cards.items():
            card.title_lbl.config(text=names.get(key, key))
        self.big_title.config(text={
            "cpu": t("perf_cpu"), "mem": t("perf_memory"), "disk": t("perf_disk"),
            "net": t("perf_wifi"), "gpu": t("perf_gpu"),
        }.get(self.metric, self.metric))
        self.update_view(s)

    def select_metric(self, key):
        self.metric = key
        for k, card in self.cards.items():
            card.set_active(k == key)
        titles = {"cpu": t("perf_cpu"), "mem": t("perf_memory"),
                  "disk": t("perf_disk"), "net": t("perf_wifi"),
                  "gpu": t("perf_gpu")}
        self.big_title.config(text=titles.get(key, key))
        self.app.request_refresh(force=True)

    @staticmethod
    def _gpu_driver(sampler):
        """Nama driver GPU aktif (i915 / xe / amdgpu / nvidia)."""
        import glob as _g
        for path in _g.glob("/sys/class/drm/card[0-9]*/device/driver"):
            try:
                return os.path.basename(os.readlink(path))
            except OSError:
                continue
        return ""

    def _fill_details(self, pairs):
        for i, (cell, key_lbl, val_lbl) in enumerate(self.fields):
            if i < len(pairs):
                key_lbl.config(text=pairs[i][0])
                val_lbl.config(text=pairs[i][1])
                cell.grid()
            else:
                cell.grid_remove()

    def update_view(self, s: Sampler):
        # kartu kiri
        self.cards["cpu"].set(s.hist["cpu"], f"{s.cpu_util:.0f}%  {s.speed_ghz:.2f} GHz")
        self.cards["mem"].set(s.hist["mem"],
                              f"{fmt_bytes(s.mem.get('used', 0))} / {fmt_bytes(s.total_mem)}"
                              f"  ({s.mem.get('pct', 0):.0f}%)")
        dmx = max(1.0, max(s.hist["disk_r"] + s.hist["disk_w"] + [1.0]) * 1.2)
        self.cards["disk"].set(s.hist["disk_w"], f"R {fmt_rate(s.disk_rate[0])} · "
                                                 f"W {fmt_rate(s.disk_rate[1])}", y_max=dmx)
        nmx = max(1.0, max(s.hist["rx"] + s.hist["tx"] + [1.0]) * 1.2)
        self.cards["net"].set(s.hist["rx"], f"↓ {fmt_rate(s.net_rate[1])} · "
                                            f"↑ {fmt_rate(s.net_rate[0])}", y_max=nmx)
        if "gpu" in self.cards:
            if s.gpu_name:
                freq = f"  {s.gpu_freq_mhz:.0f} MHz" if s.gpu_freq_mhz else ""
                self.cards["gpu"].set(s.hist_gpu, f"{s.gpu_util:.0f}%{freq}", y_max=100)
            else:
                self.cards["gpu"].set([], t("gpu_none_short"))

        # panel kanan
        if self.metric == "cpu":
            self.big_right.config(text=s.cpu_model)
            self.sub_caption.config(text=t("cap_utilization"))
            self.chart.color = ACCENT
            self.chart.set_data(s.hist["cpu"], y_max=100)
            cores = getattr(s, "per_core", [])
            pairs = [
                (t("f_utilization"), f"{s.cpu_util:.0f}%"),
                (t("f_speed"), f"{s.speed_ghz:.2f} GHz"),
                (t("f_processes"), str(len(s.procs))),
                (t("f_threads"), str(sum(p.threads for p in s.procs))),
                (t("f_uptime"), fmt_uptime(s.uptime)),
                (t("f_base_speed"), f"{s.base_ghz:.2f} GHz" if s.base_ghz else "—"),
                (t("f_cores"), str(s.phys_cores)),
                (t("f_logical"), str(s.ncpu)),
                (t("f_virtualization"),
                 t("enabled") if ({"vmx", "svm"} & s.cpu_flags) else t("disabled")),
                (t("f_l1"), fmt_cache(s.caches.get("L1", ""))),
                (t("f_l2"), fmt_cache(s.caches.get("L2", ""))),
                (t("f_l3"), fmt_cache(s.caches.get("L3", ""))),
            ]
            self._fill_details(pairs)
        elif self.metric == "mem":
            self.big_right.config(text=t("total", v=fmt_bytes(s.total_mem)))
            self.sub_caption.config(text=t("cap_memory"))
            self.chart.color = "#8f7fd6"
            self.chart.set_data(s.hist["mem"], y_max=100)
            self._fill_details([
                (t("f_in_use"),
                 f"{fmt_bytes(s.mem.get('used', 0))}  ({s.mem.get('pct', 0):.0f}%)"),
                (t("f_available"), fmt_bytes(s.mem.get("avail", 0))),
                (t("f_cached"), fmt_bytes(s.mem.get("cached", 0))),
                (t("f_free"), fmt_bytes(s.mem.get("free", 0))),
                (t("f_swap_used"),
                 f"{fmt_bytes(s.swap.get('used', 0))}  ({s.swap.get('pct', 0):.0f}%)"),
                (t("f_swap_total"), fmt_bytes(s.swap.get("total", 0))),
            ])
        elif self.metric == "disk":
            self.big_right.config(text=t("disk_io_all"))
            self.sub_caption.config(text=t("cap_disk"))
            dmx = max(1.0, max(s.hist["disk_r"] + s.hist["disk_w"] + [1.0]) * 1.2)
            self.chart.color = AMBER
            self.chart.fixed_max = False
            self.chart.set_data(s.hist["disk_r"], y_max=dmx)
            self._fill_details([
                (t("f_read"), fmt_rate(s.disk_rate[0])),
                (t("f_write"), fmt_rate(s.disk_rate[1])),
            ])
        elif self.metric == "gpu":
            self.big_right.config(text=s.gpu_name or t("gpu_none"))
            self.sub_caption.config(text=t("cap_utilization"))
            self.chart.color = "#d98cc0"
            self.chart.set_data(s.hist_gpu, y_max=100)
            if not s.gpu_name:
                self._fill_details([(t("perf_gpu"), t("gpu_none_hint"))])
            else:
                vram = fmt_bytes(s.gpu_vram_total) if s.gpu_vram_total else "—"
                pairs = [
                    (t("f_utilization"), f"{s.gpu_util:.0f}%"),
                    (t("f_frequency"),
                     f"{s.gpu_freq_mhz:.0f} MHz" if s.gpu_freq_mhz else "—"),
                    (t("f_source"), s.gpu_source or t("src_waiting")),
                    (t("f_engine"), s.gpu_engine_name or "—"),
                    (t("f_gpu_mem"), vram),
                    (t("f_pci"), s.gpu_pci or "—"),
                    (t("f_driver"), self._gpu_driver(s) or "—"),
                    (t("f_integrated"), t("integrated_val")),
                ]
                self._fill_details(pairs)
        else:
            self.big_right.config(text=t("iface", name=s.net_iface))
            self.sub_caption.config(text=t("cap_net"))
            nmx = max(1.0, max(s.hist["rx"] + s.hist["tx"] + [1.0]) * 1.2)
            self.chart.color = GREEN
            self.chart.fixed_max = False
            self.chart.set_data(s.hist["rx"], y_max=nmx)
            self._fill_details([
                (t("f_receive"), fmt_rate(s.net_rate[1])),
                (t("f_send"), fmt_rate(s.net_rate[0])),
                (t("f_load"), f"{s.load[0]:.2f}  {s.load[1]:.2f}  {s.load[2]:.2f}"),
            ])


# ------------------------------------------------------------------ aplikasi
class NanoApp:
    def __init__(self):
        self.sampler = Sampler()
        self.search = ""
        self.show_system = os.environ.get("PH_HIDE_SYSTEM", "1") != "1"
        self.page = "processes"
        self.paused = False
        self.visible = True
        self.interval = int(os.environ.get("PH_TICK_MS", "1000"))
        self.interval_hidden = int(os.environ.get("PH_TICK_HIDDEN_MS", "5000"))
        # FIX v1.1.1: widget belum lengkap selama _build(); semua refresh ditahan.
        self._ready = False

        self.root = tk.Tk()
        self.root.title(f"{APP_NAME} — {t('app_tagline')}")
        self.root.geometry("1000x640")
        self.root.minsize(760, 430)
        self.root.configure(bg=BG)
        self._icon_refs = []
        self._set_window_icon()
        self._init_style()
        self._build()
        self.sampler.sample_system()
        self.sampler.sample_processes()
        self._ready = True
        self.root.bind("<Unmap>", self._on_unmap)
        self.root.bind("<Map>", self._on_map)
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.root.after(150, self.tick)

    # ---- ikon jendela ----------------------------------------------------
    def _set_window_icon(self):
        """Pasang ikon jendela (taskbar + judul). Tanpa ini ikon tampil putih."""
        images = []
        for size in (128, 64, 48, 32, 256):
            for path in icon_candidates(size):
                if not os.path.exists(path):
                    continue
                try:
                    images.append(tk.PhotoImage(file=path))
                    break
                except tk.TclError:
                    continue
        if not images:
            try:
                images = [draw_fallback_icon(32), draw_fallback_icon(48)]
            except tk.TclError:
                images = []
        self._icon_refs = images            # cegah garbage collection
        if not images:
            return
        try:
            self.root.iconphoto(True, *images)
        except tk.TclError:
            pass
        try:
            self.root.wm_iconname(APP_NAME)
        except (tk.TclError, AttributeError):
            pass
        try:
            self.root.iconname(APP_NAME)
        except (tk.TclError, AttributeError):
            pass

    # ---- style -----------------------------------------------------------
    def _init_style(self):
        try:
            ttk.Style(self.root).configure("Treeview", rowheight=21)
        except tk.TclError:
            pass

    # ---- layout ----------------------------------------------------------
    def _build(self):
        self.sidebar = Sidebar(self.root, self._on_page, self.show_about,
                               self.set_language)
        self.sidebar.pack(side="left", fill="y")

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)

        header = tk.Frame(self.main, bg=BG, height=52)
        header.pack(fill="x", padx=12, pady=(10, 0))
        header.pack_propagate(False)
        self.page_title = tk.Label(header, text=t("nav_processes"), bg=BG, fg=FG,
                                   font=("DejaVu Sans", 13, "bold"))
        self.page_title.pack(side="left")

        actions = tk.Frame(header, bg=BG)
        actions.pack(side="right")
        self.kill_btn = self._btn(actions, t("end_task"), self.end_selected, width=10)
        self.kill_btn.pack(side="right", padx=(6, 0))
        self.pause_btn = self._btn(actions, t("pause"), self.toggle_pause, width=8)
        self.pause_btn.pack(side="right")

        self.toolbar = tk.Frame(self.main, bg=BG)
        self.toolbar.pack(fill="x", padx=12, pady=(6, 6))
        self.search_lbl = tk.Label(self.toolbar, text=t("search"), bg=BG, fg=FG_DIM,
                                   font=("DejaVu Sans", 9))
        self.search_lbl.pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search)
        ent = tk.Entry(self.toolbar, textvariable=self.search_var, bg=CARD, fg=FG,
                       insertbackground=FG, relief="flat", font=("DejaVu Sans", 9),
                       highlightthickness=1, highlightbackground=BORDER,
                       highlightcolor=ACCENT)
        ent.pack(side="left", fill="x", expand=True, padx=8, ipady=3)
        self.sys_var = tk.BooleanVar(value=self.show_system)
        self.sys_chk = tk.Checkbutton(
            self.toolbar, text=t("show_system"), variable=self.sys_var,
            bg=BG, fg=FG_DIM, selectcolor=CARD, activebackground=BG,
            activeforeground=FG, font=("DejaVu Sans", 9), bd=0,
            highlightthickness=0, command=self._on_system)
        self.sys_chk.pack(side="left")

        self.stack = tk.Frame(self.main, bg=BG)
        self.stack.pack(fill="both", expand=True, padx=10, pady=(0, 4))

        self.proc_page = ProcessTable(self.stack, self)
        self.perf_page = PerformanceView(self.stack, self)
        self.proc_page.pack(fill="both", expand=True)

        bottom = tk.Frame(self.main, bg=BG, height=24)
        bottom.pack(fill="x", padx=12, pady=(0, 6))
        bottom.pack_propagate(False)
        self.status = tk.Label(bottom, text=f"● {t('live')}", bg=BG, fg=GREEN,
                               font=("DejaVu Sans", 8))
        self.status.pack(side="left")
        self.summary = tk.Label(bottom, text="", bg=BG, fg=FG_DIM,
                                font=("DejaVu Sans", 8))
        self.summary.pack(side="left", padx=12)
        self.rss_lbl = tk.Label(bottom, text="", bg=BG, fg=FG_FAINT,
                                font=("DejaVu Sans", 8))
        self.rss_lbl.pack(side="right")

    def _btn(self, master, text, cmd, width=10):
        return tk.Button(master, text=text, command=cmd, bg=CARD, fg=FG,
                         activebackground=SEL, activeforeground="#fff",
                         relief="flat", bd=0, width=width, padx=8, pady=5,
                         font=("DejaVu Sans", 9), highlightthickness=0,
                         cursor="hand2")

    # ---- events ----------------------------------------------------------
    def _on_page(self, key):
        self.page = key
        if not self._ready:
            return
        self.page_title.config(
            text=t("nav_performance") if key == "performance" else t("nav_processes"))
        if key == "performance":
            self.proc_page.pack_forget()
            self.perf_page.pack(fill="both", expand=True)
            self.toolbar.pack_forget()
        else:
            self.perf_page.pack_forget()
            self.proc_page.pack(fill="both", expand=True)
            self.toolbar.pack(fill="x", padx=12, pady=(6, 6), before=self.stack)
        self.request_refresh(force=True)

    def _on_search(self, *_a):
        self.search = self.search_var.get()
        self.request_refresh(force=True)

    def _on_system(self):
        self.show_system = self.sys_var.get()
        self.request_refresh(force=True)

    def _on_unmap(self, event):
        if event.widget is self.root:
            self.visible = False

    def _on_map(self, event):
        if event.widget is self.root:
            self.visible = True
            self.request_refresh(force=True)

    def request_refresh(self, force=False):
        if not self._ready:
            return
        if force:
            self._render()

    # ---- aksi ------------------------------------------------------------
    def toggle_pause(self):
        self.paused = not self.paused
        self.pause_btn.config(text=t("resume") if self.paused else t("pause"))
        self.status.config(
            text=f"● {t('paused')}" if self.paused else f"● {t('live')}",
            fg=AMBER if self.paused else GREEN)

    def end_selected(self):
        pid = self.proc_page.selected_pid()
        if pid:
            self.end_task(pid)
            return
        for p in self.proc_page.selected_group_procs():
            self.end_task(p.pid)

    def end_task(self, pid, hard=False):
        if pid <= 1:
            return
        try:
            os.kill(pid, signal.SIGKILL if hard else signal.SIGTERM)
        except OSError:
            pass
        self.request_refresh(force=True)

    # ---- loop ------------------------------------------------------------
    def tick(self):
        try:
            if not self.paused:
                self.sampler.sample_system()
                self.sampler.sample_processes()
                self.sampler.sample_self()
                if self.visible:
                    self._render()
        finally:
            self.root.after(self.interval if self.visible else self.interval_hidden,
                            self.tick)

    def _self_rss(self):
        """RSS proses ini (dari sampler; jatuh ke /proc/self/status bila kosong)."""
        if self.sampler.self_rss:
            return self.sampler.self_rss
        for line in read("/proc/self/status").splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
        return 0

    def _render(self):
        if not self._ready:
            return
        s = self.sampler
        if self.page == "processes":
            self.proc_page.render(s.procs, self.search, self.show_system)
        else:
            self.perf_page.update_view(s)
        self.summary.config(text=t(
            "summary",
            procs=len(s.procs),
            threads=sum(p.threads for p in s.procs),
            cpu=f"{s.cpu_util:.0f}",
            mem=f"{s.mem.get('pct', 0):.0f}",
            up=fmt_uptime(s.uptime),
        ))
        self.rss_lbl.config(
            text=f"RSS {fmt_bytes(self._self_rss())} · CPU {s.self_cpu:.1f}% · "
                 f"{self.interval}ms")

    def set_language(self, code):
        """Ganti bahasa UI secara langsung (tanpa restart) + simpan preferensi."""
        if code not in LANGS or code == current_lang():
            return
        set_lang(code)
        save_prefs(lang=code)
        self.retranslate()

    def retranslate(self):
        self.root.title(f"{APP_NAME} — {t('app_tagline')}")
        self.sidebar.retranslate()
        self.proc_page.retranslate()
        self.perf_page.retranslate()
        self.page_title.config(
            text=t("nav_performance") if self.page == "performance"
            else t("nav_processes"))
        self.kill_btn.config(text=t("end_task"))
        self.pause_btn.config(text=t("resume") if self.paused else t("pause"))
        self.search_lbl.config(text=t("search"))
        self.sys_chk.config(text=t("show_system"))
        self.status.config(
            text=f"● {t('paused')}" if self.paused else f"● {t('live')}",
            fg=AMBER if self.paused else GREEN)
        self.request_refresh(force=True)

    def show_about(self):
        try:
            AboutDialog(self.root)
        except tk.TclError:
            pass

    def run(self):
        self.root.mainloop()




# ------------------------------------------------------------------ dialog About
class AboutDialog(tk.Toplevel):
    """Dialog About: identitas, deskripsi, kredit AI, dan link donasi."""

    def __init__(self, master):
        super().__init__(master)
        self.title(t("about_title", app=APP_NAME))
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(master)
        self._links = []

        wrap = 560
        pad = 20

        # ---- header: ikon + nama
        head = tk.Frame(self, bg=BG)
        head.pack(fill="x", padx=pad, pady=(pad, 6))
        logo = tk.Canvas(head, width=56, height=56, bg=BG, highlightthickness=0)
        logo.pack(side="left", padx=(0, 14))
        logo.create_rectangle(4, 4, 52, 52, outline=ACCENT, width=2)
        for i, (h, col) in enumerate(((18, ACCENT), (28, GREEN), (38, AMBER))):
            logo.create_rectangle(12 + i * 13, 46 - h, 21 + i * 13, 46, fill=col, outline="")

        titles = tk.Frame(head, bg=BG)
        titles.pack(side="left", fill="x", expand=True)
        tk.Label(titles, text=APP_NAME, bg=BG, fg=FG,
                 font=("DejaVu Sans", 16, "bold"), anchor="w").pack(fill="x")
        tk.Label(titles, text=f"{t('version', v=VERSION)}  ·  {t('app_tagline')}",
                 bg=BG, fg=FG_DIM,
                 font=("DejaVu Sans", 9), anchor="w").pack(fill="x")

        # ---- deskripsi
        tk.Label(self, text=t("description"), bg=BG, fg=FG_DIM, justify="left",
                 anchor="w", wraplength=wrap, font=("DejaVu Sans", 9)).pack(
            fill="x", padx=pad, pady=(4, 10))

        # ---- dibuat oleh
        made = tk.Frame(self, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER)
        made.pack(fill="x", padx=pad, pady=(0, 10))
        inner = tk.Frame(made, bg=CARD)
        inner.pack(fill="x", padx=12, pady=10)
        tk.Label(inner, text=t("made_by"), bg=CARD, fg=FG_DIM,
                 font=("DejaVu Sans", 8), anchor="w").pack(fill="x")
        tk.Label(inner, text=CREDITS_DEV, bg=CARD, fg=FG,
                 font=("DejaVu Sans", 12, "bold"), anchor="w").pack(fill="x")
        tk.Label(inner, text=t("license_thanks", lic=LICENSE, thanks=t("thanks")),
                 bg=CARD, fg=FG_FAINT,
                 font=("DejaVu Sans", 8), anchor="w").pack(fill="x", pady=(2, 0))

        # ---- kredit AI
        tk.Label(self, text=t("helped_by"), bg=BG, fg=FG_DIM,
                 font=("DejaVu Sans", 8), anchor="w").pack(fill="x", padx=pad)
        chips = tk.Frame(self, bg=BG)
        chips.pack(fill="x", padx=pad, pady=(4, 10))
        row = None
        per_row = 5
        for idx, name in enumerate(CREDITS_AI):
            if idx % per_row == 0:
                row = tk.Frame(chips, bg=BG)
                row.pack(fill="x", pady=1)
            tk.Label(row, text=name, bg=CARD, fg=FG, font=("DejaVu Sans", 8),
                     padx=8, pady=3).pack(side="left", padx=(0, 4))

        # ---- donasi
        tk.Label(self, text=t("support"), bg=BG, fg=FG_DIM,
                 font=("DejaVu Sans", 8), anchor="w").pack(fill="x", padx=pad)
        don = tk.Frame(self, bg=BG)
        don.pack(fill="x", padx=pad, pady=(4, 12))
        for label, url, color in DONATIONS:
            btn = tk.Label(don, text=f"  {label}  ", bg=CARD, fg=color,
                           font=("DejaVu Sans", 9, "bold"), padx=10, pady=5,
                           cursor="hand2")
            btn.pack(side="left", padx=(0, 8))
            btn.bind("<Button-1>", lambda _e, u=url: self.open_url(u))
            btn.bind("<Enter>", lambda _e, b=btn: b.config(bg=SEL))
            btn.bind("<Leave>", lambda _e, b=btn: b.config(bg=CARD))
            link = tk.Label(don, text=url, bg=BG, fg=FG_FAINT,
                            font=("DejaVu Sans", 8))
            link.pack(side="left", padx=(0, 16))
            self._links.append(url)

        # ---- footer: mode teks + tutup
        foot = tk.Frame(self, bg=BG)
        foot.pack(fill="x", padx=pad, pady=(0, pad))
        self.copy_btn = tk.Button(
            foot, text=t("copy_about"), command=self.copy_text, bg=CARD, fg=FG,
            activebackground=SEL, activeforeground="#fff", relief="flat", bd=0,
            padx=12, pady=5, font=("DejaVu Sans", 9), highlightthickness=0,
            cursor="hand2")
        self.copy_btn.pack(side="left")
        close = tk.Button(
            foot, text=t("close"), command=self.destroy, bg=CARD, fg=FG,
            activebackground=SEL, activeforeground="#fff", relief="flat", bd=0,
            padx=18, pady=5, font=("DejaVu Sans", 9), highlightthickness=0,
            cursor="hand2")
        close.pack(side="right")

        self.bind("<Escape>", lambda _e: self.destroy())
        self.update_idletasks()
        self._center(master)

    def _center(self, master):
        try:
            w, h = self.winfo_reqwidth(), self.winfo_reqheight()
            mx = master.winfo_rootx() + (master.winfo_width() - w) // 2
            my = master.winfo_rooty() + (master.winfo_height() - h) // 3
            self.geometry(f"+{max(0, mx)}+{max(0, my)}")
        except tk.TclError:
            pass

    def open_url(self, url):
        """Buka link di browser. Aman: hanya http(s), tanpa shell."""
        if not url.startswith(("http://", "https://")):
            return
        for cmd in (["xdg-open", url], ["gio", "open", url],
                    ["sensible-browser", url], ["x-www-browser", url]):
            try:
                import subprocess
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL,
                                 start_new_session=True)
                return
            except (OSError, ValueError):
                continue
        self.copy_text()

    def about_text(self):
        lines = [
            f"{APP_NAME} {VERSION}",
            t("app_tagline"),
            "",
            t("description"),
            "",
            f"{t('made_by')}: {CREDITS_DEV}",
            f"{'License' if current_lang() == 'en' else 'Lisensi'}: {LICENSE}",
            "",
            t("helped_by") + ":",
            "  " + ", ".join(CREDITS_AI),
            "",
            t("support") + ":",
        ]
        lines += [f"  {label}: {url}" for label, url, _c in DONATIONS]
        return "\n".join(lines)

    def copy_text(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.about_text())
            self.copy_btn.config(text=t("copied"))
            self.after(1500, lambda: self.copy_btn.config(text=t("copy_about")))
        except tk.TclError:
            pass


def print_about():
    """Mode terminal: `kabatask --about` (juga dipakai untuk dokumentasi)."""
    print(f"{APP_NAME} {VERSION}")
    print(t("app_tagline"))
    print("-" * 60)
    print(t("description"))
    print()
    print(f"{t('made_by')}     : {CREDITS_DEV}")
    print(f"{t('license')}      : {LICENSE}")
    print()
    print(t("helped_by") + ":")
    for i in range(0, len(CREDITS_AI), 5):
        print("  " + ", ".join(CREDITS_AI[i:i + 5]))
    print()
    print(t("support") + ":")
    for label, url, _c in DONATIONS:
        print(f"  {label}: {url}")


def main():
    # prioritas bahasa: --lang > env PH_LANG > prefs tersimpan > default "id"
    for i, arg in enumerate(sys.argv):
        if arg == "--lang" and i + 1 < len(sys.argv):
            if sys.argv[i + 1] in LANGS:
                set_lang(sys.argv[i + 1])
        elif arg.startswith("--lang="):
            code = arg.split("=", 1)[1]
            if code in LANGS:
                set_lang(code)
    if not any(a.startswith("--lang") for a in sys.argv) and not os.environ.get("PH_LANG"):
        pref = load_prefs().get("lang")
        if pref in LANGS:
            set_lang(pref)

    if "--about" in sys.argv or "--version" in sys.argv:
        print_about()
        return 0
    if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        print(t("need_display", cmd=APP_NAME.lower()), file=sys.stderr)
        return 1
    try:
        NanoApp().run()
    except Exception:
        import traceback
        print(f"\n{APP_NAME} gagal start. Kirim keluaran ini ke pengembang:\n",
              file=sys.stderr)
        traceback.print_exc()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
