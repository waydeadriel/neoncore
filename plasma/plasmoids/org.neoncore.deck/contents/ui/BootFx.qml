import QtQuick
import QtQuick.Effects

// One-shot materialise effect over a stage item. The real item is hidden (hideSource) while live copies
// of it play the effect, then this overlay destroys itself and the item shows normally.
//   mode "glitch": RGB-split ghosts, horizontal jitter, flicker and slice bars
//   mode "scan":   revealed top-to-bottom behind a bright scan line
//   mode "crt":    collapses from a bright line and opens vertically, like a tube switching on
//   mode "blip":   short, subtle glitch used for ambient idle twitches
Item {
    id: fx
    property Item target
    property string mode: "glitch"
    property real k: 1
    property int duration: mode === "blip" ? 260 : mode === "glitch" ? 520 : 460
    signal finished()

    readonly property real sw: target ? target.width * target.scale : 0
    readonly property real sh: target ? target.height * target.scale : 0
    objectName: "bootfx"
    width: sw; height: sh
    z: 90

    property real t: 0            // 0..1 progress
    property real jx: 0           // jitter
    property real split: 0        // RGB split distance
    property real flick: 1        // main copy opacity
    property var slices: []

    ShaderEffectSource {
        id: src
        sourceItem: fx.target
        hideSource: true
        live: true
        visible: false
        textureSize: Qt.size(Math.max(1, fx.target ? fx.target.width * fx.k * fx.target.scale : 1), Math.max(1, fx.target ? fx.target.height * fx.k * fx.target.scale : 1))
    }

    // ---- glitch / blip
    Item {
        anchors.fill: parent
        visible: fx.mode === "glitch" || fx.mode === "blip"
        MultiEffect {
            x: -fx.split + fx.jx; width: fx.sw; height: fx.sh; source: src
            colorization: 1; colorizationColor: "#00e5ff"; opacity: 0.55 * (fx.split > 0 ? 1 : 0)
        }
        MultiEffect {
            x: fx.split + fx.jx * 0.5; width: fx.sw; height: fx.sh; source: src
            colorization: 1; colorizationColor: "#ff2fd0"; opacity: 0.45 * (fx.split > 0 ? 1 : 0)
        }
        ShaderEffectSource { x: fx.jx; width: fx.sw; height: fx.sh; sourceItem: src; opacity: fx.flick }
        Repeater {
            model: fx.slices
            Rectangle {
                x: modelData[0] * fx.sw; y: modelData[1] * fx.sh; width: modelData[2] * fx.sw; height: modelData[3]
                color: modelData[4] ? Qt.rgba(0.31, 0.85, 1, 0.55) : Qt.rgba(1, 0.2, 0.8, 0.4)
            }
        }
    }

    // ---- scan reveal
    Item {
        anchors.fill: parent
        visible: fx.mode === "scan"
        Item {
            width: fx.sw; height: fx.sh * fx.t; clip: true
            ShaderEffectSource { width: fx.sw; height: fx.sh; sourceItem: src }
        }
        Rectangle {
            y: fx.sh * fx.t - 1; x: -4; width: fx.sw + 8; height: 2
            color: "#bfe8ff"; opacity: 1 - fx.t * 0.6
            Rectangle { anchors.centerIn: parent; width: parent.width; height: 8; color: Qt.rgba(0.31, 0.71, 1, 0.25) }
        }
    }

    // ---- crt switch-on
    Item {
        anchors.fill: parent
        visible: fx.mode === "crt"
        readonly property real p1: Math.min(1, fx.t / 0.35)              // line grows horizontally
        readonly property real p2: Math.max(0, (fx.t - 0.35) / 0.65)     // then opens vertically
        ShaderEffectSource {
            width: fx.sw; height: fx.sh; sourceItem: src
            transform: Scale { origin.x: fx.sw / 2; origin.y: fx.sh / 2; xScale: 1; yScale: Math.max(0.02, parent.p2) }
            opacity: parent.p2 > 0 ? 1 : 0
        }
        Rectangle {
            anchors.verticalCenter: parent.verticalCenter; anchors.horizontalCenter: parent.horizontalCenter
            width: fx.sw * parent.p1; height: 2; color: "#e6f8ff"
            opacity: 1 - parent.p2
        }
    }

    // ---- driver
    property real elapsed: 0
    Timer {
        id: tick
        interval: 33; repeat: true; running: fx.target !== null
        onTriggered: {
            fx.elapsed += interval;
            fx.t = Math.min(1, fx.elapsed / fx.duration);
            if (fx.mode === "glitch" || fx.mode === "blip") {
                const strength = fx.mode === "blip" ? 0.5 : 1;
                const calm = fx.t > 0.75;                   // settle at the end
                fx.jx = calm ? 0 : (Math.random() - 0.5) * 8 * strength;
                fx.split = calm ? 0 : Math.random() * 4 * strength + 0.5;
                fx.flick = calm ? 1 : (Math.random() < (fx.mode === "blip" ? 0.15 : 0.35) ? Math.random() * 0.4 : 1);
                const sl = [];
                const n = calm ? 0 : Math.floor(Math.random() * (fx.mode === "blip" ? 3 : 5));
                for (let i = 0; i < n; ++i) sl.push([Math.random() * 0.6, Math.random(), 0.2 + Math.random() * 0.6, 1 + Math.random() * 3, Math.random() < 0.6]);
                fx.slices = sl;
            }
            if (fx.t >= 1) { stop(); fx.finished(); fx.destroy(); }
        }
    }
}
