#!/bin/sh
# Builds tilibs (pinned commit) and the tiusb tool into validation/usb/build (git-ignored).
# Needs: brew install cmake ninja libarchive glib libusb pkgconf
set -eu
cd "$(dirname "$0")"; U=$PWD; B=$U/build; mkdir -p "$B"
TILIBS_COMMIT=6dba390
[ -d "$B/tilibs" ] || git clone https://github.com/debrouxl/tilibs.git "$B/tilibs"
git -C "$B/tilibs" fetch -q --depth 1 origin "$TILIBS_COMMIT" 2>/dev/null || true
git -C "$B/tilibs" checkout -q "$TILIBS_COMMIT"
export PKG_CONFIG_PATH=/opt/homebrew/opt/libarchive/lib/pkgconfig
cmake -S "$B/tilibs" -B "$B/tilibs-build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_NLS=OFF >/dev/null
cmake --build "$B/tilibs-build" >/dev/null
T=$B/tilibs; L=$B/tilibs-build
I=""; R=""
for lib in ticonv tifiles ticables ticalcs; do
  I="$I -I$T/lib$lib/trunk/src -I$L/lib$lib/trunk"; R="$R -L$L/lib$lib/trunk -Wl,-rpath,$L/lib$lib/trunk"
done
cc -O2 -Wall -o "$B/tiusb" "$U/tiusb.c" $I $R -lticalcs2 -lticables2 -ltifiles2 -lticonv $(pkg-config --cflags --libs glib-2.0)
echo "built $B/tiusb"
