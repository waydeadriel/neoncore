#!/usr/bin/env bash
# NeonCore installer for KDE Plasma 6.
#
#   ./install.sh                 install everything for the current user (asks before using sudo)
#   ./install.sh --deps          also install the required Debian/Ubuntu packages with apt
#   ./install.sh --help          all options
#
# Everything goes into your home directory except the window decoration, which KWin only loads
# from the system Qt plugin directory (one sudo step). Your current settings are backed up first;
# ./uninstall.sh restores them.
set -euo pipefail

REPO="$(cd "$(dirname "$0")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$CONF/neoncore-backup/$STAMP"

WITH_DEPS=0; WITH_DECORATION=1; WITH_LAYOUT=1; WITH_FONTS=1; WITH_CANDY=1; HIDE_ICONS=true; ASSUME_YES=0

usage() {
    cat <<EOF
NeonCore installer

  --deps               install required packages with apt (Debian, Ubuntu, Parrot, Kali, Mint...)
  --no-decoration      skip building/installing the C++ window decoration (no sudo needed then)
  --no-layout          keep your panels and desktop widgets (only install and apply the themes)
  --keep-desktop-icons keep the files on your desktop visible (the deck's place buttons replace them by default)
  --no-fonts           don't download the fonts (install them yourself, see README)
  --no-candy           don't download candy-icons (fallback icons for names NeonCore doesn't draw)
  -y, --yes            don't ask for confirmation
  -h, --help           this help
EOF
}

for a in "$@"; do
    case "$a" in
        --deps) WITH_DEPS=1 ;;
        --no-decoration) WITH_DECORATION=0 ;;
        --no-layout) WITH_LAYOUT=0 ;;
        --keep-desktop-icons) HIDE_ICONS=false ;;
        --no-fonts) WITH_FONTS=0 ;;
        --no-candy) WITH_CANDY=0 ;;
        -y|--yes) ASSUME_YES=1 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "unknown option: $a"; usage; exit 1 ;;
    esac
done

say()  { printf '\033[38;2;0;229;255m::\033[0m %s\n' "$*"; }
warn() { printf '\033[38;2;255;176;46m!!\033[0m %s\n' "$*"; }
die()  { printf '\033[38;2;255;74;74mxx\033[0m %s\n' "$*"; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

# ------------------------------------------------------------------ dependencies
RUNTIME_PKGS=(
    plasma-workspace plasma-desktop kwin-wayland ksystemstats
    qml6-module-qtquick-effects qml6-module-qtquick-shapes qml6-module-qtquick-controls
    qml6-module-qtquick-layouts qml6-module-qtquick-window qml6-module-qt5compat-graphicaleffects
    qml6-module-qt-labs-folderlistmodel qml6-module-org-kde-kirigami qml6-module-org-kde-ksysguard
    qml6-module-org-kde-plasma-plasma5support qml6-module-org-kde-ksvg qml6-module-org-kde-kitemmodels
    qml6-module-org-kde-coreaddons qml6-module-org-kde-kwindowsystem qml6-module-org-kde-kcmutils
    qml6-module-org-kde-kquickcontrols qml6-module-org-kde-kquickcontrolsaddons
    qt-style-kvantum qdbus-qt6 libkf6config-bin network-manager wireplumber libgtk-3-bin xdg-utils
    kde-spectacle konsole fastfetch git curl unzip fontconfig python3
)
BUILD_PKGS=(cmake extra-cmake-modules g++ qt6-base-dev libkf6coreaddons-dev libkdecorations3-dev)

if [ "$WITH_DEPS" = 1 ]; then
    have apt-get || die "--deps uses apt; install the packages listed in README.md with your package manager"
    PKGS=("${RUNTIME_PKGS[@]}")
    [ "$WITH_DECORATION" = 1 ] && PKGS+=("${BUILD_PKGS[@]}")
    say "installing packages (sudo apt-get install)"
    sudo apt-get update
    sudo apt-get install -y "${PKGS[@]}"
fi

# ------------------------------------------------------------------ sanity checks
have plasmashell || die "KDE Plasma is not installed"
PLASMA_VER="$(plasmashell --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+' | head -1)"
case "$PLASMA_VER" in 6.*) ;; *) die "Plasma 6 is required (found: ${PLASMA_VER:-unknown})" ;; esac
for t in kwriteconfig6 qdbus6 python3; do have "$t" || die "missing '$t' — run ./install.sh --deps or see README.md"; done

