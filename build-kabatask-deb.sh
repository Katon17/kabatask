#!/bin/sh
# build-kabatask-deb.sh — bikin paket .deb untuk KabaTask.
# Pakai: ./build-kabatask-deb.sh [arch]   (default: arch mesin ini)
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ARCH="${1:-$(dpkg --print-architecture)}"
# Versi diambil dari SATU sumber kebenaran: src/kabatask.py
VER=$(sed -n 's/^VERSION *= *"\([0-9][0-9.]*\)".*/\1/p' "$HERE/src/kabatask.py" | head -1)
if [ -z "$VER" ]; then
  echo "GAGAL: tidak menemukan baris VERSION = \"x.y.z\" di src/kabatask.py" >&2
  exit 1
fi
if [ -n "$PH_VER" ]; then
  VER="$PH_VER"
fi
STAGE=$(mktemp -d)

mkdir -p "$STAGE/DEBIAN" \
         "$STAGE/usr/bin" \
         "$STAGE/usr/share/kabatask" \
         "$STAGE/usr/share/applications" \
         "$STAGE/usr/share/doc/kabatask"

# semua ukuran ikon masuk hicolor (16..512) + versi SVG
for sz in 16 22 24 32 48 64 128 256 512; do
    mkdir -p "$STAGE/usr/share/icons/hicolor/${sz}x${sz}/apps"
    install -m 0644 "$HERE/pkg/icon${sz}.png" \
        "$STAGE/usr/share/icons/hicolor/${sz}x${sz}/apps/io.github.kabako.kabatask.png"
done
mkdir -p "$STAGE/usr/share/icons/hicolor/scalable/apps"
install -m 0644 "$HERE/pkg/kabatask.svg" \
    "$STAGE/usr/share/icons/hicolor/scalable/apps/io.github.kabako.kabatask.svg"

install -m 0644 "$HERE/src/kabatask.py" "$STAGE/usr/share/kabatask/kabatask.py"
install -m 0755 "$HERE/pkg/kabatask" "$STAGE/usr/bin/kabatask"
install -m 0644 "$HERE/pkg/io.github.kabako.kabatask.desktop" "$STAGE/usr/share/applications/"
[ -f "$HERE/README.md" ] && install -m 0644 "$HERE/README.md" "$STAGE/usr/share/doc/kabatask/README.md"

cat > "$STAGE/DEBIAN/control" <<CONTROL
Package: kabatask
Version: $VER
Section: utils
Priority: optional
Architecture: $ARCH
Maintainer: Katon Bagaskoro
Depends: python3 (>= 3.8), python3-tk
Homepage: https://saweria.co/kabako
Description: Task manager ringan (Tkinter, tanpa GTK4/PyGObject)
 KabaTask adalah task manager minimal yang hanya memakai Python stdlib:
 tkinter + pembacaan /proc langsung. Tanpa PyGObject, cairo, GTK4, atau subprocess.
 Dirancang untuk laptop 2-core seperti ThinkPad X270 (target RSS <35 MB).
 Menampilkan proses per aplikasi, Performance (CPU/Memory/Disk/Wi-Fi/GPU),
 dan detail CPU/GPU dari /proc dan /sys.
 .
 Dibuat oleh Katon Bagaskoro. Lisensi MIT.
CONTROL

cat > "$STAGE/DEBIAN/postinst" <<'POST'
#!/bin/sh
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database -q /usr/share/applications >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t /usr/share/icons/hicolor >/dev/null 2>&1 || true
fi
if command -v xdg-icon-resource >/dev/null 2>&1; then
    xdg-icon-resource forceupdate --theme hicolor >/dev/null 2>&1 || true
fi
exit 0
POST
chmod 0755 "$STAGE/DEBIAN/postinst"

# konflik & menggantikan paket lama (procharbor-nano) supaya tidak dobel
cat > "$STAGE/DEBIAN/conflicts" <<'CONF'
Conflicts: procharbor-nano
Replaces: procharbor-nano
Provides: procharbor-nano
CONF

OUT="$HERE/kabatask_${VER}_${ARCH}.deb"
dpkg-deb --root-owner-group -Zxz --build "$STAGE" "$OUT" >/dev/null
rm -rf "$STAGE"
echo "selesai: $OUT"
dpkg-deb -I "$OUT" | sed -n '2,14p'
