import QtQuick
import QtQuick.Shapes
import QtQuick.Controls as QQC2

// complex search plate: hex-ended field, notched inner frame, lens button, run chevron,
// segment rails that light while typing, a tab label and a ticked underline
Item {
    id: sb
    property HudTheme theme
    property string label: "SEARCH // RUN"
    signal submitted(string text)
    width: 150; height: 40

    readonly property bool typing: field.activeFocus && field.text.length > 0

    // tab label
    Shape {
        x: 10; y: 0; width: 70; height: 9
        ShapePath {
            strokeColor: sb.theme.line; strokeWidth: 0.8; fillColor: Qt.rgba(0.06, 0.18, 0.36, 0.9)
            startX: 0; startY: 9
            PathLine { x: 6; y: 0 } PathLine { x: 64; y: 0 } PathLine { x: 70; y: 9 } PathLine { x: 0; y: 9 }
        }
    }
    Text { x: 16; y: 0.5; text: sb.label; color: sb.theme.bright; font.family: sb.theme.label; font.bold: true; font.pixelSize: 6+1; font.letterSpacing: 1 }

    // body
    Shape {
        x: 0; y: 9; width: sb.width; height: 22
        ShapePath {
            strokeColor: sb.typing ? sb.theme.bright : sb.theme.line; strokeWidth: 1.1
            fillColor: Qt.rgba(0.03, 0.10, 0.22, 0.85); joinStyle: ShapePath.MiterJoin
            startX: 8; startY: 0
            PathLine { x: sb.width - 8; y: 0 } PathLine { x: sb.width; y: 11 } PathLine { x: sb.width - 8; y: 22 }
            PathLine { x: 8; y: 22 } PathLine { x: 0; y: 11 } PathLine { x: 8; y: 0 }
        }
        // inner notched frame
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.4); strokeWidth: 0.6; fillColor: "transparent"
            startX: 26; startY: 3
            PathLine { x: sb.width - 30; y: 3 } PathLine { x: sb.width - 26; y: 7 } PathLine { x: sb.width - 26; y: 19 }
            PathLine { x: 30; y: 19 } PathLine { x: 26; y: 15 } PathLine { x: 26; y: 3 }
        }
    }
    // lens button
    Item {
        x: 6; y: 12; width: 16; height: 16
        Rectangle { anchors.fill: parent; radius: 8; color: Qt.rgba(0.06, 0.18, 0.36, 1); border.color: sb.theme.line; border.width: 0.8 }
        Rectangle { x: 4; y: 4; width: 6.5; height: 6.5; radius: 3.25; color: "transparent"; border.color: sb.theme.bright; border.width: 1 }
        Rectangle { x: 9.5; y: 10; width: 3.5; height: 1.2; rotation: 45; color: sb.theme.bright }
    }
    QQC2.TextField {
        id: field
        x: 30; y: 11; width: sb.width - 62; height: 18
        background: Item {}
        padding: 0
        color: sb.theme.bright
        placeholderText: "type a command or search"
        placeholderTextColor: sb.theme.dim
        font.family: sb.theme.mono; font.pixelSize: 7+1
        verticalAlignment: TextInput.AlignVCenter
        onAccepted: { sb.submitted(text); text = "" }
    }
    // run chevron
    Item {
        x: sb.width - 26; y: 12; width: 18; height: 16
        Text { anchors.centerIn: parent; text: "❯❯"; color: goMouse.containsMouse || sb.typing ? sb.theme.bright : sb.theme.line; font.pixelSize: 8+1 }
        MouseArea { id: goMouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: field.accepted() }
    }
    // segment rails, lit while typing
    Row {
        x: 10; y: 33; spacing: 2
        Repeater {
            model: 14
            Rectangle { width: 7; height: 2; color: sb.typing && index < field.text.length ? sb.theme.bright : sb.theme.faint }
        }
    }
    Row {
        x: sb.width - 40; y: 33; spacing: 3
        Repeater { model: 4; Rectangle { width: 2; height: 2; radius: 1; color: index === 0 ? sb.theme.ok : sb.theme.dim } }
    }
    // ticked underline
    Rectangle { x: 6; y: 38; width: sb.width - 12; height: 0.8; color: sb.theme.dim }
    Repeater { model: 12; Rectangle { x: 6 + index * (sb.width - 12) / 11; y: 36; width: 0.8; height: 2.5; color: sb.theme.dim } }
}
