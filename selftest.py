#!/usr/bin/env python3
"""
selftest.py — Verifikasi ProcHarbor Nano tanpa GUI.

Menjalankan Sampler asli dan logika tabel (grup, sort, filter, sync) dengan
model palsu yang meniru antarmuka ttk.Treeview, lalu mengukur:

  * waktu tick (sample_system + sample_processes)
  * jumlah proses & kategori
  * biaya render baris (jumlah iid yang dibuat/diubah/dihapus per tick)
  * RSS proses saat ini

Pakai:
    python3 selftest.py            # 1 putaran
    python3 selftest.py --ticks 20 # 20 putaran
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import sys
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))


def load_nano():
    path = os.path.join(HERE, "src", "kabatask.py")
    spec = importlib.util.spec_from_file_location("nano", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- fake Tk
class FakeTree:
    """Tiruan minimal ttk.Treeview untuk menguji ProcessTable._sync."""

    def __init__(self):
        self.rows = {}       # iid -> dict(values, text, tags, open)
        self.order = []      # urutan children root

    # query ----------------------------------------------------------------
    def get_children(self, _parent=""):
        return tuple(self.order)

    def item(self, iid, key=None, **kw):
        row = self.rows.get(iid)
        if row is None:
            return ""
        if kw:
            for k, v in kw.items():
                row[k] = tuple(v) if k == "tags" else v
            return
        if key is None:
            return dict(row)
        return row.get(key, "")

    # mutasi ---------------------------------------------------------------
    def insert(self, parent, index, iid=None, text="", values=(), tags=(), open=False):
        self.rows[iid] = {"values": tuple(values), "text": text, "tags": tuple(tags), "open": open}
        self.order.append(iid)

    def delete(self, iid):
        self.rows.pop(iid, None)
        if iid in self.order:
            self.order.remove(iid)

    def move(self, iid, parent, index):
        if iid in self.order:
            self.order.remove(iid)
            self.order.insert(index, iid)

    def focus(self):
        return self.order[0] if self.order else ""

    def selection_set(self, iid):
        pass


class CountingTable:
    """Bungkus ProcessTable tanpa Tk: hanya pakai _sync ke FakeTree."""

    def __init__(self, nano, table_cls):
        self.nano = nano
        self.tree = FakeTree()
        self.items = {}
        self.rows = []
        self.expanded = set()
        self.sort_key = "cpu"
        self.sort_desc = True
        self._syncing = False
        self.ops = {"insert": 0, "update": 0, "delete": 0, "move": 0}
        self._vals = {}
        self._rows_written = 0
        self._rows_total = 0
        # salin method dari ProcessTable yang tidak butuh widget
        self._sync = types.MethodType(table_cls._sync, self)
        self._sync_inner = types.MethodType(table_cls._sync_inner, self)
        self.render = types.MethodType(table_cls.render, self)
        self._group_key = types.MethodType(table_cls._group_key, self)
        self._row_key = types.MethodType(table_cls._row_key, self)
        self._procs_of = types.MethodType(table_cls._procs_of, self)

    def request_refresh(self, force=False):
        pass


def instrument(table):
    """Patch FakeTree supaya operasi tercatat."""
    t = table.tree
    real_insert, real_delete, real_move = t.insert, t.delete, t.move
    real_item = type(t).item

    def insert(*a, **kw):
        table.ops["insert"] += 1
        return real_insert(*a, **kw)

    def delete(*a, **kw):
        table.ops["delete"] += 1
        return real_delete(*a, **kw)

    def move(*a, **kw):
        table.ops["move"] += 1
        return real_move(*a, **kw)

    def item(self, iid, key=None, **kw):
        if kw:
            old = self.rows.get(iid, {})
            if any(old.get(k) != (tuple(v) if k == "tags" else v) for k, v in kw.items()):
                table.ops["update"] += 1
        return real_item(self, iid, key, **kw)

    t.insert, t.delete, t.move = insert, delete, move
    type(t).item = item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=5)
    args = ap.parse_args()

    nano = load_nano()
    s = nano.Sampler()
    s.sample_system()
    s.sample_processes()
    table = CountingTable(nano, nano.ProcessTable)
    instrument(table)

    print(f"CPU       : {s.cpu_model}")
    print(f"Threads   : {s.ncpu}   RAM total: {nano.fmt_bytes(s.total_mem)}")
    print(f"Host      : {s.host} · {s.distro} · kernel {s.kernel}")
    print("-" * 72)

    total_sys = total_proc = total_render = 0.0
    for i in range(args.ticks):
        t0 = time.perf_counter()
        s.sample_system()
        t1 = time.perf_counter()
        s.sample_processes()
        t2 = time.perf_counter()
        for k in table.ops:
            table.ops[k] = 0
        table.render(s.procs, "", False)
        t3 = time.perf_counter()
        total_sys += (t1 - t0)
        total_proc += (t2 - t1)
        total_render += (t3 - t2)
        if i == 0:
            cats = {"app": 0, "background": 0, "system": 0}
            for p in s.procs:
                cats[p.category] = cats.get(p.category, 0) + 1
            print(f"proses     : {len(s.procs)}  (app {cats['app']}, "
                  f"background {cats['background']}, system {cats['system']})")
            print(f"baris tabel: {len(table.rows)} (grup+header, System disembunyikan)")
        print(f"tick {i + 1:2d}: system {1000*(t1-t0):5.2f} ms | proses {1000*(t2-t1):5.2f} ms "
              f"| render {1000*(t3-t2):5.2f} ms | ops {table.ops}")

    # uji expand 3 grup teratas
    groups = [r for r in table.rows if r[0] == "group"][:3]
    for g in groups:
        table.expanded.add(g[1])
    for k in table.ops:
        table.ops[k] = 0
    t0 = time.perf_counter()
    table.render(s.procs, "", False)
    t1 = time.perf_counter()
    print("-" * 72)
    print(f"expand {len(groups)} grup: {1000*(t1-t0):5.2f} ms, baris {len(table.rows)}, ops {table.ops}")

    # uji update tanpa perubahan (idempoten -> harus 0 insert/delete)
    for k in table.ops:
        table.ops[k] = 0
    table.render(s.procs, "", False)
    zero = table.ops["insert"] == table.ops["delete"] == table.ops["move"] == 0
    print(f"render ulang identik: ops {table.ops}  -> {'OK (0 insert/delete/move)' if zero else 'PERIKSA!'}")

    # uji search
    t0 = time.perf_counter()
    table.render(s.procs, "firefox", False)
    t1 = time.perf_counter()
    print(f"search 'firefox': {1000*(t1-t0):5.2f} ms, {len(table.rows)} baris")

    # uji sort by memory
    table.sort_key, table.sort_desc = "mem", True
    table.render(s.procs, "", False)
    table.sort_key, table.sort_desc = "name", False
    table.render(s.procs, "", False)
    table.sort_key, table.sort_desc = "cpu", True
    table.render(s.procs, "", False)
    print("sort mem/name/cpu: OK")

    print("-" * 72)
    n = args.ticks
    avg = (total_sys + total_proc + total_render) / n * 1000
    print(f"Rata-rata per tick : {avg:.2f} ms  "
          f"(system {1000*total_sys/n:.2f} + proses {1000*total_proc/n:.2f} + "
          f"render {1000*total_render/n:.2f})")
    own = 0
    for line in nano.read("/proc/self/status").splitlines():
        if line.startswith("VmRSS:"):
            own = int(line.split()[1]) * 1024
    print(f"RSS proses uji     : {nano.fmt_bytes(own)} (tanpa Tk; Tk menambah ±10-15 MB)")
    print("\nSELFTEST SELESAI — semua fungsi model berjalan tanpa error.")


if __name__ == "__main__":
    main()
