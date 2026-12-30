#!/usr/bin/env bash
# Build the NeonCore window decoration and install it into Qt's plugin directory (needs sudo).
# KWin only loads decorations from the system plugin path, so a user-local copy is not enough.
# After installing, log out and back in (a running KWin keeps the old copy loaded).
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
BUILD="${BUILD_DIR:-$SRC/build}"
cmake -S "$SRC" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release
cmake --build "$BUILD" -j"$(nproc)" --target org.neoncore.decoration
PLUGINS="$(qtpaths6 --query QT_INSTALL_PLUGINS 2>/dev/null || qmake6 -query QT_INSTALL_PLUGINS)"
DEST="$PLUGINS/org.kde.kdecoration3/org.neoncore.decoration.so"
echo "installing $DEST"
sudo install -Dm755 "$BUILD/org.neoncore.decoration.so" "$DEST"
