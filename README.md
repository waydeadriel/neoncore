# NeonCore

A futuristic, HUD-style desktop for **KDE Plasma 6**. It covers everything from the boot splash and mouse cursor to a full-screen command deck on the desktop, all in one neon cyan and magenta design language.

| Component | What it is |
|---|---|
| **Command deck** (`org.neoncore.deck`) | Full-screen desktop HUD: a launcher core, analog and digital clocks, a holographic shader globe, a radial calendar, gauges and live graphs, quick places, a search runner, an app strip and web-app shortcuts. Hover effects throughout, with a glitch/scan boot sequence on login and wake |
| **Plexus wallpaper** (`org.neoncore.plexus`) | Slowly drifting network of nodes over a GPU gas-nebula shader |
| **Live wallpaper** (`org.neoncore.live`) | Alternative: a slideshow of your own images with matrix rain, scanlines and Ken Burns motion |
| **Top bar** (`org.neoncore.topbar`, `.launcher`, `.pager`) | HUD strip with launcher, desktop switcher and status readouts; restyled global menu and system tray |
| **Dock** (`org.neoncore.dock`) | Bottom task manager / launcher dock |
| **Window decoration** (`org.neoncore.decoration`) | C++ KDecoration3 plugin: chamfered HUD frame with a slanted tab |
| **KWin effects** | `neoncore_random` (randomised window open/close animations), `neoncore_cascade` (desktop-switch animation) |
| **Splash screen** | `org.neoncore.splash` boot screen |
| **Icons** | `NeonCore` chamfered neon icon theme (falls back to candy-icons, then Breeze Dark) |
| **Cursor** | `NeonCore-HUD-Cursor`, drawn from scratch |
| **Styles** | Plasma style, colour scheme, Kvantum theme, Konsole profile, Kate/KWrite editor theme, fastfetch config |

> Screenshots: see [`plasma/look-and-feel/org.neoncore.splash/contents/previews/splash.png`](plasma/look-and-feel/org.neoncore.splash/contents/previews/splash.png) for the splash screen.

---

## Requirements

