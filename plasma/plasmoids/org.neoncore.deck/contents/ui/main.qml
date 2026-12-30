import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.ksysguard.sensors as Sensors
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import "Format.js" as F

// Full-screen HUD command deck. Everything is laid out in fixed 1280x720 design coordinates on
// `stage`, which is scaled to fit the screen.
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    fullRepresentation: Item {
        id: deck
        Layout.minimumWidth: 1280
        Layout.minimumHeight: 720
        Layout.preferredWidth: 1829
        Layout.preferredHeight: 1029

        HudTheme { id: t }
        Runner { id: run }

        // ---------------------------------------------------------------- live data
        Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
        Sensors.Sensor { id: temp; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 3000 }
        Sensors.Sensor { id: freq; sensorId: "cpu/cpu0/frequency"; updateRateLimit: 3000 }
        Sensors.Sensor { id: memUsed; sensorId: "memory/physical/used"; updateRateLimit: 3000 }
        Sensors.Sensor { id: memTotal; sensorId: "memory/physical/total"; updateRateLimit: 60000 }
        Sensors.Sensor { id: memPct; sensorId: "memory/physical/usedPercent"; updateRateLimit: 3000 }
        Sensors.Sensor { id: swapPct; sensorId: "memory/swap/usedPercent"; updateRateLimit: 5000 }
        Sensors.Sensor { id: down; sensorId: "network/all/download"; updateRateLimit: 2000 }
        Sensors.Sensor { id: up; sensorId: "network/all/upload"; updateRateLimit: 2000 }
        Sensors.Sensor { id: upt; sensorId: "os/system/uptime"; updateRateLimit: 30000 }
        Sensors.Sensor { id: host; sensorId: "os/system/hostname"; updateRateLimit: 600000 }
        Sensors.Sensor { id: kernel; sensorId: "os/kernel/version"; updateRateLimit: 600000 }
        Sensors.Sensor { id: osName; sensorId: "os/system/name"; updateRateLimit: 600000 }

        P5Support.DataSource { id: pm; engine: "powermanagement"; connectedSources: ["Battery", "AC Adapter"] }

        Poll { id: nm; interval: 10000; command: "nmcli -t -f TYPE,STATE connection show --active" }
        Poll { id: ips; interval: 30000; command: "ip -4 -o addr show scope global | awk '{print $2\"=\"$4}' | head -3" }
        Poll { id: disks; interval: 60000; command: "df -B1 --output=target,used,size / /boot/efi | tail -n +2" }
        Poll { id: deskInfo; interval: 600000; command: "sh -c 'd=$HOME/Desktop; n=$(find \"$d\" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l); s=$(timeout 8 du -sb \"$d\" 2>/dev/null | cut -f1); echo \"$n|${s:-0}\"'" }
        Poll { id: who; interval: 3600000; command: "id -un" }
        Poll { id: shell; interval: 3600000; command: "sh -c 'basename $(getent passwd $(id -un) | cut -d: -f7)'" }
        Poll { id: loadavg; interval: 5000; command: "cat /proc/loadavg" }
        Poll { id: procs; interval: 5000; command: "sh -c \"ps -eo comm=,%cpu= --sort=-%cpu | grep -vE '^ *(ps|sh|head|grep) ' | head -6\"" }
        Poll { id: vol; interval: 3000; command: "wpctl get-volume @DEFAULT_AUDIO_SINK@" }
        Poll { id: bri; interval: 3000; command: "sh -c 'd=/org/kde/ScreenBrightness/display0; echo $(qdbus6 org.kde.ScreenBrightness $d org.kde.ScreenBrightness.Display.Brightness) $(qdbus6 org.kde.ScreenBrightness $d org.kde.ScreenBrightness.Display.MaxBrightness)'" }

        readonly property real load: Number(cpu.value) || 0
        readonly property real tempC: Number(temp.value) || 0
        readonly property int batt: pm.data["Battery"] ? Number(pm.data["Battery"]["Percent"]) || 0 : -1
        readonly property string battState: pm.data["Battery"] ? pm.data["Battery"]["State"] || "" : ""
        readonly property bool ac: pm.data["AC Adapter"] ? pm.data["AC Adapter"]["Plugged in"] === true : false
        readonly property bool vpn: /vpn|wireguard|tun/i.test(nm.out)
        readonly property bool online: /activated/.test(nm.out)
        readonly property int level: (load > 90 || tempC > 85) ? 2 : (load > 70 || tempC > 72) ? 1 : 0
        readonly property string user: who.out || "operator"
        readonly property real volume: { const m = vol.out.match(/([0-9.]+)/); return m ? Number(m[1]) : 0 }
        readonly property bool muted: /MUTED/.test(vol.out)
        readonly property var briParts: bri.out.split(" ")
        readonly property real briMax: Number(briParts[1]) || 10000
        readonly property real brightness: Math.max(0, Math.min(1, (Number(briParts[0]) || 0) / briMax))
        readonly property var la: loadavg.out.split(" ")

        // one shared timer drives every moving part (10 fps; each repaint re-renders the desktop)
        property real spin: 0
        property real sweep: 0
        property real lon: 0
        property int tick: 0
        Timer {
            interval: 100; running: true; repeat: true
            onTriggered: {
                deck.spin = (deck.spin + 0.9) % 360;
                deck.sweep = (deck.sweep + 9) % 360;
                if (++deck.tick % 3 === 0) deck.lon = (deck.lon + 2) % 360;
            }
        }
        property date now: new Date()
        Timer { interval: 1000; running: true; repeat: true; onTriggered: deck.now = new Date() }

        // click feedback at the cursor, then the action itself
        readonly property var appNames: ({
            "org.kde.dolphin": "Files", "google-chrome": "Chrome", "firefox-selector": "Firefox", "org.kde.konsole": "Terminal",
            "com.microsoft.VSCode": "Code", "org.kde.kate": "Kate", "org.kde.kwrite": "KWrite", "org.kde.okular": "Okular",
            "org.kde.gwenview": "Gwenview", "vlc": "VLC", "gimp": "GIMP", "blender": "Blender", "libreoffice-startcenter": "LibreOffice",
            "org.kde.spectacle": "Spectacle", "org.kde.plasma-systemmonitor": "System Monitor", "Thonny": "Thonny",
            "arduino-ide": "Arduino IDE", "systemsettings": "System Settings",
            "chrome-majiogicmcnmdhhlgmkahaleckhjbmlk-Default": "Telegram", "chrome-hnpfjngllnobngcgfapefoaidbinmjnm-Default": "WhatsApp",
            "chrome-mjoklplbddabcmpepnokjaffbmgbkkgg-Default": "GitHub", "chrome-agimnkijcaahngcdmfeangaknmldooml-Default": "YouTube",
            "chrome-akpamiohjfcnimfljfndmaldlcfphjmp-Default": "Instagram", "chrome-kbdhpemeclgiggljbfcmlnmibnmolaih-Default": "Cloudflare"
        })
        function fx(name) { const pt = cursor.point.position; launchFx.fire(pt.x, pt.y, name); }
        function launch(id) { fx(appNames[id] || id); run.run("gtk-launch " + run.q(id)) }
        function launchWeb(id, url, label) { fx(appNames[id] || label); run.run("gtk-launch " + run.q(id) + " 2>/dev/null || xdg-open " + run.q(url)) }
        function open(path) {
            const p = String(path);
            fx(p === "~" ? "Home" : p.split("/").pop());
            run.run('xdg-open "' + p.replace(/^~/, "$HOME").replace(/"/g, "") + '"')
        }

        // when a window takes focus, the pending launch is done
        TaskManager.TasksModel {
            id: focusWatch
            groupMode: TaskManager.TasksModel.GroupDisabled
            filterByVirtualDesktop: false
            onActiveTaskChanged: launchFx.windowShown()
        }
        // status heat: 0 = optimal (green) .. 0.5 = yellow .. 1 = critical (red)
        readonly property real loadSev: Math.max(0, Math.min(1, (load - 40) / 55))
        readonly property real tempSev: Math.max(0, Math.min(1, (tempC - 50) / 40))
        readonly property real coreSev: Math.max(loadSev, tempSev)
        function heat(sv) {
            const g = [77, 255, 154], y = [255, 210, 63], r = [255, 74, 74];
            const a = sv < 0.5 ? g : y, b = sv < 0.5 ? y : r, f = sv < 0.5 ? sv * 2 : (sv - 0.5) * 2;
            return Qt.rgba((a[0] + (b[0] - a[0]) * f) / 255, (a[1] + (b[1] - a[1]) * f) / 255, (a[2] + (b[2] - a[2]) * f) / 255, 1);
        }
        function col(lvl) { return lvl === 2 ? t.alert : lvl === 1 ? t.warn : t.bright }

        Item {
            id: stage
            width: 1280; height: 720
            scale: Math.min(deck.width / 1280, deck.height / 720)
            transformOrigin: Item.TopLeft
            readonly property real k: scale
            Component.onCompleted: { stage.opacity = 0; bootDelay.start(); }
            Timer { id: bootDelay; interval: 300; onTriggered: { boot.start(); stage.opacity = 1; } }

            HoverHandler { id: cursor }
            Frame { theme: t }

            // ============================================================ TOP-LEFT
            Atom { x: 6; y: 6; k: stage.k; phase: deck.spin }
            Text { x: 6; y: 38; text: "ATOM"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 8; font.letterSpacing: 1 }
            Text { x: 6; y: 66; text: "SYS"; color: t.bright; font.family: t.head; font.pixelSize: 10; font.letterSpacing: 1 }

            Item {
                x: 50; y: 4; width: 92; height: 92
                ArcGauge { anchors.fill: parent; k: stage.k; value: (Number(memPct.value) || 0) / 100; thickness: 5; start: 160; span: 220 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 24; text: F.gib(memUsed.value) + " G"; color: t.bright; font.family: t.digit; font.pixelSize: 15 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 44; text: "OF " + F.gib(memTotal.value) + " G"; color: t.dim; font.family: t.mono; font.pixelSize: 7 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 64; text: "RAM"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 10; font.letterSpacing: 2 }
            }
            Column {
                x: 150; y: 26; spacing: 2
                Text { text: (deck.ac ? "AC LINE  " : "BATTERY  ") + Math.max(0, deck.batt) + "%"; color: t.bright; font.family: t.label; font.bold: true; font.pixelSize: 9 }
                Rectangle {
                    width: 64; height: 8; color: "transparent"; border.color: t.line; border.width: 0.8
                    Rectangle { x: 1.5; y: 1.5; height: 5; width: 61 * Math.max(0, deck.batt) / 100; color: deck.batt < 15 && !deck.ac ? t.alert : t.line }
                }
                Text { text: deck.battState === "Charging" ? "CHARGING" : deck.battState === "FullyCharged" ? "FULL" : "BATTERY"; color: t.dim; font.family: t.mono; font.pixelSize: 7 }
            }

            // DNA helix + dossier
            Helix { x: 262; y: 4; k: stage.k; phase: deck.spin }
            Column {
                x: 322; y: 8; spacing: 1.5
                Repeater {
                    model: [["Name", deck.user], ["Node", host.value || ""], ["System", osName.value || "Linux"], ["Kernel", String(kernel.value || "").split("-")[0]],
                            ["Shell", shell.out || "zsh"], ["Desktop", "Plasma 6"], ["Session", F.uptime(upt.value)]]
                    Row {
                        spacing: 3
                        Text { text: modelData[0] + ":"; color: t.dim; font.family: t.mono; font.pixelSize: 8; width: 34 }
                        Text { text: String(modelData[1]); color: t.bright; font.family: t.mono; font.pixelSize: 8 }
                    }
                }
            }

            // name plate + portrait
            Item {
                x: 180; y: 96; width: 150; height: 18
                Shape {
                    anchors.fill: parent
                    ShapePath {
                        strokeColor: t.line; strokeWidth: 1; fillColor: Qt.rgba(0.02, 0.06, 0.15, 0.9); joinStyle: ShapePath.MiterJoin
                        startX: 0; startY: 0
                        PathLine { x: 150; y: 0 } PathLine { x: 150; y: 18 } PathLine { x: 8; y: 18 } PathLine { x: 0; y: 10 } PathLine { x: 0; y: 0 }
                    }
                }
                Grid { x: 6; y: 4; columns: 3; spacing: 1.5; Repeater { model: 6; Rectangle { width: 2.5; height: 2.5; radius: 1.25; color: index % 2 ? t.gold : t.line } } }
                Text { x: 22; y: 2; text: deck.user.toUpperCase(); color: t.bright; font.family: t.label; font.bold: true; font.pixelSize: 11; font.letterSpacing: 1.5 }
            }

            // big percentage panel with chevrons (CPU load)
            Item {
                x: 4; y: 104; width: 170; height: 38
                Shape {
                    anchors.fill: parent
                    ShapePath {
                        strokeColor: t.gold; strokeWidth: 1.2; fillColor: Qt.rgba(0.02, 0.06, 0.15, 0.85); joinStyle: ShapePath.MiterJoin
                        startX: 0; startY: 6
                        PathLine { x: 6; y: 0 } PathLine { x: 164; y: 0 } PathLine { x: 170; y: 6 } PathLine { x: 170; y: 32 }
                        PathLine { x: 164; y: 38 } PathLine { x: 6; y: 38 } PathLine { x: 0; y: 32 } PathLine { x: 0; y: 6 }
                    }
                }
                Text { x: 10; y: 7; text: deck.load.toFixed(0) + "%"; color: t.bright; font.family: t.digit; font.pixelSize: 17 }
                Row {
                    x: 74; y: 13; spacing: 1
                    Repeater {
                        model: 12
                        Text { text: "▶"; font.pixelSize: 10; color: index < Math.round(deck.load / 100 * 12) ? (index > 9 ? t.alert : index > 7 ? t.warn : t.gold) : Qt.rgba(0.95, 0.76, 0.3, 0.18) }
                    }
                }
                Text { x: 74; y: 2; text: "CPU LOAD"; color: t.dim; font.family: t.label; font.bold: true; font.pixelSize: 7; font.letterSpacing: 1 }
            }
            // battery cells + charge chevrons
            Item {
                x: 28; y: 146; width: 136; height: 20
                Rectangle { anchors.fill: parent; color: Qt.rgba(0.02, 0.06, 0.15, 0.7); border.color: t.line; border.width: 0.8; radius: 3 }
                Text { x: 5; y: 3; text: "⚡"; color: t.gold; font.pixelSize: 11 }
                Row {
                    x: 22; y: 5; spacing: 3
                    Repeater {
                        model: 6
                        Rectangle {
                            readonly property bool lit: index < Math.ceil(Math.max(0, deck.batt) / 100 * 6)
                            width: 15; height: 10; radius: 2
                            color: lit ? (deck.batt < 20 ? t.alert : t.ok) : "transparent"
                            border.color: lit ? "transparent" : (index >= 4 ? t.alert : t.dim); border.width: 1
                        }
                    }
                }
            }
            Row {
                x: 168; y: 144; spacing: -3
                Repeater { model: 3; Text { text: "❯"; color: deck.battState === "Charging" ? t.bright : t.dim; opacity: 0.5 + index * 0.25; font.pixelSize: 20; font.bold: true } }
            }
            // gold load-average box
            Item {
                x: 232; y: 128; width: 80; height: 52
                Rectangle { anchors.fill: parent; radius: 3; color: Qt.rgba(0.30, 0.22, 0.04, 0.55); border.color: t.gold; border.width: 1 }
                Column {
                    x: 6; y: 5; spacing: 3
                    Repeater {
                        model: [["1M", deck.la[0]], ["5M", deck.la[1]], ["15M", deck.la[2]]]
                        Row {
                            spacing: 4
                            Rectangle { width: 18; height: 11; color: t.gold
                                Text { anchors.centerIn: parent; text: modelData[0]; color: "#2a1d02"; font.family: t.label; font.bold: true; font.pixelSize: 7 } }
                            Rectangle { width: 44; height: 11; color: "#fff6dc"
                                Text { anchors.right: parent.right; anchors.rightMargin: 3; anchors.verticalCenter: parent.verticalCenter; text: modelData[1] || "-"; color: "#2a1d02"; font.family: t.mono; font.pixelSize: 8 } }
                        }
                    }
                }
            }

            // teal planet
            Planet { x: 30; y: 186; k: stage.k; phase: deck.spin; tint: "#2fb7c9"; ring: true }

            // ============================================================ LEFT
            Item {
                x: 34; y: 266; width: 28; height: 28
                Rectangle { anchors.fill: parent; radius: 14; color: "transparent"; border.color: deck.muted ? t.alert : t.line; border.width: 1.2 }
                Kirigami.Icon { anchors.centerIn: parent; width: 16; height: 16; source: deck.muted ? "audio-volume-muted" : deck.volume > 0.66 ? "audio-volume-high" : deck.volume > 0.33 ? "audio-volume-medium" : "audio-volume-low" }
                MouseArea { id: h_sp; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: run.run("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle") }
                scale: h_sp.containsMouse ? 1.15 : 1
                Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            }
            // vertical volume slider
            Item {
                id: volSlider
                x: 42; y: 300; width: 12; height: 150
                property real shown: deck.volume
                Rectangle { x: 5; width: 2; height: parent.height; color: t.faint }
                Repeater { model: 11; Rectangle { x: index % 5 === 0 ? 0 : 2; y: index * 15; width: index % 5 === 0 ? 12 : 8; height: 0.8; color: t.dim } }
                Rectangle { x: 4; y: parent.height * (1 - Math.min(1, volSlider.shown)); width: 4; height: parent.height * Math.min(1, volSlider.shown); color: deck.muted ? t.dim : t.line }
                Rectangle { x: 0; y: parent.height * (1 - Math.min(1, volSlider.shown)) - 3; width: 12; height: 6; radius: 1; color: t.bright }
                MouseArea {
                    anchors.fill: parent; anchors.margins: -6; cursorShape: Qt.SizeVerCursor
                    function set(my) { volSlider.shown = Math.max(0, Math.min(1, 1 - (my - 6) / volSlider.height)) }
                    onPressed: (m) => set(m.y)
                    onPositionChanged: (m) => set(m.y)
                    onReleased: run.run("wpctl set-volume @DEFAULT_AUDIO_SINK@ " + volSlider.shown.toFixed(2))
                }
                Text { x: -2; y: parent.height + 3; text: Math.round(deck.volume * 100) + "%"; color: t.bright; font.family: t.mono; font.pixelSize: 8 }
            }
            // brightness: sun icon + vertical slider beside the volume slider
            Item {
                x: 64; y: 266; width: 28; height: 28
                Rectangle { anchors.fill: parent; radius: 14; color: "transparent"; border.color: t.gold; border.width: 1.2 }
                Kirigami.Icon { anchors.centerIn: parent; width: 16; height: 16; source: "brightness-high" }
            }
            Item {
                id: briSlider
                x: 72; y: 300; width: 12; height: 150
                property real shown: deck.brightness
                Rectangle { x: 5; width: 2; height: parent.height; color: t.faint }
                Repeater { model: 11; Rectangle { x: index % 5 === 0 ? 0 : 2; y: index * 15; width: index % 5 === 0 ? 12 : 8; height: 0.8; color: t.dim } }
                Rectangle { x: 4; y: parent.height * (1 - briSlider.shown); width: 4; height: parent.height * briSlider.shown; color: t.gold }
                Rectangle { x: 0; y: parent.height * (1 - briSlider.shown) - 3; width: 12; height: 6; radius: 1; color: "#fff3cf" }
                MouseArea {
                    anchors.fill: parent; anchors.margins: -6; cursorShape: Qt.SizeVerCursor
                    // never below 5% so the screen can't be blacked out by accident
                    function set(my) { briSlider.shown = Math.max(0.05, Math.min(1, 1 - (my - 6) / briSlider.height)) }
                    function apply() { run.run("qdbus6 org.kde.ScreenBrightness /org/kde/ScreenBrightness/display0 org.kde.ScreenBrightness.Display.SetBrightness " + Math.round(briSlider.shown * deck.briMax) + " 0") }
                    onPressed: (m) => set(m.y)
                    onPositionChanged: (m) => { set(m.y); apply(); }
                    onReleased: apply()
                }
                Text { x: -2; y: parent.height + 3; text: Math.round(deck.brightness * 100) + "%"; color: t.gold; font.family: t.mono; font.pixelSize: 8 }
            }
            // web-app link strip (left edge)
            Column {
                id: webCol
                objectName: "bootSplit"
                x: 8; y: 318; spacing: 5
                property int hot: -1
                Repeater {
                    // [web-app desktop id, website, monogram]: launches the installed web app if there is one, else opens the site
                    model: [
                        ["chrome-majiogicmcnmdhhlgmkahaleckhjbmlk-Default", "https://web.telegram.org", "TG"],
                        ["chrome-hnpfjngllnobngcgfapefoaidbinmjnm-Default", "https://web.whatsapp.com", "WA"],
                        ["chrome-mjoklplbddabcmpepnokjaffbmgbkkgg-Default", "https://github.com", "GH"],
                        ["chrome-agimnkijcaahngcdmfeangaknmldooml-Default", "https://www.youtube.com", "YT"],
                        ["chrome-akpamiohjfcnimfljfndmaldlcfphjmp-Default", "https://www.instagram.com", "IG"]
                    ]
                    Item {
                        width: 22; height: 22
                        readonly property bool hot: lm.containsMouse
                        onHotChanged: if (hot) webCol.hot = index; else if (webCol.hot === index) webCol.hot = -1
                        scale: webCol.hot < 0 ? 1 : index === webCol.hot ? 1.4 : Math.abs(index - webCol.hot) === 1 ? 1.12 : 1
                        transformOrigin: Item.Left
                        z: hot ? 10 : 0
                        Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
                        Rectangle { anchors.fill: parent; radius: 11; color: lm.containsMouse ? Qt.rgba(0.12, 0.35, 0.6, 0.9) : Qt.rgba(0.02, 0.06, 0.15, 0.9); border.color: lm.containsMouse ? t.bright : t.line; border.width: 1 }
                        Rectangle { anchors.centerIn: parent; width: 30; height: 30; radius: 15; color: "transparent"; border.color: t.bright; border.width: 1; opacity: lm.containsMouse ? 0.6 : 0; Behavior on opacity { NumberAnimation { duration: 150 } } }
                        Kirigami.Icon { id: wi; anchors.centerIn: parent; width: 14; height: 14; source: modelData[0]; active: lm.containsMouse; visible: valid }
                        Text { anchors.centerIn: parent; visible: !wi.valid; text: modelData[2]; color: lm.containsMouse ? "#ffffff" : t.bright; font.family: t.label; font.bold: true; font.pixelSize: 8 }
                        MouseArea { id: lm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: deck.launchWeb(modelData[0], modelData[1], modelData[2]) }
                    }
                }
            }
            // overview button
            Item {
                x: 48; y: 470; width: 30; height: 30
                Rectangle { anchors.fill: parent; radius: 15; color: Qt.rgba(0.06, 0.18, 0.36, 0.8); border.color: t.line; border.width: 1.4 }
                Rectangle { anchors.centerIn: parent; width: 12; height: 12; radius: 6; color: t.line }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 32; text: "OVERVIEW"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 7 }
                MouseArea { id: h_ov; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: run.run("qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut Overview") }
                scale: h_ov.containsMouse ? 1.15 : 1
                Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            }
            // places (replace the desktop icons)
            Column {
                id: places
                objectName: "bootSplit"
                x: 102; y: 184; spacing: 4
                property int hot: -1
                Repeater {
                    model: [["HOME", "user-home", "~"], ["DESKTOP", "user-desktop", "~/Desktop"], ["DOCUMENTS", "folder-documents", "~/Documents"],
                            ["DOWNLOADS", "folder-download", "~/Downloads"], ["PICTURES", "folder-pictures", "~/Pictures"], ["PROJECTS", "folder-development", "~/Projects"]]
                    PlaceButton {
                        theme: t; label: modelData[0]; icon: modelData[1]; onClicked: deck.open(modelData[2])
                        onHotChanged: if (hot) places.hot = index; else if (places.hot === index) places.hot = -1
                        mag: places.hot < 0 ? 1 : index === places.hot ? 1.16 : Math.abs(index - places.hot) === 1 ? 1.05 : 1
                    }
                }
            }

            // ============================================================ BOTTOM-LEFT
            Item {
                x: 108; y: 428; width: 170; height: 170
                ArcGauge {
                    anchors.fill: parent; k: stage.k; value: deck.load / 100; inner: Math.min(1, deck.tempC / 100); thickness: 9; segments: 24; start: 120; span: 300
                    color: deck.heat(deck.coreSev)
                    innerColor: deck.heat(deck.tempSev)
                    Behavior on color { ColorAnimation { duration: 600 } }
                    Behavior on innerColor { ColorAnimation { duration: 600 } }
                }
                Grid {
                    anchors.centerIn: parent; columns: 6; spacing: 3
                    Repeater { model: 30; Rectangle { width: 6; height: 6; rotation: 45; radius: 1; color: index < Math.round(deck.load / 100 * 30) ? deck.heat(deck.loadSev) : t.faint } }
                }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 34; text: Qt.formatTime(deck.now, "HH:mm"); color: t.bright; font.family: t.digit; font.pixelSize: 10 }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter; y: 126; text: "CORE " + deck.tempC.toFixed(0) + "°"
                    color: deck.heat(deck.tempSev); Behavior on color { ColorAnimation { duration: 600 } }
                    font.family: t.label; font.bold: true; font.pixelSize: 10; font.letterSpacing: 2
                }
                // CPU % in the gap at the bottom of the outer ring
                Row {
                    anchors.horizontalCenter: parent.horizontalCenter; y: 145; spacing: 3
                    Text { anchors.baseline: pct.baseline; text: "CPU"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 8; font.letterSpacing: 1 }
                    Text {
                        id: pct
                        text: deck.load.toFixed(0) + "%"
                        color: deck.heat(deck.loadSev); Behavior on color { ColorAnimation { duration: 600 } }
                        font.family: t.digit; font.pixelSize: 11
                    }
                }
            }
            Item {
                x: 268; y: 540; width: 62; height: 62
                Rectangle { anchors.fill: parent; radius: 31; color: "transparent"; border.color: t.line; border.width: 1 }
                Rectangle { anchors.centerIn: parent; width: 40; height: 40; radius: 20; color: "transparent"; border.color: t.line; border.width: 3; opacity: 0.5 }
                Rectangle { anchors.centerIn: parent; width: 14; height: 14; radius: 7; color: "transparent"; border.color: t.bright; border.width: 1.4 }
                Rectangle { anchors.centerIn: parent; width: 62; height: 0.8; color: t.dim }
                Rectangle { anchors.centerIn: parent; width: 0.8; height: 62; color: t.dim }
            }
            Image { x: 298; y: 594; width: 34; height: 24; source: "blackarc.png"; fillMode: Image.PreserveAspectFit; sourceSize.width: 200; mipmap: true }
            Column {
                x: 18; y: 572; spacing: 0
                Text { text: "ADVENTURE BEGINS"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 9; font.letterSpacing: 1 }
                Text { x: 32; text: Qt.formatDate(deck.now, "MM/dd"); color: t.bright; font.family: t.digit; font.pixelSize: 10 }
            }
            Column {
                x: 196; y: 660; spacing: 2
                Text { text: "CORE ACTIVE SINCE: " + F.uptime(upt.value); color: t.bright; font.family: t.mono; font.pixelSize: 9 }
                Text { x: 26; text: "NO LIMIT TO HUMAN DREAMS"; color: t.dim; font.family: t.label; font.bold: true; font.pixelSize: 8; font.letterSpacing: 1.5 }
            }

            // ============================================================ TOP CENTRE
            Text { x: 470; y: 2; text: "⌄"; color: t.line; font.pixelSize: 16 }
            Item {
                x: 494; y: 6; width: 110; height: 20
                Text { text: "POWER"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 8; font.letterSpacing: 1 }
                Row {
                    x: 32; y: 1; spacing: 2; height: 16
                    Repeater {
                        model: 10
                        Rectangle { width: 5; height: 4 + index * 1.2; anchors.bottom: parent.bottom
                            color: index < Math.round(Math.max(0, deck.batt) / 10) ? t.line : t.faint }
                    }
                }
            }
            Item {
                x: 590; y: 2; width: 110; height: 42
                Text { anchors.horizontalCenter: parent.horizontalCenter; text: "NEONCORE STANDARD TIME"; color: t.dim; font.family: t.label; font.bold: true; font.pixelSize: 7; font.letterSpacing: 1.5 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 10; text: "88:88"; color: Qt.rgba(0.31, 0.71, 1, 0.12); font.family: t.digit; font.pixelSize: 22 }
                Text { anchors.horizontalCenter: parent.horizontalCenter; y: 10; text: Qt.formatTime(deck.now, "HH:mm"); color: t.bright; font.family: t.digit; font.pixelSize: 22 }
            }
            Text { x: 706; y: 14; text: Qt.formatDate(deck.now, "ddd dd MMM").toUpperCase(); color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 9; font.letterSpacing: 1 }
            Text {
                x: 772; y: 2
                readonly property int doy: Math.floor((deck.now - new Date(deck.now.getFullYear(), 0, 0)) / 86400000)
                text: ("00000" + doy).slice(-5); color: t.line; font.family: t.digit; font.pixelSize: 8
            }
            Row {
                id: shields
                objectName: "bootSplit"
                x: 470; y: 52; spacing: 6
                property int hot: -1
                Repeater {
                    model: [["FILES", "org.kde.dolphin", "org.kde.dolphin"], ["CHROME", "google-chrome", "google-chrome"], ["TERMINAL", "utilities-terminal", "org.kde.konsole"],
                            ["CODE", "vscode", "com.microsoft.VSCode"], ["SYSTEM", "systemsettings", "systemsettings"]]
                    ShieldTab {
                        theme: t; label: modelData[0]; icon: modelData[1]; onClicked: deck.launch(modelData[2])
                        onHotChanged: if (hot) shields.hot = index; else if (shields.hot === index) shields.hot = -1
                        mag: shields.hot < 0 ? 1 : index === shields.hot ? 1.22 : Math.abs(index - shields.hot) === 1 ? 1.07 : 1
                    }
                }
            }

            // ============================================================ TOP RIGHT
            Item {
                x: 840; y: 12; width: 168; height: 82
                Image { width: 160; height: 70; source: "worldmap.png"; fillMode: Image.Stretch; smooth: true }
                Rectangle { x: (deck.lon / 360) * 160; y: 0; width: 1; height: 70; color: t.bright; opacity: 0.6 }   // scanning meridian
                Text { y: 71; text: "GLOBAL UPLINK // " + (deck.online ? "SYNCHRONIZED" : "NO SIGNAL"); color: deck.online ? t.line : t.alert; font.family: t.label; font.bold: true; font.pixelSize: 7; font.letterSpacing: 1 }
            }
            Column {
                x: 1176; y: 8; spacing: 0
                Text { text: "AVERAGE"; color: t.dim; font.family: t.label; font.bold: true; font.pixelSize: 8 }
                Row {
                    spacing: 4
                    Text { text: deck.load.toFixed(1) + "%"; color: t.bright; font.family: t.digit; font.pixelSize: 11 }
                    Text { y: 3; text: "CPU"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 8 }
                }
            }


            // process list
            Column {
                x: 1126; y: 392; spacing: 4; width: 116
                Text { anchors.right: parent.right; text: "ACTIVE PROCESSES"; color: t.line; font.family: t.label; font.bold: true; font.pixelSize: 9; font.letterSpacing: 1 }
                Repeater {
                    model: procs.out ? procs.out.split("\n") : []
                    Row {
                        anchors.right: parent.right; spacing: 6
                        readonly property var f: modelData.trim().split(/\s+/)
                        Text { text: (f[0] || "").toUpperCase().slice(0, 12) + " ...."; color: t.line; font.family: t.mono; font.pixelSize: 8 }
                        Text { text: (Number(f[1]) || 0).toFixed(1) + "%"; color: t.bright; font.family: t.mono; font.pixelSize: 8; width: 30; horizontalAlignment: Text.AlignRight }
                    }
                }
            }

            // radial calendar (interactive)
            RadialCalendar { x: 950; y: 384; scale: 1.25; transformOrigin: Item.TopLeft; k: stage.k * 1.25; now: deck.now }

            // globe
            HoloGlobe { x: 762; y: 396; k: stage.k; phase: deck.spin }

            // vertical app strip (right edge)
            Item {
                x: 1244; y: 76; width: 34; height: 584
                Rectangle { anchors.fill: parent; radius: 6; color: Qt.rgba(0.02, 0.06, 0.15, 0.75); border.color: t.line; border.width: 1 }
                Column {
                    id: appCol
                    x: 6; y: 8; spacing: 8
                    property int hot: -1
                    Repeater {
                        model: [["org.kde.dolphin", "org.kde.dolphin"], ["google-chrome", "google-chrome"], ["firefox", "firefox-selector"], ["utilities-terminal", "org.kde.konsole"],
                                ["vscode", "com.microsoft.VSCode"], ["kate", "org.kde.kate"], ["kwrite", "org.kde.kwrite"], ["okular", "org.kde.okular"], ["gwenview", "org.kde.gwenview"],
                                ["vlc", "vlc"], ["gimp", "gimp"], ["blender", "blender"], ["libreoffice-startcenter", "libreoffice-startcenter"], ["spectacle", "org.kde.spectacle"],
                                ["utilities-system-monitor", "org.kde.plasma-systemmonitor"], ["thonny", "Thonny"], ["arduino-ide", "arduino-ide"], ["systemsettings", "systemsettings"]]
                        Item {
                            width: 22; height: 23
                            readonly property bool hot: am.containsMouse
                            onHotChanged: if (hot) appCol.hot = index; else if (appCol.hot === index) appCol.hot = -1
                            scale: appCol.hot < 0 ? 1 : index === appCol.hot ? 1.45 : Math.abs(index - appCol.hot) === 1 ? 1.15 : 1
                            transformOrigin: Item.Right
                            z: hot ? 10 : 0
                            Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
                            Kirigami.Icon { anchors.fill: parent; source: modelData[0]; active: am.containsMouse }
                            MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: deck.launch(modelData[1]) }
                        }
                    }
                }
            }

            // ============================================================ BOTTOM RIGHT
            AnalogClock { x: 884; y: 604; k: stage.k; now: deck.now }
            Column {
                x: 1060; y: 616; spacing: 1
                Text { text: "IP ADDRESS"; color: t.bright; font.family: t.label; font.bold: true; font.pixelSize: 8 }
                Repeater {
                    model: ips.out ? ips.out.split("\n") : []
                    Text { text: modelData.split("=")[0].toUpperCase() + "  " + (modelData.split("=")[1] || ""); color: t.line; font.family: t.mono; font.pixelSize: 7 }
                }
                Text { text: "UPLINK  " + (deck.vpn ? "SECURE" : deck.online ? "OPEN" : "OFFLINE"); color: deck.online ? (deck.vpn ? t.ok : t.warn) : t.alert; font.family: t.mono; font.pixelSize: 7 }
            }
            // lock button
            Item {
                x: 1214; y: 616; width: 26; height: 44
                Kirigami.Icon { width: 22; height: 22; source: "system-lock-screen" }
                Text { y: 24; text: "LOCK"; color: t.bright; font.family: t.label; font.bold: true; font.pixelSize: 8 }
                MouseArea { id: h_lk; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: run.run("qdbus6 org.freedesktop.ScreenSaver /ScreenSaver Lock") }
                scale: h_lk.containsMouse ? 1.15 : 1
                Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            }

            // ============================================================ BOTTOM CENTRE
            SearchBox {
                x: 540; y: 612; width: 154; theme: t; label: "SEARCH // RUN"
                onSubmitted: (q) => { deck.fx("Search " + q); run.run("qdbus6 org.kde.krunner /App org.kde.krunner.App.query " + run.q(q)); }
            }
            // desktop ring (replaces the recycle bin)
            Item {
                x: 704; y: 606; width: 140; height: 42
                ArcGauge { width: 38; height: 38; k: stage.k; value: Math.min(1, (Number(deskInfo.out.split("|")[0]) || 0) / 60); thickness: 3.5; start: -90; span: 300; segments: 0 }
                Kirigami.Icon { x: 11; y: 11; width: 16; height: 16; source: "user-desktop" }
                Column {
                    x: 44; y: 2; spacing: 0
                    Text { text: "Desktop"; color: t.bright; font.family: t.label; font.bold: true; font.pixelSize: 12 }
                    Text { text: "Size:   " + ((Number(deskInfo.out.split("|")[1]) || 0) / 1073741824).toFixed(1) + " GiB"; color: t.line; font.family: t.mono; font.pixelSize: 7 }
                    Text { text: "Items:  " + (deskInfo.out.split("|")[0] || "0"); color: t.line; font.family: t.mono; font.pixelSize: 7 }
                }
                MouseArea { id: h_dk; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: deck.open("~/Desktop") }
                scale: h_dk.containsMouse ? 1.15 : 1
                Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            }
            // disk lines
            Column {
                x: 346; y: 588; spacing: 3
                Repeater {
                    model: disks.out ? disks.out.split("\n") : []
                    Row {
                        spacing: 6
                        readonly property var f: modelData.trim().split(/\s+/)
                        readonly property real usedB: Number(f[1]) || 0
                        readonly property real sizeB: Number(f[2]) || 1
                        Text { text: f[0]; color: t.bright; font.family: t.mono; font.pixelSize: 8; width: 36 }
                        Rectangle { y: 3; width: 70; height: 3; color: t.faint
                            Rectangle { height: 3; width: 70 * usedB / sizeB; color: usedB / sizeB > 0.9 ? t.alert : t.line } }
                        Text { text: (usedB / 1073741824).toFixed(1) + " G USED"; color: t.line; font.family: t.mono; font.pixelSize: 8 }
                    }
                }
            }

            // ============================================================ CENTRE
            Core {
                theme: t; k: stage.k
                x: 545; y: 258
                spin: deck.spin
                actions: [
                    { label: "MUSIC", angle: 215, run: "gtk-launch vlc" },
                    { label: "FILES", angle: 325, run: "gtk-launch org.kde.dolphin" },
                    { label: "TERMINAL", angle: 35, run: "gtk-launch org.kde.konsole" },
                    { label: "CONTROL PANEL", angle: 145, run: "gtk-launch systemsettings" }
                ]
                onCoreClicked: { launchFx.fire(640, 353, "Application Index", { size: 3, quick: 450 }); run.run("qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.activateLauncherMenu"); }
                onAction: (cmd) => { deck.fx(deck.appNames[cmd.split(" ").pop()] || cmd.split(" ").pop()); run.run(cmd); }
            }

            // launch feedback overlay (above everything)
            LaunchFx { id: launchFx; theme: t; z: 100 }

            // ---------------------------------------------------------------- boot / wake / idle animation
            Component { id: bootFxC; BootFx {} }
            Item {
                id: boot
                x: 520; y: 462; width: 240; height: 40; z: 95
                property var queue: []
                property int total: 0
                property int done: 0
                property bool active: false
                opacity: active ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: 400 } }

                function units() {
                    const out = [];
                    const skip = (c) => c === launchFx || c === boot || c.objectName === "bootfx" || !c.visible;
                    for (const c of stage.children) {
                        if (skip(c)) continue;
                        const kids = Array.prototype.filter.call(c.children, (q) => q.visible && q.width > 0 && q.height > 0);
                        const isLayout = c.objectName === "bootSplit" && kids.length >= 3;   // static lists boot item by item
                        for (const it of (isLayout ? kids : [c])) {
                            const p = it.mapToItem(stage, 0, 0);
                            const w = it.width * it.scale, h = it.height * it.scale;
                            out.push({ it: it, op: it.opacity, x: p.x, y: p.y, d: Math.hypot(p.x + w / 2 - 640, p.y + h / 2 - 353) });
                        }
                    }
                    return out;
                }
                function start() {
                    if (active) return;
                    const u = units().sort((a, b) => a.d - b.d);
                    for (const e of u) e.it.opacity = 0;
                    queue = u; total = u.length; done = 0; active = true;
                    seq.restart(); watchdog.restart();
                }
                function launchOne(e, i) {
                    const modes = ["glitch", "scan", "glitch", "crt", "glitch", "scan", "crt"];
                    const mode = e.it.width >= 1000 ? "scan" : i === 0 || i === 1 ? "crt" : modes[i % modes.length];
                    const p = e.it.mapToItem(stage, 0, 0);
                    bootFxC.createObject(stage, { target: e.it, mode: mode, k: stage.k, x: p.x, y: p.y });
                    e.it.opacity = e.op === 0 ? 1 : e.op;
                }
                Timer {
                    id: seq; interval: 70; repeat: true
                    onTriggered: {
                        if (boot.done >= boot.total) { stop(); endBanner.restart(); return; }
                        const e = boot.queue[boot.done];
                        boot.launchOne(e, boot.done);
                        boot.done++;
                    }
                }
                Timer { id: endBanner; interval: 700; onTriggered: boot.active = false }
                // never leave anything hidden if something goes wrong
                Timer {
                    id: watchdog; interval: 12000
                    onTriggered: { for (const e of boot.queue) if (e.it && e.it.opacity === 0) e.it.opacity = 1; boot.active = false; }
                }

                // banner under the core while booting
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: boot.done >= boot.total && boot.total > 0 ? "ALL SYSTEMS ONLINE" : "SYSTEM BOOT // LOADING MODULES"
                    color: boot.done >= boot.total ? t.ok : t.bright
                    font.family: t.label; font.bold: true; font.pixelSize: 10; font.letterSpacing: 2
                    opacity: blinkOn ? 1 : 0.55
                    property bool blinkOn: true
                    Timer { interval: 180; repeat: true; running: boot.active; onTriggered: parent.blinkOn = !parent.blinkOn }
                }
                Rectangle {
                    x: 20; y: 18; width: 200; height: 4; color: t.faint
                    Rectangle { width: parent.width * (boot.total ? boot.done / boot.total : 0); height: 4; color: boot.done >= boot.total ? t.ok : t.line
                        Behavior on width { NumberAnimation { duration: 80 } } }
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter; y: 25
                    text: "MODULE " + ("00" + boot.done).slice(-3) + " / " + ("00" + boot.total).slice(-3) + "   ::   " + Math.round(boot.total ? 100 * boot.done / boot.total : 0) + "%"
                    color: t.line; font.family: t.mono; font.pixelSize: 8
                }
            }
            // wake from sleep: the 2 s heartbeat stalls while suspended, so a long gap means we just woke up
            Timer {
                interval: 2000; repeat: true; running: true
                property real last: Date.now()
                onTriggered: { const n = Date.now(); if (n - last > 10000) boot.start(); last = n; }
            }
            // ambient twitches: every few seconds a random module glitches briefly
            Timer {
                interval: 6000; repeat: true; running: true
                onTriggered: {
                    interval = 5000 + Math.random() * 7000;
                    if (boot.active) return;
                    const u = boot.units().filter((e) => e.it.width < 600);
                    if (!u.length) return;
                    const e = u[Math.floor(Math.random() * u.length)];
                    const p = e.it.mapToItem(stage, 0, 0);
                    bootFxC.createObject(stage, { target: e.it, mode: "blip", k: stage.k, x: p.x, y: p.y });
                }
            }
        }
    }
}
