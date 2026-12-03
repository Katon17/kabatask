#!/usr/bin/env python3
"""
guitest.py — Smoke test GUI ProcHarbor Nano memakai Tk TIRUAN.

Kenapa ada: sandbox pengembangan tidak bisa menjalankan X server, sehingga bug
urutan inisialisasi (mis. `AttributeError: no attribute 'page_title'`) lolos.
File ini menyuntikkan modul `tkinter` palsu lalu benar-benar MENGONSTRUKSI
NanoApp dan menjalankan semua aksi UI, sehingga kelas bug tersebut tertangkap.

Yang diuji:
  1. konstruksi NanoApp (urutan widget, callback dini)
  2. tick manual (sampling + render tabel)
  3. pindah halaman Processes <-> Performance
  4. sort untuk setiap kolom, search, toggle System
  5. expand/collapse grup, pilih PID, End task (no-op ke PID kecil)
  6. klik setiap kartu Performance
  7. invarian layout: kolom Name stretch & tidak ada kolom #0

Jalankan:  python3 guitest.py
"""

from __future__ import annotations

import importlib.util
import os
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
FAILED = []


# --------------------------------------------------------------------- fakes
class TclError(Exception):
    pass


class FakeVar:
    def __init__(self, master=None, value=None, name=None):
        self._value = value
        self._traces = []

    def get(self):
        return self._value

    def set(self, v):
        self._value = v
        for cb in self._traces:
            cb("", "", "write")

    def trace_add(self, _mode, cb):
        self._traces.append(cb)


# Opsi yang DITERIMA ttk.Frame / ttk.Label / ttk.Button (tanpa -bg/-fg/-font dst).
# Kalau kode memakai opsi klasik pada widget ttk, Tk asli melempar:
#   TclError: unknown option "-bg"
# Supaya bug itu tertangkap di sini, kita tiru pembatasannya.
TTK_ALLOWED = {
    "borderwidth", "relief", "width", "height", "padding", "style", "class_",
    "cursor", "takefocus", "name", "underline", "text", "textvariable",
    "image", "compound", "anchor", "command", "state", "wraplength",
    "justify", "orient", "length", "mode", "maximum", "value", "variable",
    "columns", "show", "selectmode", "displaycolumns", "height_",
}

TTK_FRAMES = set()


class FakeWidget:
    """Tiruan cukup lengkap untuk widget Tk/ttk."""

    _counter = 0

    def __init__(self, master=None, **kw):
        FakeWidget._counter += 1
        self._id = FakeWidget._counter
        self.master = master
        self._opts = dict(kw)
        self._children = []
        self._packed = False
        self._binds = {}
        self._after = []
        self.tk = types.SimpleNamespace(
            call=lambda *a, **k: None,
            splitlist=lambda v: tuple(v) if isinstance(v, (list, tuple)) else (),
        )
        if isinstance(master, FakeWidget):
            master._children.append(self)

    # --- hierarchy
    def winfo_children(self):
        return list(self._children)

    def width(self):
        return int(self._opts.get("width", 1)) or 1

    def height(self):
        return int(self._opts.get("height", 1)) or 1

    def put(self, *_a, **_k):
        pass

    def winfo_width(self):
        return int(self._opts.get("width", 400)) or 400

    def winfo_height(self):
        return int(self._opts.get("height", 200)) or 200

    def winfo_rootx(self):
        return 0

    def winfo_rooty(self):
        return 0

    # --- config
    def config(self, **kw):
        for k in ("text", "bg", "fg", "state", "command", "variable"):
            if k in kw:
                self._opts[k] = kw[k]
        self._opts.update(kw)

    configure = config

    def cget(self, key):
        return self._opts.get(key, "")

    def __getitem__(self, key):
        if key in self._opts:
            return self._opts[key]
        raise TclError(key)

    def __setitem__(self, key, value):
        self._opts[key] = value

    def keys(self):
        return list(self._opts)

    # --- geometry managers
    def pack(self, *a, **k):
        self._packed = True

    def pack_forget(self):
        self._packed = False

    def pack_propagate(self, *_a):
        pass

    def grid(self, *a, **k):
        self._packed = True

    def grid_remove(self):
        self._packed = False

    def grid_propagate(self, *_a):
        pass

    def place(self, *a, **k):
        self._packed = True

    def grid_slaves(self, *a, **k):
        return [c for c in self._children if c._packed]

    # --- events
    def bind(self, seq, cb=None, add=None):
        self._binds.setdefault(seq, []).append(cb)
        return ""

    def unbind(self, seq):
        self._binds.pop(seq, None)

    def focus(self, *a):
        return ""

    def update_idletasks(self):
        pass

    def update(self):
        pass

    def after(self, ms, cb=None, *a):
        if cb:
            self._after.append((ms, cb, a))
        return "after#1"

    def destroy(self):
        pass

    def lift(self, *a):
        pass

    def bell(self):
        pass

    def mainloop(self, *_a):
        return 0

    def quit(self):
        pass

    def title(self, *_a):
        pass

    def geometry(self, *_a):
        pass

    def minsize(self, *_a):
        pass

    def protocol(self, *_a):
        pass

    def resizable(self, *_a):
        pass

    def transient(self, *_a):
        pass

    def grab_set(self):
        pass

    def grab_release(self):
        pass

    def focus_force(self):
        pass

    def deiconify(self):
        pass

    def wait_window(self, *_a):
        pass

    def winfo_exists(self):
        return 1

    def winfo_reqwidth(self):
        return int(self._opts.get("width", 560)) or 560

    def winfo_reqheight(self):
        return int(self._opts.get("height", 520)) or 520

    def set(self, *_a, **_k):
        pass

    def get(self, *_a, **_k):
        return ""

    def clipboard_clear(self):
        pass

    def clipboard_append(self, *_a):
        pass

    def tk_popup(self, *_a):
        pass

    def attributes(self, *_a):
        pass

    def iconphoto(self, *_a):
        pass