if [ "$ASSUME_YES" = 0 ]; then
    echo
    echo "NeonCore will install into $DATA and apply itself to your Plasma session."
    [ "$WITH_LAYOUT" = 1 ] && echo "Your panels and desktop widgets will be REPLACED (a backup is kept in $BACKUP)."
    [ "$WITH_DECORATION" = 1 ] && echo "The window decoration needs sudo to install into the Qt plugin directory."
    read -r -p "Continue? [y/N] " ans
    case "$ans" in y|Y|yes) ;; *) echo "aborted"; exit 1 ;; esac
fi

# ------------------------------------------------------------------ backup
say "backing up current settings to $BACKUP"
mkdir -p "$BACKUP"
for f in kdeglobals kwinrc plasmarc ksplashrc kcminputrc konsolerc katerc kwriterc kwinrulesrc \
         plasma-org.kde.plasma.desktop-appletsrc plasmashellrc Kvantum/kvantum.kvconfig \
         gtk-3.0/settings.ini gtk-4.0/settings.ini fastfetch/config.jsonc; do
    if [ -f "$CONF/$f" ]; then mkdir -p "$BACKUP/$(dirname "$f")"; cp -a "$CONF/$f" "$BACKUP/$f"
    else echo "$f" >> "$BACKUP/.created"; fi
done
echo "$STAMP" > "$CONF/neoncore-backup/latest"

