import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import QtQuick.Window
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.ksysguard.sensors as Sensors

// NeonCore HUD strip for the top panel. Fills the space between the launcher/menu and the tray.
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color faint: Qt.rgba(0.31, 0.71, 1, 0.13)
    readonly property color alert: "#ff4a4a"
    readonly property color warn: "#ffb02e"
    readonly property color gold: "#f2c14e"
    readonly property color glass: Qt.rgba(0.02, 0.07, 0.17, 0.92)

    Sensors.Sensor { id: cpuS; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: tempS; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 4000 }
    Sensors.Sensor { id: memS; sensorId: "memory/physical/usedPercent"; updateRateLimit: 3000 }
    Sensors.Sensor { id: downS; sensorId: "network/all/download"; updateRateLimit: 2000 }
    Sensors.Sensor { id: upS; sensorId: "network/all/upload"; updateRateLimit: 2000 }
    Sensors.Sensor { id: rdS; sensorId: "disk/all/read"; updateRateLimit: 2000 }
    Sensors.Sensor { id: wrS; sensorId: "disk/all/write"; updateRateLimit: 2000 }

    P5Support.DataSource { id: exec; engine: "executable"; onNewData: (src) => disconnectSource(src) }
    function run(cmd) { exec.connectSource(cmd) }

    TaskManager.VirtualDesktopInfo { id: vdi }
    TaskManager.ActivityInfo { id: acti }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: true
        virtualDesktop: vdi.currentDesktop
        activity: acti.currentActivity
        filterByActivity: true
        property int rev: 0
        onDataChanged: rev++
    }
    readonly property string activeTitle: {
        tasks.rev;
        const i = tasks.activeTask;
        if (!i || !i.valid) return "";
        return tasks.data(i, TaskManager.AbstractTasksModel.AppName) || tasks.data(i, Qt.DisplayRole) || "";
    }
    readonly property string activeDetail: {
        tasks.rev;
        const i = tasks.activeTask;
        if (!i || !i.valid) return "";
        return tasks.data(i, Qt.DisplayRole) || "";
    }

    function rate(b) {
        b = Number(b) || 0;
        if (b < 1024) return b.toFixed(0) + "B";
        if (b < 1048576) return (b / 1024).toFixed(b < 10240 ? 1 : 0) + "K";
        return (b / 1048576).toFixed(1) + "M";
    }
    // log scale 1 KiB/s .. 100 MiB/s -> 0..100
    function ratePct(b) { b = Number(b) || 0; return b <= 1024 ? 0 : Math.min(100, Math.log(b / 1024) / Math.log(102400) * 100); }

    property date now: new Date()
    Timer { interval: 1000; running: true; repeat: true; onTriggered: root.now = new Date() }

    component Meter: Row {
        property real value: 0
        property int cells: 8
        spacing: 1.5
        Repeater {
            model: parent.cells
            Rectangle {
                readonly property bool lit: index < Math.round(parent.value / 100 * parent.cells)
                width: 4; height: 8
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -0.35, 0, 2.8, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                color: lit ? (index >= parent.cells - 2 ? root.alert : index >= parent.cells - 4 ? root.warn : root.line) : root.faint
            }
        }
    }
    component Gauge: Row {
        property string label
        property string valueText
        property real value: 0
        spacing: 4
        Text { anchors.verticalCenter: parent.verticalCenter; text: parent.label; color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; width: 18 }
        Meter { anchors.verticalCenter: parent.verticalCenter; value: parent.value }
        Text { anchors.verticalCenter: parent.verticalCenter; text: parent.valueText; color: root.bright; font.family: "Share Tech Mono"; font.pixelSize: 9; width: 28 }
    }

    fullRepresentation: Item {
        id: bar
        Layout.fillWidth: true
        Layout.minimumWidth: 640
        Layout.preferredHeight: 30
        Layout.fillHeight: true

        readonly property real h: height
        // centre the plate on the screen (under the deck's clock), clamped inside this widget
        readonly property real gx: { x; width; parent ? parent.x : 0; return mapToItem(null, 0, 0).x; }
        readonly property real cx: {
            const sw = Window.window ? Window.window.width : width;
            return Math.max(plateW / 2 + 24, Math.min(width - plateW / 2 - 24, sw / 2 - gx));
        }
        readonly property real plateW: 236

        // tick rail along the bottom edge (painted only when the size changes)
        Canvas {
            anchors.fill: parent
            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
            property real at: bar.cx
            onAtChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"), W = width, H = height;
                c.reset();
                c.strokeStyle = "rgba(79,180,255,0.35)"; c.lineWidth = 1;
                c.beginPath();
                for (let x = 4; x < W; x += 8) {
                    if (Math.abs(x - bar.cx) < bar.plateW / 2 + 30) continue;
                    const big = (Math.round(x / 8) % 8) === 0;
                    c.moveTo(x + 0.5, H - (big ? 7 : 4)); c.lineTo(x + 0.5, H - 1);
                }
                c.stroke();
            }
        }

        // ---- centre clock plate with chevron wings
        Shape {
            anchors.fill: parent
            ShapePath {   // wings: stepped lines leading into the plate
                strokeColor: root.line; strokeWidth: 1.2; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
                startX: bar.cx - bar.plateW / 2 - 66; startY: 6
                PathLine { x: bar.cx - bar.plateW / 2 - 40; y: 6 }
                PathLine { x: bar.cx - bar.plateW / 2 - 28; y: 14 }
                PathMove { x: bar.cx + bar.plateW / 2 + 66; y: 6 }
                PathLine { x: bar.cx + bar.plateW / 2 + 24; y: 6 }
                PathLine { x: bar.cx + bar.plateW / 2 + 28; y: 14 }
            }
            ShapePath {   // the plate
                strokeColor: root.line; strokeWidth: 1.4; joinStyle: ShapePath.MiterJoin
                fillGradient: LinearGradient {
                    x1: 0; y1: 0; x2: 0; y2: bar.h
                    GradientStop { position: 0; color: Qt.rgba(0.02, 0.06, 0.15, 0.95) }
                    GradientStop { position: 1; color: Qt.rgba(0.08, 0.24, 0.46, 0.9) }
                }
                startX: bar.cx - bar.plateW / 2 - 14; startY: 1
                PathLine { x: bar.cx + bar.plateW / 2 + 14; y: 1 }
                PathLine { x: bar.cx + bar.plateW / 2; y: bar.h - 2 }
                PathLine { x: bar.cx - bar.plateW / 2; y: bar.h - 2 }
                PathLine { x: bar.cx - bar.plateW / 2 - 14; y: 1 }
            }
            ShapePath {   // gold under-bracket
                strokeColor: root.gold; strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                startX: bar.cx - 46; startY: bar.h - 1
                PathLine { x: bar.cx + 46; y: bar.h - 1 }
            }
            ShapePath {   // inner contour
                strokeColor: Qt.rgba(0.75, 0.91, 1, 0.2); strokeWidth: 1; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
                startX: bar.cx - bar.plateW / 2 - 5; startY: 4
                PathLine { x: bar.cx + bar.plateW / 2 + 5; y: 4 }
                PathLine { x: bar.cx + bar.plateW / 2 - 6; y: bar.h - 5 }
                PathLine { x: bar.cx - bar.plateW / 2 + 6; y: bar.h - 5 }
                PathLine { x: bar.cx - bar.plateW / 2 - 5; y: 4 }
            }
        }
        Row {   // chevrons on the wings
            x: bar.cx - bar.plateW / 2 - 62; anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: 3; spacing: -2
            Repeater { model: 4; Text { text: "❯"; color: root.line; opacity: 0.25 + index * 0.2; font.pixelSize: 12; font.bold: true } }
        }
        Row {
            x: bar.cx + bar.plateW / 2 + 24; anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: 3; spacing: -2
            Repeater { model: 4; Text { text: "❮"; color: root.line; opacity: 0.85 - index * 0.2; font.pixelSize: 12; font.bold: true } }
        }
        Row {
            x: bar.cx - width / 2; anchors.verticalCenter: parent.verticalCenter; anchors.verticalCenterOffset: -1
            spacing: 9
            Column {
                anchors.verticalCenter: parent.verticalCenter
                Text { text: Qt.formatDate(root.now, "ddd").toUpperCase(); color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 10; font.letterSpacing: 1.5 }
                Text { text: Qt.formatDate(root.now, "dd MMM").toUpperCase(); color: root.bright; font.family: "Share Tech Mono"; font.pixelSize: 9 }
            }
            Item {
                width: clock.implicitWidth; height: clock.implicitHeight
                anchors.verticalCenter: parent.verticalCenter
                Text { text: "88:88"; color: Qt.rgba(0.31, 0.71, 1, 0.12); font: clock.font }
                Text { id: clock; text: Qt.formatTime(root.now, "HH:mm"); color: root.bright; font.family: "DSEG7 Classic"; font.pixelSize: 17 }
            }
            Column {
                anchors.verticalCenter: parent.verticalCenter
                Text { text: Qt.formatTime(root.now, "ss"); color: root.gold; font.family: "DSEG7 Classic"; font.pixelSize: 9 }
                Text {
                    readonly property int doy: Math.floor((root.now - new Date(root.now.getFullYear(), 0, 0)) / 86400000)
                    text: "D" + ("00" + doy).slice(-3); color: root.line; font.family: "Share Tech Mono"; font.pixelSize: 9
                }
            }
        }
        MouseArea {   // clicking the plate opens the calendar/clock settings
            x: bar.cx - bar.plateW / 2; width: bar.plateW; height: bar.h
            cursorShape: Qt.PointingHandCursor
            onClicked: root.run("kcmshell6 kcm_clock")
        }

        // ---- left: active window plate
        Item {
            id: winPlate
            x: 6; height: bar.h
            width: Math.max(0, bar.cx - bar.plateW / 2 - 74)
            clip: true
            Shape {
                width: 18; height: 18; anchors.verticalCenter: parent.verticalCenter
                ShapePath {
                    strokeColor: root.line; strokeWidth: 1.2; fillColor: Qt.rgba(0.31, 0.71, 1, 0.18); joinStyle: ShapePath.MiterJoin
                    startX: 5; startY: 1
                    PathLine { x: 13; y: 1 } PathLine { x: 17; y: 9 } PathLine { x: 13; y: 17 } PathLine { x: 5; y: 17 } PathLine { x: 1; y: 9 } PathLine { x: 5; y: 1 }
                }
            }
            Rectangle {
                x: 6; width: 6; height: 6; radius: 3; anchors.verticalCenter: parent.verticalCenter
                color: root.activeTitle ? "#4dff9a" : root.dim
            }
            Column {
                x: 26; anchors.verticalCenter: parent.verticalCenter; spacing: -1
                width: parent.width - 26
                Text {
                    width: parent.width; elide: Text.ElideRight
                    text: root.activeTitle ? "ACTIVE // " + root.activeTitle.toUpperCase() : "ACTIVE // DESKTOP"
                    color: root.bright; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 11; font.letterSpacing: 1
                }
                Text {
                    width: parent.width; elide: Text.ElideRight
                    visible: text !== ""
                    text: root.activeDetail !== root.activeTitle ? root.activeDetail : ""
                    color: root.line; font.family: "Share Tech Mono"; font.pixelSize: 8
                }
            }
        }

        // ---- right: meters (two rows; as many columns as fit) and capture button
        Row {
            id: meters
            anchors.right: parent.right; anchors.rightMargin: 6
            anchors.verticalCenter: parent.verticalCenter
            spacing: 10
            readonly property real room: bar.width - (bar.cx + bar.plateW / 2 + 70) - 36
            readonly property int cols: Math.max(0, Math.min(3, Math.floor(room / 112)))
            Grid {
                anchors.verticalCenter: parent.verticalCenter
                visible: meters.cols > 0
                flow: Grid.TopToBottom; rows: 2; columnSpacing: 10; rowSpacing: 2
                Gauge { label: "CPU"; value: Number(cpuS.value) || 0; valueText: (Number(cpuS.value) || 0).toFixed(0) + "%" }
                Gauge { label: "RAM"; value: Number(memS.value) || 0; valueText: (Number(memS.value) || 0).toFixed(0) + "%" }
                Gauge { visible: meters.cols > 1; label: "NET"; value: root.ratePct((Number(downS.value) || 0) + (Number(upS.value) || 0)); valueText: root.rate(downS.value) }
                Gauge { visible: meters.cols > 1; label: "I/O"; value: root.ratePct((Number(rdS.value) || 0) + (Number(wrS.value) || 0)); valueText: root.rate((Number(rdS.value) || 0) + (Number(wrS.value) || 0)) }
                Gauge { visible: meters.cols > 2; label: "TMP"; value: Math.min(100, Number(tempS.value) || 0); valueText: (Number(tempS.value) || 0).toFixed(0) + "°" }
                Gauge { visible: meters.cols > 2; label: "SWP"; value: 0; valueText: "" ; opacity: 0 }
            }
            Item {
                width: 22; height: 22; anchors.verticalCenter: parent.verticalCenter
                Rectangle { anchors.fill: parent; radius: 4; color: cap.containsMouse ? Qt.rgba(0.31, 0.71, 1, 0.25) : "transparent"; border.color: root.line; border.width: 1 }
                Kirigami.Icon { anchors.centerIn: parent; width: 15; height: 15; source: "spectacle" }
                MouseArea { id: cap; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: root.run("spectacle") }
                PlasmaCore.ToolTipArea { anchors.fill: parent; mainText: "Capture"; subText: "Open Spectacle" }
            }
        }
    }
}
