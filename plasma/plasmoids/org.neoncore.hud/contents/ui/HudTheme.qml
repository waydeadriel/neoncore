import QtQuick

// NeonCore HUD palette: ice-blue, red only for alerts
QtObject {
    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color faint: Qt.rgba(0.31, 0.71, 1.0, 0.18)
    readonly property color glass: Qt.rgba(0.06, 0.16, 0.30, 0.35)
    readonly property color warn: "#ffb02e"
    readonly property color alert: "#ff4a4a"
    readonly property string head: "Orbitron"
    readonly property string mono: "JetBrains Mono"
}