# ------------------------------------------------------------------ files
copy() { mkdir -p "$2"; rm -rf "${2:?}/$(basename "$1")"; cp -a "$1" "$2/"; }
say "installing files"
for d in "$REPO"/plasma/plasmoids/*;  do copy "$d" "$DATA/plasma/plasmoids"; done
for d in "$REPO"/plasma/overrides/*;  do copy "$d" "$DATA/plasma/plasmoids"; done
for d in "$REPO"/plasma/wallpapers/*; do copy "$d" "$DATA/plasma/wallpapers"; done
copy "$REPO/plasma/look-and-feel/org.neoncore.splash" "$DATA/plasma/look-and-feel"
copy "$REPO/plasma/desktoptheme/NeonCore" "$DATA/plasma/desktoptheme"
copy "$REPO/icons/NeonCore" "$DATA/icons"
copy "$REPO/icons/NeonCore-HUD-Cursor" "$DATA/icons"
mkdir -p "$HOME/.icons"; ln -sfn "$DATA/icons/NeonCore-HUD-Cursor" "$HOME/.icons/NeonCore-HUD-Cursor"
mkdir -p "$DATA/color-schemes"; cp "$REPO/color-schemes/NeonCore.colors" "$DATA/color-schemes/"
copy "$REPO/kvantum/NeonCore" "$CONF/Kvantum"
for d in "$REPO"/kwin/effects/*; do copy "$d" "$DATA/kwin/effects"; done
mkdir -p "$DATA/konsole"; cp "$REPO"/konsole/* "$DATA/konsole/"
mkdir -p "$DATA/org.kde.syntax-highlighting/themes"; cp "$REPO/kate/NeonCore.theme" "$DATA/org.kde.syntax-highlighting/themes/"
mkdir -p "$DATA/neoncore/logo" "$DATA/neoncore/icons" "$DATA/neoncore/empty-desktop"
cp "$REPO"/logo/* "$DATA/neoncore/logo/"; cp "$REPO/extras/hud-showdesktop.svg" "$DATA/neoncore/icons/"
mkdir -p "$CONF/fastfetch"
cp "$REPO/fastfetch/neoncore.jsonc" "$REPO"/fastfetch/*.txt "$CONF/fastfetch/"

# ------------------------------------------------------------------ fonts
if [ "$WITH_FONTS" = 1 ]; then
    say "downloading fonts (Google Fonts + DSEG, all SIL Open Font License)"
    FD="$DATA/fonts/neoncore"; mkdir -p "$FD"
    GF=https://github.com/google/fonts/raw/main/ofl
    fetch() { [ -s "$FD/$2" ] || curl -fsSL "$1" -o "$FD/$2" || warn "could not download $2"; }
    fetch "$GF/exo2/Exo2%5Bwght%5D.ttf" "Exo2[wght].ttf"
    fetch "$GF/orbitron/Orbitron%5Bwght%5D.ttf" "Orbitron[wght].ttf"
    fetch "$GF/rajdhani/Rajdhani-Regular.ttf" "Rajdhani-Regular.ttf"
    fetch "$GF/rajdhani/Rajdhani-SemiBold.ttf" "Rajdhani-SemiBold.ttf"
    fetch "$GF/rajdhani/Rajdhani-Bold.ttf" "Rajdhani-Bold.ttf"
    fetch "$GF/sharetechmono/ShareTechMono-Regular.ttf" "ShareTechMono-Regular.ttf"
    fetch "$GF/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf" "JetBrainsMono[wght].ttf"
    if [ ! -s "$FD/DSEG7Classic-Regular.ttf" ]; then
        T="$(mktemp -d)"
        if curl -fsSL https://github.com/keshikan/DSEG/releases/download/v0.46/fonts-DSEG_v046.zip -o "$T/dseg.zip"; then
            unzip -qo "$T/dseg.zip" -d "$T"
            find "$T" -name 'DSEG7Classic-Regular.ttf' -o -name 'DSEG7Classic-Bold.ttf' | xargs -r -I{} cp {} "$FD/"
        else warn "could not download DSEG"; fi
        rm -rf "$T"
    fi
    fc-cache -f "$FD" >/dev/null 2>&1 || true
fi

# ------------------------------------------------------------------ candy-icons fallback
if [ "$WITH_CANDY" = 1 ] && [ ! -d "$DATA/icons/candy-icons" ] && [ ! -d /usr/share/icons/candy-icons ]; then
    say "downloading candy-icons (fallback icon theme)"
    git clone -q --depth 1 https://github.com/EliverLara/candy-icons.git "$DATA/icons/candy-icons" || warn "candy-icons download failed (Breeze Dark is used as the fallback)"
fi

# ------------------------------------------------------------------ apply themes
say "applying themes"
w() { kwriteconfig6 "$@"; }
plasma-apply-colorscheme NeonCore >/dev/null 2>&1 || warn "could not apply the colour scheme"
plasma-apply-desktoptheme NeonCore >/dev/null 2>&1 || warn "could not apply the Plasma style"
CHANGEICONS="$(ls /usr/lib/*/libexec/plasma-changeicons /usr/libexec/plasma-changeicons /usr/lib/libexec/plasma-changeicons 2>/dev/null | head -1 || true)"
rm -f "$HOME/.cache/icon-cache.kcache"
if [ -n "$CHANGEICONS" ]; then "$CHANGEICONS" NeonCore >/dev/null 2>&1 || true; else w --file kdeglobals --group Icons --key Theme NeonCore; fi
plasma-apply-cursortheme NeonCore-HUD-Cursor >/dev/null 2>&1 || warn "could not apply the cursor theme"
w --file kcminputrc --group Mouse --key cursorSize 28

w --file kdeglobals --group General --key font "Exo 2,10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group General --key menuFont "Exo 2,10,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group General --key smallestReadableFont "Exo 2,8,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group General --key toolBarFont "Orbitron,9,-1,5,500,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group General --key fixed "JetBrains Mono,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group WM --key activeFont "Orbitron,10,-1,5,600,0,0,0,0,0,0,0,0,0,0,1"
w --file kdeglobals --group KDE --key widgetStyle kvantum
w --file kdeglobals --group KDE --key AnimationDurationFactor 0.7
w --file kdeglobals --group KDE --key SmoothScroll true
mkdir -p "$CONF/Kvantum"; w --file "$CONF/Kvantum/kvantum.kvconfig" --group General --key theme NeonCore

w --file ksplashrc --group KSplash --key Engine KSplashQML
w --file ksplashrc --group KSplash --key Theme org.neoncore.splash

w --file konsolerc --group "Desktop Entry" --key DefaultProfile Neon.profile
for app in katerc kwriterc; do
    w --file $app --group KTextEditor\ Renderer --key "Auto Color Theme Selection" false
    w --file $app --group KTextEditor\ Renderer --key "Color Theme" NeonCore
