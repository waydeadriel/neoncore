import QtQuick

// centre core: glow, counter-rotating rings, the blackarc logo, orbiting quick actions
Item {
    id: core
    property HudTheme theme
    property real k: 1
    property real spin: 0
    property var actions: []         // [{label, angle, run}]
    signal coreClicked()
    signal action(string cmd)
    width: 190; height: 190

    HC {
        k: core.k
        onPaint: {
            const c = begin(); const w = lw, cx = w / 2;
            const g = c.createRadialGradient(cx, cx, 0, cx, cx, cx);
            g.addColorStop(0, "rgba(120,200,255,0.5)"); g.addColorStop(0.35, "rgba(40,120,220,0.25)");
            g.addColorStop(0.7, "rgba(20,60,140,0.08)"); g.addColorStop(1, "rgba(0,0,0,0)");
            c.fillStyle = g; c.beginPath(); c.arc(cx, cx, cx, 0, 2 * Math.PI); c.fill();
            c.strokeStyle = "rgba(79,180,255,0.55)"; c.lineWidth = 0.7;
            const r = cx * 0.88;
            for (let i = 0; i < 120; ++i) {
                const a = i * 3 * Math.PI / 180, l = i % 10 === 0 ? 6 : 2.5;
                c.beginPath(); c.moveTo(cx + r * Math.cos(a), cx + r * Math.sin(a)); c.lineTo(cx + (r - l) * Math.cos(a), cx + (r - l) * Math.sin(a)); c.stroke();
            }
        }
    }
    Repeater {
        model: [
            { r: 0.80, w: 2.2, arcs: [[0, 70], [100, 200], [230, 320]], rate: 1.0, col: "#4fb4ff" },
            { r: 0.68, w: 1.0, arcs: [[20, 160], [200, 340]], rate: -1.6, col: "#bfe8ff" },
            { r: 0.59, w: 4.5, arcs: [[0, 30], [60, 90], [120, 150], [180, 210], [240, 270], [300, 330]], rate: 0.6, col: "#1f5fa8" }
        ]
        Item {
            anchors.fill: parent
            rotation: core.spin * modelData.rate
            HC {
                k: core.k
                onPaint: {
                    const c = begin(); const cx = lw / 2;
                    c.strokeStyle = modelData.col; c.lineWidth = modelData.w;
                    for (const a of modelData.arcs) { c.beginPath(); c.arc(cx, cx, cx * modelData.r, a[0] * Math.PI / 180, a[1] * Math.PI / 180); c.stroke(); }
                }
            }
        }
    }
    Rectangle {
        anchors.centerIn: parent
        width: parent.width * 0.5; height: width; radius: width / 2
        gradient: Gradient {
            GradientStop { position: 0; color: Qt.rgba(0.16, 0.42, 0.80, 0.6) }
            GradientStop { position: 1; color: Qt.rgba(0.02, 0.07, 0.18, 0.88) }
        }
        border.color: core.theme.line; border.width: 1.4
        Rectangle { anchors.centerIn: parent; width: parent.width + 8; height: width; radius: width / 2; color: "transparent"; border.color: core.theme.line; border.width: 3; opacity: 0.22 }
    }
    Image {
        anchors.centerIn: parent
        width: parent.width * 0.42
        fillMode: Image.PreserveAspectFit
        source: "blackarc.png"; smooth: true; mipmap: true
        sourceSize.width: 600
        scale: (coreHover.containsMouse ? 1.14 : 1) * (0.96 + 0.05 * Math.sin(core.spin * Math.PI / 90))
    }
    Rectangle {   // hover ring that expands around the logo
        anchors.centerIn: parent; width: parent.width * 0.5; height: width; radius: width / 2
        color: "transparent"; border.color: core.theme.bright; border.width: 1.5
        scale: coreHover.containsMouse ? 1.12 : 0.9; opacity: coreHover.containsMouse ? 0.9 : 0
        Behavior on scale { NumberAnimation { duration: 220; easing.type: Easing.OutBack } }
        Behavior on opacity { NumberAnimation { duration: 180 } }
    }
    MouseArea {
        id: coreHover
        anchors.centerIn: parent; width: parent.width * 0.5; height: width
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: core.coreClicked()
    }
    Repeater {
        model: core.actions
        Text {
            readonly property real a: modelData.angle * Math.PI / 180
            x: core.width / 2 + Math.cos(a) * core.width * 0.56 - width / 2
            y: core.height / 2 + Math.sin(a) * core.height * 0.56 - height / 2
            text: modelData.label
            color: hover.containsMouse ? core.theme.bright : core.theme.line
            font.family: core.theme.label; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5
            scale: hover.containsMouse ? 1.3 : 1
            Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
            MouseArea { id: hover; anchors.fill: parent; anchors.margins: -4; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: core.action(modelData.run) }
        }
    }
}