- **KDE Plasma 6** (developed on Plasma 6.3, Qt 6.8, Wayland). X11 works as well, but the effects are tuned for Wayland.
- A Debian-based distro for the one-line dependency install (Debian 13, Ubuntu 25.04+, Kali, Parrot 7, KDE neon …). Other distros work too: see [Other distributions](#other-distributions).
- About 60 MB of disk space. The fonts and the candy-icons fallback are downloaded during install.
- A GPU with OpenGL / Vulkan. The deck and wallpaper use small shaders. Integrated Intel graphics is fine.

## Quick install

```bash
git clone https://github.com/waydeadriel/neoncore.git
cd neoncore
./install.sh --deps        # installs the packages with apt, then NeonCore itself
```

Run it **from inside your Plasma session** (not over SSH or a TTY), as your normal user, not root. The installer asks for your sudo password twice: once for `apt`, and once to copy the window decoration into the system Qt plugin directory.

When it finishes, **log out and back in**. That loads the window decoration and the cursor everywhere, and shows the splash screen.

### Installer options

| Option | Effect |
|---|---|
| `--deps` | Install the required packages with `apt` first |
| `--no-decoration` | Skip the C++ window decoration (no build tools or sudo needed) |
| `--no-layout` | Keep your own panels and widgets; only install and apply the themes |
| `--keep-desktop-icons` | Keep your desktop files visible (by default they are hidden behind the deck) |
| `--no-fonts` | Don't download fonts (install them yourself, see [Fonts](#fonts)) |
| `--no-candy` | Don't download the candy-icons fallback theme |
| `-y` | Don't ask for confirmation |

> ⚠️ Without `--no-layout`, the installer **replaces your panels and desktop widgets**. Your previous configuration is backed up to `~/.config/neoncore-backup/<timestamp>/`, and `./uninstall.sh` restores it.

### Installing the dependencies yourself

These are the commands `--deps` runs:

```bash
sudo apt update
sudo apt install -y \
  plasma-workspace plasma-desktop kwin-wayland ksystemstats \
  qml6-module-qtquick-effects qml6-module-qtquick-shapes qml6-module-qtquick-controls \
  qml6-module-qtquick-layouts qml6-module-qtquick-window qml6-module-qt5compat-graphicaleffects \
  qml6-module-qt-labs-folderlistmodel qml6-module-org-kde-kirigami qml6-module-org-kde-ksysguard \
  qml6-module-org-kde-plasma-plasma5support qml6-module-org-kde-ksvg qml6-module-org-kde-kitemmodels \
  qml6-module-org-kde-coreaddons qml6-module-org-kde-kwindowsystem qml6-module-org-kde-kcmutils \
  qml6-module-org-kde-kquickcontrols qml6-module-org-kde-kquickcontrolsaddons \
  qt-style-kvantum qdbus-qt6 libkf6config-bin network-manager wireplumber libgtk-3-bin xdg-utils \
  kde-spectacle konsole fastfetch git curl unzip fontconfig python3

# only for the window decoration (C++ build)
sudo apt install -y cmake extra-cmake-modules g++ qt6-base-dev libkf6coreaddons-dev libkdecorations3-dev
```

What each group is for:

| Package(s) | Used by |
|---|---|
| `plasma-workspace`, `plasma-desktop`, `kwin-wayland` | The desktop itself, task manager models (dock), kicker models (launcher), pager |
| `ksystemstats`, `qml6-module-org-kde-ksysguard` | CPU / RAM / NET / SSD graphs and the deck's gauges |
| `qml6-module-qtquick-*`, `qml6-module-qt5compat-graphicaleffects`, `qml6-module-org-kde-*` | QML modules the widgets import (effects, shapes, Kirigami…) |
| `qt-style-kvantum` | The NeonCore application style (translucent glass widgets) |
| `qdbus-qt6`, `libkf6config-bin` | Installer and widgets (`qdbus6`, `kwriteconfig6`) |
| `network-manager` | Network readouts (`nmcli`) |
| `wireplumber` | Volume readout and control (`wpctl`) |
| `libgtk-3-bin`, `xdg-utils` | Launching apps and opening folders and URLs (`gtk-launch`, `xdg-open`) |
| `kde-spectacle` | The deck's screenshot button |
| `fastfetch` | Optional terminal greeter |

### Other distributions

These are untested, but the package names are the equivalents. Install them, then run `./install.sh` without `--deps`.

**Arch / Manjaro / EndeavourOS**
```bash
sudo pacman -S --needed plasma-meta ksystemstats libksysguard qt6-declarative qt6-5compat kirigami \
  kvantum qt6-tools networkmanager wireplumber gtk3 xdg-utils spectacle konsole fastfetch git curl unzip python
sudo pacman -S --needed cmake extra-cmake-modules base-devel kdecoration kcoreaddons   # decoration
```

**Fedora**
```bash
sudo dnf install plasma-workspace plasma-desktop ksystemstats libksysguard qt6-qtdeclarative qt6-qt5compat \
  kf6-kirigami kvantum qt6-qttools NetworkManager wireplumber gtk3 xdg-utils spectacle konsole fastfetch git curl unzip python3
sudo dnf install cmake extra-cmake-modules gcc-c++ qt6-qtbase-devel kf6-kcoreaddons-devel kdecoration-devel   # decoration
```

**openSUSE Tumbleweed**
```bash
sudo zypper install plasma6-workspace plasma6-desktop ksystemstats6 libKSysGuard6 qt6-declarative-imports \
  qt6-qt5compat-imports kvantum-qt6 qt6-tools-qdbus NetworkManager wireplumber gtk3-tools xdg-utils spectacle konsole fastfetch git curl unzip python3
sudo zypper install cmake kf6-extra-cmake-modules gcc-c++ qt6-base-devel kf6-kcoreaddons-devel kdecoration6-devel   # decoration
```

---

## Uninstall

```bash
./uninstall.sh              # restore the backed-up settings and remove all NeonCore files
./uninstall.sh --keep-files # restore settings only
```

Log out and back in afterwards.

---

## Manual / partial install

Every component is a normal KDE package, so you can install only the parts you want. Paths are relative to the repo:

| Component | Copy to | Activate |
|---|---|---|
| `plasma/plasmoids/*` | `~/.local/share/plasma/plasmoids/` | Right-click desktop or panel → *Add Widgets* → search "NeonCore" |
| `plasma/overrides/*` (restyled global menu and system monitor) | `~/.local/share/plasma/plasmoids/` | Replaces the stock widget for your user |
| `plasma/wallpapers/*` | `~/.local/share/plasma/wallpapers/` | Desktop → *Configure Desktop and Wallpaper* → *NeonCore Plexus* |
| `plasma/look-and-feel/org.neoncore.splash` | `~/.local/share/plasma/look-and-feel/` | System Settings → *Colors & Themes* → *Splash Screen* |
| `plasma/desktoptheme/NeonCore` | `~/.local/share/plasma/desktoptheme/` | `plasma-apply-desktoptheme NeonCore` |
| `color-schemes/NeonCore.colors` | `~/.local/share/color-schemes/` | `plasma-apply-colorscheme NeonCore` |
| `icons/NeonCore` | `~/.local/share/icons/` | System Settings → *Icons* |
| `icons/NeonCore-HUD-Cursor` | `~/.local/share/icons/` | `plasma-apply-cursortheme NeonCore-HUD-Cursor` |
| `kvantum/NeonCore` | `~/.config/Kvantum/` | `kvantummanager --set NeonCore`, then System Settings → *Application Style* → *kvantum* |
| `kwin/effects/*` | `~/.local/share/kwin/effects/` | System Settings → *Window Management* → *Desktop Effects* |
| `kwin/decoration` | build, see below | System Settings → *Window Decorations* → *NeonCore* |
| `konsole/*` | `~/.local/share/konsole/` | Konsole → *Settings* → *Manage Profiles* → *Neon* |
| `kate/NeonCore.theme` | `~/.local/share/org.kde.syntax-highlighting/themes/` | Kate → *Settings* → *Color Themes* |
| `fastfetch/*` | `~/.config/fastfetch/` | `fastfetch -c neoncore` |

After copying widgets or wallpapers, restart the shell with `systemctl --user restart plasma-plasmashell`.

### Window decoration

KWin only loads decoration plugins from the system Qt plugin directory, so this one step needs root:

```bash
cd kwin/decoration
./build.sh        # cmake build, then sudo install into $(qtpaths6 --query QT_INSTALL_PLUGINS)/org.kde.kdecoration3/
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library org.neoncore.decoration
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize None
```

Then log out and back in. A running KWin keeps the old plugin in memory. Rebuild after a major Plasma upgrade, because the plugin is tied to the KDecoration3 ABI.

### Layout only

To rebuild the NeonCore panels and desktop widgets on an existing install:

```bash
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
  "$(sed -e "s|__HOME__|$HOME|g" -e 's|__HIDE_ICONS__|true|' layout/layout.js)"
systemctl --user stop plasma-plasmashell
python3 layout/fixup.py 1920x1080      # your LOGICAL resolution: pixels ÷ display scale
systemctl --user start plasma-plasmashell
```

Plasma ignores widget positions set from scripts, which is why `fixup.py` writes them while the shell is stopped.

### Fonts

The installer downloads these into `~/.local/share/fonts/neoncore/`. All are under the SIL Open Font License.

| Font | Role | Source |
|---|---|---|
| Exo 2 | UI text | [Google Fonts](https://fonts.google.com/specimen/Exo+2) |
| Orbitron | Titles, window captions | [Google Fonts](https://fonts.google.com/specimen/Orbitron) |
| JetBrains Mono | Monospace, terminal | [Google Fonts](https://fonts.google.com/specimen/JetBrains+Mono) |
| Rajdhani | Deck labels | [Google Fonts](https://fonts.google.com/specimen/Rajdhani) |
| Share Tech Mono | Deck readouts | [Google Fonts](https://fonts.google.com/specimen/Share+Tech+Mono) |
| DSEG7 Classic | Seven-segment clock | [keshikan/DSEG](https://github.com/keshikan/DSEG) |

---

## Using the deck

- **Core** (centre): click it to open the application launcher. The four satellite buttons open music (VLC), files (Dolphin), the terminal (Konsole) and System Settings.
- **Places** (left): Home, Desktop, Documents, Downloads, Pictures, Projects. They open in your file manager.
- **App strip** (right): a fixed set of apps (Dolphin, Chrome, Firefox, Konsole …). Apps you don't have installed simply won't launch.
- **Web apps**: Telegram, WhatsApp, GitHub, YouTube and Instagram. Each opens the installed desktop app if you have one (Chrome/Edge "install as app" works), otherwise the website.
- **Search**: type a query and press Enter to open it in KRunner.
- **Calendar**: hover a day for a countdown, use the arrows to change month, and click **TODAY** to jump back.
- The graphs on the right are standard *System Monitor* widgets. Right-click → *Configure* to change sensors.

Edit `plasma/plasmoids/org.neoncore.deck/contents/ui/main.qml` to change the places, the web apps or the satellite apps. Search for `PROJECTS` (places), `webCol` (web apps), `CHROME` (app strip) or `CONTROL PANEL` (satellites). Then reinstall the widget and restart plasmashell.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Widgets show "could not be loaded" | A QML module is missing. Run `journalctl --user -b \| grep -i neoncore` to see which import failed, then install the matching `qml6-module-…` package |
| Desktop widgets are in the wrong place or sized wrong | Re-run the [layout steps](#layout-only) with your logical resolution |
| Window decoration not listed | It must be in the system plugin dir: `ls $(qtpaths6 --query QT_INSTALL_PLUGINS)/org.kde.kdecoration3/`. Log out and back in after installing |
| Decoration fails to load after a Plasma upgrade | Rebuild: `cd kwin/decoration && ./build.sh` |
| Apps aren't translucent or themed | Check System Settings → *Application Style* is **kvantum** and `kvantummanager` shows NeonCore. GTK, Electron and browser apps get translucency from the KWin rule `neoncore-glass` instead |
| High CPU use | The deck and wallpaper animate at 30 fps. On laptops on battery, CPU readings look inflated because the clock speed drops. To reduce load, switch to a static wallpaper or remove the deck |
| Missing icons | Install candy-icons (`git clone https://github.com/EliverLara/candy-icons ~/.local/share/icons/candy-icons`). NeonCore falls back to it, then to Breeze Dark |
| Cursor reverts in some apps | Log out and back in. Flatpak apps also need `flatpak override --user --filesystem=~/.local/share/icons:ro` |

---

## Rebuilding the assets

The `tools/` directory contains the generators that produced the icons, cursor, logo and textures. You only need them to change the artwork. They need `python3-cairo` and `python3-pil`; `globe_blender.py` needs Blender.

| Script | Produces |
|---|---|
| `neonicons.py OUT_DIR` | The NeonCore icon theme (with `neonglyphs.py`, `neondetail.py`, `neonactions.py`) |
| `neontray_hud.py [DIR]` | Tray and status icons |
| `neoncursors.py OUT_DIR [--preview PNG]` | The HUD cursor theme |
| `blackarc.py` | The logo (SVG) |
| `logo2ansi.py` | The fastfetch ANSI logo |
| `globetex.py LAND.geojson OUT.png` | The globe texture, from [Natural Earth](https://www.naturalearthdata.com/) 110m land (public domain) |
| `rainstrips.py` | Matrix-rain strips for the live wallpaper |
| `genwall*.py` | Static futuristic wallpapers |

The shaders are precompiled (`*.frag.qsb`). After editing a `.frag`, recompile it with Qt's shader baker (`qt6-shader-baker` on Debian):

```bash
/usr/lib/qt6/bin/qsb --glsl "100 es,120,150" --hlsl 50 --msl 12 -o gas.frag.qsb gas.frag
```

---

## Credits & licences

- **NeonCore** code and artwork: [GPL-3.0](LICENSE).
- **Plasma style** (`plasma/desktoptheme/NeonCore`): derived from [Sweet](https://github.com/EliverLara/Sweet) by Eliver Lara, CC BY-SA 4.0. See its `NOTICE.md` and `LICENSE/`.
- **Kvantum theme**: based on Sweet-Mars by Eliver Lara.
- **Restyled global menu and system monitor** (`plasma/overrides`): modified copies of KDE Plasma widgets, GPL-2.0-or-later / LGPL. Changes are marked `NeonCore` in the source.
- **Fonts**: downloaded at install time, not redistributed. SIL OFL 1.1.
- **Globe land data**: Natural Earth, public domain.
- **Fallback icons**: [candy-icons](https://github.com/EliverLara/candy-icons) by Eliver Lara, GPL-3.0, downloaded at install time.