done

# KWin effects: NeonCore open/close + desktop-switch animations replace the stock ones
for e in neoncore_random neoncore_cascade windowaperture blur translucency wobblywindows maximize fadingpopups slidingpopups magiclamp; do
    w --file kwinrc --group Plugins --key "${e}Enabled" true
done
for e in glide scale fade slide eyeonscreen squash; do w --file kwinrc --group Plugins --key "${e}Enabled" false; done

# glass rule for apps that ignore Kvantum translucency
if ! grep -q 'neoncore-glass' "$CONF/kwinrulesrc" 2>/dev/null; then
    n="$(kreadconfig6 --file kwinrulesrc --group General --key count 2>/dev/null || echo 0)"; n="${n:-0}"
    rules="$(kreadconfig6 --file kwinrulesrc --group General --key rules 2>/dev/null || true)"
    w --file kwinrulesrc --group General --key count $((n + 1))
    w --file kwinrulesrc --group General --key rules "${rules:+$rules,}neoncore-glass"
    G=(--file kwinrulesrc --group neoncore-glass)
    w "${G[@]}" --key Description "NeonCore glass (non-Qt apps)"
    w "${G[@]}" --key opacityactive 92;   w "${G[@]}" --key opacityactiverule 2
    w "${G[@]}" --key opacityinactive 82; w "${G[@]}" --key opacityinactiverule 2
    w "${G[@]}" --key wmclass "google-chrome|chromium|firefox|code|org.gnome.*|thunderbird|discord|spotify|electron|obsidian"
    w "${G[@]}" --key wmclasscomplete false; w "${G[@]}" --key wmclassmatch 3
fi

# ------------------------------------------------------------------ window decoration
if [ "$WITH_DECORATION" = 1 ]; then
    if have cmake && [ -n "$(find /usr -name 'KDecoration3Config.cmake' -print -quit 2>/dev/null)" ]; then
        say "building the window decoration"
        BUILD_DIR="$(mktemp -d)" "$REPO/kwin/decoration/build.sh"
        w --file kwinrc --group org.kde.kdecoration2 --key library org.neoncore.decoration
        w --file kwinrc --group org.kde.kdecoration2 --key theme ""
        w --file kwinrc --group org.kde.kdecoration2 --key BorderSize None
        w --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto false
    else
        warn "decoration skipped: build tools missing (run ./install.sh --deps, or use --no-decoration)"
    fi
fi
qdbus6 org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true

# ------------------------------------------------------------------ panels + desktop
if [ "$WITH_LAYOUT" = 1 ]; then
    say "building panels and desktop widgets"
    qdbus6 org.kde.plasmashell /PlasmaShell >/dev/null 2>&1 || die "plasmashell is not running (run the installer from inside your Plasma session)"
    script="$(sed -e "s|__HOME__|$HOME|g" -e "s|__HIDE_ICONS__|$HIDE_ICONS|g" "$REPO/layout/layout.js")"
    qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$script" >/dev/null
    sleep 3
    # logical screen size of the primary output, for placing the desktop widgets
    SIZE="$(kscreen-doctor -j 2>/dev/null | python3 -c '
import json, sys
outs = [o for o in json.load(sys.stdin)["outputs"] if o.get("enabled")]
outs.sort(key=lambda o: o.get("priority", 99))
o = outs[0]; m = [x for x in o["modes"] if x["id"] == o["currentModeId"]][0]
w, h, s = m["size"]["width"], m["size"]["height"], float(o.get("scale", 1) or 1)
if o.get("rotation") in (2, 8): w, h = h, w
print("%dx%d" % (round(w / s), round(h / s)))' 2>/dev/null || echo 1920x1080)"
    systemctl --user stop plasma-plasmashell 2>/dev/null || { kquitapp6 plasmashell 2>/dev/null || true; }
    sleep 2
    python3 "$REPO/layout/fixup.py" "$SIZE"
    systemctl --user start plasma-plasmashell 2>/dev/null || (setsid plasmashell >/dev/null 2>&1 &)
fi

echo
say "NeonCore installed."
echo "   Log out and back in to load the window decoration, cursor and splash screen everywhere."
echo "   Backup of your previous settings: $BACKUP   (restore with ./uninstall.sh)"
