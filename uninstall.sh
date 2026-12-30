#!/usr/bin/env bash
# Remove NeonCore and restore the settings saved by install.sh.
#
#   ./uninstall.sh               restore the most recent backup and remove the NeonCore files
#   ./uninstall.sh --keep-files  restore settings only
set -euo pipefail

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
KEEP_FILES=0
[ "${1:-}" = "--keep-files" ] && KEEP_FILES=1

say()  { printf '\033[38;2;0;229;255m::\033[0m %s\n' "$*"; }
warn() { printf '\033[38;2;255;176;46m!!\033[0m %s\n' "$*"; }

LATEST="$(cat "$CONF/neoncore-backup/latest" 2>/dev/null || true)"
BACKUP="$CONF/neoncore-backup/$LATEST"

if [ -n "$LATEST" ] && [ -d "$BACKUP" ]; then
    say "restoring settings from $BACKUP"
    systemctl --user stop plasma-plasmashell 2>/dev/null || true
    (cd "$BACKUP" && find . -type f ! -name .created -print0 | while IFS= read -r -d '' f; do mkdir -p "$CONF/$(dirname "$f")"; cp -a "$f" "$CONF/$f"; done)
    # settings files that did not exist before NeonCore was installed
    [ -f "$BACKUP/.created" ] && while IFS= read -r f; do rm -f "$CONF/$f"; done < "$BACKUP/.created"
    systemctl --user start plasma-plasmashell 2>/dev/null || (setsid plasmashell >/dev/null 2>&1 &)
else
    warn "no backup found; switching back to the Breeze defaults"
    plasma-apply-colorscheme BreezeDark >/dev/null 2>&1 || true
    plasma-apply-desktoptheme breeze-dark >/dev/null 2>&1 || true
    plasma-apply-cursortheme breeze_cursors >/dev/null 2>&1 || true
    kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.breeze
    kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle Breeze
    kwriteconfig6 --file ksplashrc --group KSplash --key Theme org.kde.breeze.desktop
fi
qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

if [ "$KEEP_FILES" = 0 ]; then
    say "removing NeonCore files"
    rm -rf "$DATA"/plasma/plasmoids/org.neoncore.* "$DATA"/plasma/wallpapers/org.neoncore.* \
           "$DATA/plasma/look-and-feel/org.neoncore.splash" "$DATA/plasma/desktoptheme/NeonCore" \
           "$DATA/icons/NeonCore" "$DATA/icons/NeonCore-HUD-Cursor" "$HOME/.icons/NeonCore-HUD-Cursor" \
           "$DATA/color-schemes/NeonCore.colors" "$CONF/Kvantum/NeonCore" "$DATA"/kwin/effects/neoncore_* \
           "$DATA/konsole/Neon.profile" "$DATA/konsole/NeonCore.colorscheme" \
           "$DATA/org.kde.syntax-highlighting/themes/NeonCore.theme" "$DATA/neoncore" "$DATA/fonts/neoncore" \
           "$CONF/fastfetch/neoncore.jsonc" "$CONF/fastfetch/blackarc-logo.txt" "$CONF/fastfetch/neoncore-logo.txt"
    # the restyled global menu and system monitor are user copies of stock widgets; remove them
    # only if they are ours, so the stock versions come back
    for o in org.kde.plasma.appmenu org.kde.plasma.systemmonitor; do
        grep -qs NeonCore "$DATA/plasma/plasmoids/$o/contents/ui/"*.qml && rm -rf "$DATA/plasma/plasmoids/$o"
    done
    DEC="$(qtpaths6 --query QT_INSTALL_PLUGINS 2>/dev/null)/org.kde.kdecoration3/org.neoncore.decoration.so"
    if [ -f "$DEC" ]; then
        say "removing the window decoration (sudo)"
        sudo rm -f "$DEC" || warn "remove $DEC manually"
    fi
fi
say "done. Log out and back in to finish."
