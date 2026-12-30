import QtQuick

// NeonCore deck palette and font roles
QtObject {
    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color faint: Qt.rgba(0.31, 0.71, 1.0, 0.18)
    readonly property color glass: Qt.rgba(0.06, 0.16, 0.30, 0.40)
    readonly property color warn: "#ffb02e"
    readonly property color gold: "#f2c14e"
    readonly property color alert: "#ff4a4a"
    readonly property color ok: "#4dff9a"
    readonly property string head: "Orbitron"         // a few headers only
    readonly property string label: "Rajdhani"        // labels and buttons
    readonly property string mono: "Share Tech Mono"  // data readouts
    readonly property string digit: "DSEG7 Classic"  // clock and big numbers
}