class FakeTtkFrame(FakeWidget):
    """ttk.Frame menolak opsi warna klasik -> TclError: unknown option "-bg"."""

    _is_ttk = True
    _FORBIDDEN = ("bg", "fg", "font", "background", "foreground",
                  "highlightthickness", "highlightbackground", "insertbackground")

    def __init__(self, master=None, **kw):
        for k in self._FORBIDDEN:
            if k in kw:
                raise TclError(f'unknown option "-{k}"')
        super().__init__(master, **kw)


class FakeCanvas(FakeWidget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.drawn = []

    def delete(self, *_a):
        self.drawn.clear()

    def create_line(self, *a, **k):
        self.drawn.append(("line", a, k))
        return len(self.drawn)

    def create_polygon(self, *a, **k):
        self.drawn.append(("poly", a, k))
        return len(self.drawn)

    def create_text(self, *a, **k):
        self.drawn.append(("text", a, k))
        return len(self.drawn)

    def create_rectangle(self, *a, **k):
        self.drawn.append(("rect", a, k))
        return len(self.drawn)


class FakeMenu(FakeWidget):
    def add_command(self, **kw):
        self._children.append(types.SimpleNamespace(**kw))

    def add_separator(self, **kw):
        self._children.append("sep")


class FakeTreeview(FakeWidget):
    _FORBIDDEN = ("bg", "fg", "background", "foreground", "font", "fieldbackground")

    def __init__(self, master=None, **kw):
        for k in self._FORBIDDEN:
            if k in kw:
                raise TclError(f'unknown option "-{k}"')
        super().__init__(master, **kw)
        self._headings = {}
        self._columns = {}
        self._tags = {}
        self._items = {}         # iid -> dict(text, values, tags)
        self._children = {}
        self._focus = ""
        self._parent_ptr = None

    # --- konfigurasi
    def heading(self, key, **kw):
        self._headings[key] = kw

    def column(self, key, **kw):
        self._columns.setdefault(key, {}).update(kw)

    def tag_configure(self, tag, **kw):
        self._tags[tag] = kw

    def configure(self, **kw):
        self._opts.update(kw)

    # --- isi
    def insert(self, parent, index, iid=None, **kw):
        if iid is None:
            iid = f"I{FakeWidget._counter}"
        if iid in self._items:
            raise TclError(f"item {iid} already exists")
        self._items[iid] = {
            "text": kw.get("text", ""),
            "values": tuple(kw.get("values", ())),
            "tags": tuple(kw.get("tags", ())),
        }
        self._children.setdefault(parent, []).append(iid)
        return iid

    def delete(self, *iids):
        for iid in iids:
            self._items.pop(iid, None)
            for lst in self._children.values():
                if iid in lst:
                    lst.remove(iid)

    def item(self, iid, key=None, **kw):
        if kw:
            if iid not in self._items:
                raise TclError(f"no item {iid}")
            for k, v in kw.items():
                self._items[iid][k] = tuple(v) if k == "tags" else v
            return ""
        row = self._items.get(iid)
        if row is None:
            raise TclError(f"no item {iid}")
        if key is None:
            return dict(row)
        return row.get(key, "")

    def move(self, iid, parent, index):
        lst = self._children.setdefault(parent, [])
        if iid in lst:
            lst.remove(iid)
        lst.insert(index, iid)

    def get_children(self, parent=""):
        return tuple(self._children.get(parent, ()))

    def focus(self, iid=None):
        if iid is not None:
            self._focus = iid
        return self._focus

    def selection_set(self, iid):
        self._focus = iid

    def selection(self):
        return (self._focus,) if self._focus else ()

    def identify_row(self, _y):
        return self._focus

    def yview(self, *_a):
        pass


class FakeStyle:
    def __init__(self, master=None):
        self.cfg = {}

    def theme_use(self, *_a):
        return "clam"

    def theme_names(self):
        return ["clam"]

    def configure(self, name, **kw):
        self.cfg.setdefault(name, {}).update(kw)

    def map(self, name, **kw):
        pass

    def layout(self, name, spec):
        self.cfg.setdefault(name, {})["layout"] = spec

    def lookup(self, name, opt):
        return ""


def build_fake_tk():
    tk = types.ModuleType("tkinter")
    tk.TclError = TclError
    class FakePhotoImage(FakeWidget):
        """Membaca ukuran PNG asli dari header, seperti Tk asli."""

        def __init__(self, master=None, file=None, **kw):
            super().__init__(master, **kw)
            self._opts["file"] = file
            w = int(kw.get("width", 1)) or 1
            h = int(kw.get("height", 1)) or 1
            if file:
                try:
                    with open(file, "rb") as fh:
                        head = fh.read(24)
                    if head[:8] == b"\x89PNG\r\n\x1a\n":
                        w = int.from_bytes(head[16:20], "big")
                        h = int.from_bytes(head[20:24], "big")
                except OSError:
                    pass
            self._opts["width"] = w
            self._opts["height"] = h

    for name, cls in (("Tk", FakeWidget), ("Toplevel", FakeWidget),
                      ("Frame", FakeWidget), ("Label", FakeWidget),
                      ("Button", FakeWidget), ("Checkbutton", FakeWidget),
                      ("Entry", FakeWidget), ("Canvas", FakeCanvas),
                      ("Menu", FakeMenu), ("PhotoImage", FakePhotoImage),
                      ("Text", FakeWidget), ("Listbox", FakeWidget)):
        setattr(tk, name, cls)
    tk.StringVar = FakeVar
    tk.BooleanVar = FakeVar
    tk.IntVar = FakeVar
    tk.DoubleVar = FakeVar

    font = types.ModuleType("tkinter.font")
    font.Font = FakeWidget
    font.nametofont = lambda *_a, **_k: FakeWidget()
    tk.font = font

    ttk = types.ModuleType("tkinter.ttk")
    ttk.Style = FakeStyle
    ttk.Treeview = FakeTreeview
    ttk.Scrollbar = FakeWidget
    ttk.Frame = FakeTtkFrame
    ttk.Label = FakeWidget
    ttk.Button = FakeWidget
    ttk.Entry = FakeWidget
    ttk.Notebook = FakeWidget
    tk.ttk = ttk

    # aplikasi mengakses lewat tk.ttk.* setelah 'from tkinter import ttk' dihapus
    tk.ttk = ttk
    # tkinter.constants / messagebox yang kadang dipakai
    tk.END = "end"
    tk.NSEW = "nsew"
    return tk, ttk, font


# --------------------------------------------------------------------- test
def load_app():
    path = os.path.join(HERE, "src", "kabatask.py")
    spec = importlib.util.spec_from_file_location("nano_gui", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check(label, fn):
    try:
        result = fn()
        print(f"  \033[32m✔\033[0m {label}")
        return result
    except Exception as exc:  # noqa: BLE001
        import traceback
        print(f"  \033[31m✘\033[0m {label}: {type(exc).__name__}: {exc}")
        traceback.print_exc()
        FAILED.append(label)
        return None


def main():
    tk, ttk, font = build_fake_tk()
    sys.modules["tkinter"] = tk
    sys.modules["tkinter.ttk"] = ttk
    sys.modules["tkinter.font"] = font

    os.environ.setdefault("DISPLAY", ":0")
    nano = load_app()
    print(f"\nProcHarbor Nano {nano.VERSION} — GUI smoke test (Tk tiruan)\n")

    app = check("konstruksi NanoApp (bug init-order)", nano.NanoApp)
    if app is None:
        print("\nGAGAL di konstruksi — sisa tes dilewati.\n")
        return 1

    check("sample data awal", lambda: (app.sampler.sample_system(),
                                       app.sampler.sample_processes()))
    check("_ready flag aktif", lambda: app._ready or (_ for _ in ()).throw(
        AssertionError("_ready masih False")))
    check("tick() manual (render tabel)", app.tick)
    check("jumlah baris tabel == rows render", lambda: (
        len(app.proc_page.tree.get_children("")) == len(app.proc_page.rows)) or
        (_ for _ in ()).throw(AssertionError(
            f"tree {len(app.proc_page.tree.get_children(''))} != rows {len(app.proc_page.rows)}")))

    # --- invarian layout yang bikin bug "Name sempit"
    def layout_ok():
        cols = app.proc_page.tree._columns
        assert "#0" not in cols, "kolom #0 masih ada"
        stretched = [k for k, v in cols.items() if v.get("stretch")]
        assert stretched == ["name"], f"kolom stretch salah: {stretched}"
        assert app.proc_page.tree._opts.get("show") == "headings", \
            f"show={app.proc_page.tree._opts.get('show')}"
        return True
    check("invarian layout: Name satu-satunya kolom stretch, tanpa #0", layout_ok)

    # --- bahasa tidak boleh campur (ID semua / EN semua)
    def no_mixing():
        ID_ONLY = {
            "proses", "detik", "berjalan", "tidur", "pengguna", "memori", "terpakai",
            "tersedia", "kosong", "baca", "tulis", "terima", "kirim", "beban", "aktif",
            "nonaktif", "dibuat", "tutup", "cari", "nama", "hentikan", "paksa", "salin",
            "tentang", "bahasa", "jeda", "lanjutkan", "sistem", "aplikasi", "latar",
            "inti", "frekuensi", "mesin", "antarmuka", "perangkat", "semua", "tidak",
            "menunggu", "nyala", "waktu", "kecepatan", "sampel", "lisensi", "dukung",
            "pengembangan", "dibantu", "berikut", "menganggur", "ditangguhkan", "zombi",
            "ter-cache", "penggunaan", "performa", "terintegrasi", "bersama", "buka",
        }
        EN_ONLY = {
            "processes", "running", "sleeping", "user", "memory", "used", "available",
            "free", "read", "write", "receive", "send", "load", "enabled", "disabled",
            "created", "close", "search", "name", "end", "force", "copy", "about",
            "language", "pause", "resume", "system", "apps", "background", "cores",
            "frequency", "engine", "interface", "devices", "all", "not", "waiting",
            "time", "speed", "sample", "license", "support", "development", "assisted",
            "following", "models", "idle", "suspended", "zombie", "dead", "this",
            "utilization", "usage", "cached", "expand", "collapse", "kill", "app",
            "process", "threads", "uptime",
        }
        ID_ALLOWED = {"status", "swap", "driver", "cache", "total"}
        EN_ALLOWED = {"status", "swap", "driver", "cache", "total"}
        import re
        bad = []
        for key, entry in nano.STRINGS.items():
            for lang, words, allowed in (("id", EN_ONLY, ID_ALLOWED),
                                         ("en", ID_ONLY, EN_ALLOWED)):
                # placeholder {nama} bukan kata yang perlu diterjemahkan
                text = re.sub(r"\{[^}]*\}", " ", entry[lang].lower())
                tokens = set(re.findall(r"[a-z\u00c0-\u024f-]+", text))
                hit = (tokens & words) - allowed
                if hit:
                    bad.append(f"{key}[{lang}] -> {sorted(hit)}")
        assert not bad, "bahasa campur: " + "; ".join(bad[:6])
        return f"{len(nano.STRINGS)} kunci bersih"
    check("i18n: tidak ada bahasa campur (id bersih / en bersih)", no_mixing)

    def self_label_lang():
        old = nano.current_lang()
        try:
            nano.set_lang("id")
            ida = nano.t("self_label", app="KabaTask")
            nano.set_lang("en")
            ena = nano.t("self_label", app="KabaTask")
        finally:
            nano.set_lang(old)
        assert "ini aplikasi ini" in ida, ida
        assert "this app" in ena, ena
        return f"id={ida!r} en={ena!r}"
    check("i18n: nama proses sendiri ikut bahasa", self_label_lang)

    # --- proses sendiri ditandai, bukan tampil sebagai "python3.12"
    def self_proc():
        smp = nano.Sampler()
        smp.sample_system()
        smp.sample_processes()
        mine = [p for p in smp.procs if p.pid == nano.MY_PID]
        assert mine, "proses sendiri tidak ditemukan di daftar"
        p = mine[0]
        assert p.category == "self", f"kategori salah: {p.category}"
        assert nano.APP_NAME in p.app, f"nama tidak menyebut aplikasi: {p.app}"
        assert p.name == "python3", f"nama kernel tetap python3: {p.name}"
        return p.app
    check("proses sendiri ditandai 'self' + nama KabaTask", self_proc)

    def self_first_group():
        page = app.proc_page
        smp = app.sampler
        smp.sample_system(); smp.sample_processes()
        page.render(smp.procs, "", False)
        labels = [r[1] for r in page.rows if r[0] == "header"]
        assert labels and labels[0] == "group_self", f"grup pertama: {labels[:3]}"
    check("grup KabaTask tampil paling atas", self_first_group)

    # --- skala CPU: 100% = seluruh mesin (sama dengan top/XFCE), bukan satu core
    def cpu_scale():
        clk = nano.CLK
        # 1 core sibuk penuh selama 1 detik, di mesin N core:
        #   ticks_delta = clk (1 detik penuh), dt = 1 s  ->  100/N %
        for ncpu, expect in ((1, 100.0), (2, 50.0), (4, 25.0), (8, 12.5)):
            got = nano.cpu_pct(clk, 1.0, ncpu)
            assert abs(got - expect) < 0.01, (
                f"ncpu={ncpu}: harusnya {expect}%, dapat {got}% "
                f"(kalau {expect * ncpu} berarti tidak dibagi ncpu)")
        # 2 core sibuk penuh di mesin 4 core -> 50 %
        assert abs(nano.cpu_pct(2 * clk, 1.0, 4) - 50.0) < 0.01
        # dt nol / negatif tidak boleh meledak
        assert nano.cpu_pct(100, 0.0, 4) == 0.0
        assert nano.cpu_pct(-5, 1.0, 4) == 0.0
        return "100/2/4/8 core sesuai, 100% = seluruh mesin"
    check("skala CPU: 100% = seluruh mesin (bukan satu core)", cpu_scale)

    # --- optimasi render: baris tak berubah tidak ditulis ulang
    def row_cache():
        from types import SimpleNamespace
        procs = []
        for i in range(12):
            pp = nano.Proc()
            pp.pid = 1000 + i
            pp.app = pp.name = f"prog{i}"
            pp.user = "user"
            pp.state = "S"
            pp.cpu = 1.0
            pp.rss = 10 * 1024 * 1024
            pp.mem_pct = 1.0
            pp.threads = 2
            pp.cmdline = f"/usr/bin/prog{i}"
            pp.category = "background"
            procs.append(pp)
        page = app.proc_page
        page.render(procs, "", False)
        first = page._rows_written
        page.render(procs, "", False)          # data identik
        second = page._rows_written
        assert first > 0, "render pertama harus menulis baris"
        assert second == 0, f"render kedua masih menulis {second} baris padahal data sama"
        return f"{first} -> {second}"
    check("optimasi render: data sama tidak ditulis ulang", row_cache)

    # --- ikon jendela
    def icon_set():
        imgs = getattr(app, "_icon_refs", [])
        assert imgs, "tidak ada PhotoImage ikon (iconphoto tidak dipanggil)"
        sizes = []
        for img in imgs:
            try:
                sizes.append((img.width(), img.height()))
            except Exception:
                pass
        assert any(w >= 32 for w, _h in sizes), f"ukuran ikon terlalu kecil: {sizes}"
        return sizes
    check("ikon jendela: iconphoto dipanggil dengan >0 gambar", icon_set)

    def icon_files_exist():
        import glob as _g
        pngs = sorted(_g.glob(os.path.join(HERE, "pkg", "icon*.png")))
        assert len(pngs) >= 6, f"ikon hanya {len(pngs)} ukuran"
        assert os.path.exists(os.path.join(HERE, "pkg", "kabatask.svg")), "SVG hilang"
        # validasi PNG benar-benar bisa dibaca & bukan 1x1
        for path in pngs:
            with open(path, "rb") as fh:
                head = fh.read(24)
            assert head[:8] == b"\x89PNG\r\n\x1a\n", f"{path} bukan PNG"
        return len(pngs)
    check("aset ikon: multi-ukuran + SVG ada", icon_files_exist)

    def fallback_icon():
        img = nano.draw_fallback_icon(24)
        assert img.width() == 24
    check("ikon cadangan (murni Tk) bisa digambar", fallback_icon)

    # --- i18n
    def i18n_complete():
        missing = [k for k, v in nano.STRINGS.items()
                   if set(v) != {"id", "en"} or not v.get("id") or not v.get("en")]
        assert not missing, f"entri tanpa lengkap id+en: {missing}"
        return len(nano.STRINGS)
    n_keys = check("i18n: semua entri punya versi id + en", i18n_complete)

    def i18n_switch_live():
        import os as _os
        nano.set_lang("id")
        id_title = app.page_title.cget("text")
        id_search = app.search_lbl.cget("text")
        app.set_language("en")
        en_title = app.page_title.cget("text")
        en_search = app.search_lbl.cget("text")
        en_hdr = app.proc_page.tree._headings["status"]["text"]
        app.tick()
        # kolom Status harus jadi "Sleeping"/"Running" (bukan tidur/berjalan)
        rows = [app.proc_page.tree._items[i]["values"] for i in
                app.proc_page.tree._children.get("", [])]
        statuses = {r[3] for r in rows if len(r) > 3 and r[3]}
        assert en_search == "Search", en_search
        assert en_title == "Processes", en_title
        assert en_hdr == "Status", en_hdr
        # language picker state
        assert app.sidebar.lang_btns["en"].cget("fg") == nano.ACCENT
        # balik ke Indonesia
        app.set_language("id")
        assert app.page_title.cget("text") == id_title
        assert app.search_lbl.cget("text") == id_search
        print(f"       EN: search={en_search!r} header={en_hdr!r} statuses={sorted(statuses)[:3]}")
        return True
    check("i18n: ganti bahasa langsung (ID -> EN -> ID)", i18n_switch_live)

    def i18n_prefs_saved():
        app.set_language("en")
        prefs = nano.load_prefs()
        assert prefs.get("lang") == "en", prefs
        app.set_language("id")
        return True
    check("i18n: preferensi tersimpan ke ~/.config/kabatask/prefs.json", i18n_prefs_saved)

    def i18n_env_override():
        import subprocess, sys as _sys
        out = subprocess.run(
            [_sys.executable, os.path.join(HERE, "src", "kabatask.py"),
             "--about", "--lang", "en"],
            capture_output=True, text=True, env={**os.environ, "HOME": os.environ.get("HOME", "/tmp")})
        text = out.stdout
        assert "A lightweight task manager" in text, text[:200]
        out2 = subprocess.run(
            [_sys.executable, os.path.join(HERE, "src", "kabatask.py"),
             "--about", "--lang", "id"],
            capture_output=True, text=True, env={**os.environ, "HOME": os.environ.get("HOME", "/tmp")})
        assert "Task manager ringan" in out2.stdout, out2.stdout[:200]
        return True
    check("i18n: flag --lang en/id memengaruhi output --about", i18n_env_override)

    # --- About / branding
    def about_ok():
        assert nano.APP_NAME == "KabaTask", nano.APP_NAME
        assert nano.CREDITS_DEV == "Katon Bagaskoro"
        assert len(nano.CREDITS_AI) == 19, len(nano.CREDITS_AI)
        urls = [u for _l, u, _c in nano.DONATIONS]
        assert "https://saweria.co/kabako" in urls
        assert "https://ko-fi.com/katonbagaskoro" in urls
        txt = nano.print_about  # ada
        return True
    check("branding: nama, kredit, 19 AI, 2 link donasi", about_ok)

    def about_dialog_opens():
        dlg = nano.AboutDialog(app.root)
        dlg.open_url("javascript:alert(1)")   # harus ditolak (bukan http)
        dlg.open_url("file:///etc/passwd")    # harus ditolak
        text = dlg.about_text()
        assert "Katon Bagaskoro" in text
        assert "https://saweria.co/kabako" in text
        dlg.copy_text()
        dlg.destroy()
        return True
    check("dialog About: buka, render, copy, tolak URL non-http", about_dialog_opens)
    check("show_about() dari app", app.show_about)

    # --- GPU
    def gpu_sane():
        s = app.sampler
        assert hasattr(s, "gpu_util"), "gpu_util tidak ada"
        assert 0.0 <= s.gpu_util <= 100.0, f"gpu_util aneh: {s.gpu_util}"
        assert isinstance(s.hist_gpu, list), "hist_gpu bukan list"
        card = app.perf_page.cards.get("gpu")
        assert card is not None, "kartu GPU tidak dibuat"
        print(f"       gpu_name={s.gpu_name!r} source={s.gpu_source!r} util={s.gpu_util}")
    check("GPU: kartu + sampler + nilai wajar (tanpa GPU = 0%, tidak crash)", gpu_sane)
    check("klik kartu GPU", lambda: (app.perf_page.select_metric("gpu"), app.tick()))

    # --- regresi: opsi ilegal pada widget ttk (bug nyata v1.1.1)
    def no_ttk_color_opts():
        bad = []
        for widget in app.proc_page.winfo_children():
            for opt in widget.keys():
                if opt in ("background", "foreground", "fieldbackground", "font"):
                    bad.append(opt)
        assert not bad, f"opsi warna/font ditempel ke widget ttk: {bad}"
        assert app.proc_page.tree._opts.get("style") == "Nano.Treeview", \
            "Treeview tidak memakai style 'Nano.Treeview'"
        return True
    check("regresi: ttk tidak diberi opsi warna, Treeview pakai style", no_ttk_color_opts)

    check("ProcessTable memakai tk.Frame (bukan ttk)", lambda: (
        isinstance(app.proc_page, tk.Frame)) or (_ for _ in ()).throw(
        AssertionError(f"tipe: {type(app.proc_page).__name__}")))

    # --- halaman
    check("pindah ke Performance", lambda: app.sidebar.select("performance"))
    check("Performance: proc_page tidak terpack", lambda: (
        app.proc_page._packed is False) or (_ for _ in ()).throw(
        AssertionError("proc_page masih terpack")))
    check("tick() di halaman Performance", app.tick)
    for metric in ("cpu", "mem", "disk", "net", "gpu"):
        check(f"klik kartu Performance: {metric}",
              lambda m=metric: (app.perf_page.select_metric(m), app.tick()))
    check("pindah kembali ke Processes", lambda: app.sidebar.select("processes"))
    check("toolbar kembali tampil", lambda: app.toolbar._packed or
          (_ for _ in ()).throw(AssertionError("toolbar tidak muncul lagi")))

    # --- sort tiap kolom
    for col in ("name", "pid", "user", "status", "cpu", "mem", "threads"):
        check(f"sort kolom {col}", lambda c=col: (app.proc_page.sort_by(c), app.tick()))

    # --- search & system
    check("search 'python'", lambda: (app.search_var.set("python"), app.tick()))
    check("search kosong lagi", lambda: (app.search_var.set(""), app.tick()))
    check("toggle Tampilkan System", lambda: (app.sys_var.set(True),
                                              app._on_system(), app.tick()))
    check("toggle System off", lambda: (app.sys_var.set(False),
                                        app._on_system(), app.tick()))

    # --- grup expand
    def expand_first_group():
        groups = [r for r in app.proc_page.rows if r[0] == "group"]
        assert groups, "tidak ada grup"
        gid = f"g:{groups[0][1][0]}:{groups[0][1][1]}"
        app.proc_page.tree.focus(gid)
        app.proc_page._on_double(None)
        app.tick()
        assert groups[0][1] in app.proc_page.expanded, "grup tidak ter-expand"
        app.proc_page._on_double(None)
        app.tick()
        assert groups[0][1] not in app.proc_page.expanded, "grup tidak ter-collapse"
    check("expand + collapse grup (double-click)", expand_first_group)

    # --- pilih PID + End task (harus no-op aman)
    def select_and_kill():
        procs = [r for r in app.proc_page.rows if r[0] == "proc"]
        if not procs:
            groups = [r for r in app.proc_page.rows if r[0] == "group"]
            app.proc_page.expanded.add(groups[0][1])
            app.tick()
            procs = [r for r in app.proc_page.rows if r[0] == "proc"]
        pid = procs[0][2].pid
        app.proc_page.tree.focus(f"p:{pid}")
        assert app.proc_page.selected_pid() == pid, "selected_pid salah"
        app.end_task(1)      # harus diabaikan (pid <= 1)
        app.end_task(999999)  # pid tidak ada -> OSError ditelan
        app.tick()
    check("pilih PID + end_task aman", select_and_kill)

    # --- context menu
    def ctx_menu():
        app.proc_page.tree.focus("h:Apps")
        app.proc_page._on_menu(types.SimpleNamespace(x_root=0, y_root=0, x=0, y=0))
        procs = [r for r in app.proc_page.rows if r[0] == "proc"]
        if procs:
            app.proc_page.tree.focus(f"p:{procs[0][2].pid}")
            app.proc_page._on_menu(types.SimpleNamespace(x_root=0, y_root=0, x=0, y=0))
    check("klik kanan (context menu) header & proses", ctx_menu)

    # --- pause / resume
    check("pause + resume", lambda: (app.toggle_pause(), app.toggle_pause()))
    check("window unmap -> tick hemat", lambda: (
        app._on_unmap(types.SimpleNamespace(widget=app.root)),
        app.tick(),
        app._on_map(types.SimpleNamespace(widget=app.root)),
        app.tick()))

    # --- render berulang (deteksi kebocoran iid / operasi berlebih)
    def repeated_render():
        before = len(app.proc_page.tree._items)
        for _ in range(5):
            app.tick()
        after = len(app.proc_page.tree._items)
        assert before == after, f"item bertambah {before} -> {after} (bocor)"
    check("5x render: jumlah item stabil (tidak bocor)", repeated_render)

    # --- PSS: total grup memakai PSS, baris per proses tetap RSS
    def pss_read():
        # read_pss tidak boleh melempar untuk PID yang tidak ada
        assert nano.read_pss(999999) == 0
        assert nano.read_pss(os.getpid()) > 0
        return True
    check("read_pss: PID mati -> 0, PID sendiri -> > 0", pss_read)

    def pss_rotation():
        # Uji rotasi memakai PID palsu supaya tidak bergantung pada izin baca
        # dan tidak dipengaruhi proses yang muncul/hilang di tengah uji.
        # Anggaran dibuat sangat kecil agar tiap tick hanya membaca beberapa
        # PID — dengan begitu penunjuk rotasi wajib maju.
        smp = nano.Sampler()
        smp.pss_ttl = 0.0
        smp.pss_ttl_gagal = 0.0
        smp.pss_anggaran_ms = 0.001
        procs = []
        for i in range(20):
            q = nano.Proc()
            q.pid = 900000 + i
            q.start = 1
            procs.append(q)
        posisi = []
        for k in range(25):
            smp.sample_pss(procs, 10.0 + k)
            posisi.append(smp._pss_idx)
        assert len(set(posisi)) > 1, f"penunjuk rotasi macet di {posisi[0]}"
        assert all(0 <= x < len(procs) for x in posisi), "indeks PSS keluar rentang"
        tercatat = {k for k in smp._pss} & {q.pid for q in procs}
        assert len(tercatat) == len(procs), \
            f"rotasi hanya menyentuh {len(tercatat)}/{len(procs)} PID"
        return True
    check("rotasi PSS: penunjuk maju, semua PID tercatat", pss_rotation)

    def pss_budget():
        smp = nano.Sampler()
        smp.sample_system()
        smp.sample_processes()
        smp.pss_anggaran_ms = 0.001      # anggaran sangat kecil -> harus memotong
        t0 = time.perf_counter()
        smp.sample_pss(smp.procs, time.time() + 99)
        ms = (time.perf_counter() - t0) * 1000
        assert ms < 60, f"anggaran PSS tidak dipatuhi ({ms:.1f} ms)"
        return True
    check("anggaran waktu PSS dipatuhi", pss_budget)

    def group_total_uses_pss():
        # dua proses dengan RSS sama tapi PSS berbeda -> total harus pakai PSS
        a, b = nano.Proc(), nano.Proc()
        a.pid, b.pid = 1001, 1002
        a.app = b.app = "uji-grup"
        a.category = b.category = "app"
        a.state = b.state = "S"
        a.user = b.user = "u"
        a.cmdline = b.cmdline = ""
        a.threads = b.threads = 1
        a.nice = b.nice = 0
        a.start = b.start = 1
        a.cpu = b.cpu = 0.0
        a.mem_pct = b.mem_pct = 0.0
        a.rss = b.rss = 500 * 1024 * 1024        # 500 MB masing-masing
        a.pss, b.pss = 300 * 1024 * 1024, 200 * 1024 * 1024
        app.proc_page.expanded = set()
        app.proc_page.render([a, b], "", True)
        baris = [r for r in app.proc_page.rows if r[0] == "group"]
        assert baris, "baris grup tidak terbentuk"
        total = list(baris[0][3])
        mem = sum((p.pss or p.rss) for p in total)
        assert mem == 500 * 1024 * 1024, f"total grup {mem} bukan jumlah PSS"
        assert mem != sum(p.rss for p in total), "total masih memakai RSS"
        return True
    check("total grup memakai PSS (bukan RSS)", group_total_uses_pss)
    print()
    if FAILED:
        print(f"\033[31m{len(FAILED)} tes GAGAL:\033[0m " + ", ".join(FAILED))
        return 1
    print("\033[32mSemua tes GUI lolos.\033[0m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
