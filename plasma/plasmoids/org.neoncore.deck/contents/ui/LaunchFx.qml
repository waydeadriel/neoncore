import QtQuick
import QtQuick.Shapes

// Click feedback for anything that opens a window: a ring burst at the click point and a
// status chip ("OPENING // NAME") that stays until a window takes focus (or times out).
Item {
    id: fx
    property HudTheme theme
    anchors.fill: parent
    property real px: 0
    property real py: 0
    property string label: ""
    property bool waiting: false
    property double started: 0

    // opts: { size: burst scale, quick: ms until "ONLINE" when there is no window to wait for }
    function fire(x, y, name, opts) {
        opts = opts || {};
        px = x; py = y; label = String(name || "").toUpperCase();
        burstRoot.scale = opts.size || 1;
        started = Date.now();
        burst.restart();
        chip.done = false;
        waiting = true;
        timeout.restart();
        chipIn.restart();
        if (opts.quick) { quickDone.interval = opts.quick; quickDone.restart(); }
    }
    Timer { id: quickDone; onTriggered: { fx.started = 0; fx.windowShown(); } }
    // call when a window becomes active
    function windowShown() {
        if (!waiting || Date.now() - started < 120) return;
        waiting = false;
        chip.done = true;
        timeout.stop();
        chipOut.restart();
    }

    Timer { id: timeout; interval: 6000; onTriggered: { fx.waiting = false; chipOut.restart(); } }

    // ---- burst at the click point
    Item {
        id: burstRoot
        x: fx.px; y: fx.py
        Repeater {
            model: 3
            Rectangle {
                id: ring
                required property int index
                width: 44; height: 44; radius: 22
                x: -22; y: -22
                color: "transparent"
                border.color: index === 1 ? fx.theme.gold : fx.theme.bright
                border.width: index === 0 ? 2 : 1.2
                opacity: 0; scale: 0.2
                ParallelAnimation {
                    id: ringAnim
                    NumberAnimation { target: ring; property: "scale"; from: 0.2; to: 1.6 + ring.index * 0.7; duration: 520 + ring.index * 120; easing.type: Easing.OutCubic }
                    NumberAnimation { target: ring; property: "opacity"; from: 0.95; to: 0; duration: 520 + ring.index * 120; easing.type: Easing.InQuad }
                }
                Connections { target: burst; function onStarted() { ringDelay.restart(); } }
                Timer { id: ringDelay; interval: ring.index * 70; onTriggered: ringAnim.restart() }
            }
        }
        // crosshair flash
        Shape {
            id: cross
            x: -30; y: -30; width: 60; height: 60
            opacity: 0
            ShapePath {
                strokeColor: fx.theme.bright; strokeWidth: 1.2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                startX: 0; startY: 30
                PathLine { x: 18; y: 30 } PathMove { x: 42; y: 30 } PathLine { x: 60; y: 30 }
                PathMove { x: 30; y: 0 } PathLine { x: 30; y: 18 } PathMove { x: 30; y: 42 } PathLine { x: 30; y: 60 }
            }
        }
    }
    SequentialAnimation {
        id: burst
        NumberAnimation { target: cross; property: "opacity"; from: 0; to: 1; duration: 60 }
        ParallelAnimation {
            NumberAnimation { target: cross; property: "opacity"; to: 0; duration: 420 }
            NumberAnimation { target: cross; property: "rotation"; from: 0; to: 45; duration: 420; easing.type: Easing.OutCubic }
        }
    }

    // ---- status chip near the cursor
    Item {
        id: chip
        property bool done: false
        width: 150; height: 30
        x: Math.min(fx.width - width - 6, fx.px + 18)
        y: fx.py + 18 + height > fx.height - 6 ? fx.py - height - 18 : fx.py + 18
        opacity: 0
        visible: opacity > 0
        Shape {
            anchors.fill: parent
            ShapePath {
                strokeColor: chip.done ? fx.theme.ok : fx.theme.line; strokeWidth: 1.2; joinStyle: ShapePath.MiterJoin
                fillColor: Qt.rgba(0.02, 0.06, 0.15, 0.94)
                startX: 8; startY: 0
                PathLine { x: 150; y: 0 } PathLine { x: 150; y: 22 } PathLine { x: 142; y: 30 } PathLine { x: 0; y: 30 } PathLine { x: 0; y: 8 } PathLine { x: 8; y: 0 }
            }
        }
        Rectangle { x: 0; y: 8; width: 2; height: 22; color: chip.done ? fx.theme.ok : fx.theme.gold }
        Text {
            x: 8; y: 3
            text: chip.done ? "ONLINE" : "OPENING"
            color: chip.done ? fx.theme.ok : fx.theme.gold
            font.family: fx.theme.label; font.bold: true; font.pixelSize: 7; font.letterSpacing: 1.5
        }
        Text {
            x: 8; y: 11; width: 136; elide: Text.ElideRight
            text: "// " + fx.label
            color: fx.theme.bright
            font.family: fx.theme.mono; font.pixelSize: 8
        }
        // indeterminate scan bar
        Item {
            x: 8; y: 23; width: 134; height: 2
            clip: true
            Rectangle { anchors.fill: parent; color: fx.theme.faint }
            Rectangle {
                id: scan
                width: 34; height: 2
                color: chip.done ? fx.theme.ok : fx.theme.line
                x: chip.done ? 0 : -34
                NumberAnimation on x { running: chip.visible && !chip.done; from: -34; to: 134; duration: 700; loops: Animation.Infinite }
            }
            Rectangle { visible: chip.done; anchors.fill: parent; color: fx.theme.ok }
        }
    }
    ParallelAnimation {
        id: chipIn
        NumberAnimation { target: chip; property: "opacity"; from: 0; to: 1; duration: 140 }
        NumberAnimation { target: chip; property: "scale"; from: 0.85; to: 1; duration: 180; easing.type: Easing.OutBack }
    }
    SequentialAnimation {
        id: chipOut
        PauseAnimation { duration: chip.done ? 450 : 0 }
        NumberAnimation { target: chip; property: "opacity"; to: 0; duration: 260 }
    }
}
