import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

// arc-pill place button: ringed cap with an icon, a hooked arc, and a label pill
Item {
    id: b
    property string label
    property string icon
    property HudTheme theme
    signal clicked()
    width: 110; height: 30
    readonly property bool hot: mouse.containsMouse
    property real mag: hot ? 1.16 : 1          // set by the list for dock-style neighbour magnification
    scale: mag
    transformOrigin: Item.Left
    z: hot ? 10 : 0
    Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack; easing.overshoot: 2 } }
    onHotChanged: if (hot) sheen.restart()

    Shape {
        anchors.fill: parent
        // hooked "C" arc from the cap into the pill
        ShapePath {
            strokeColor: b.hot ? b.theme.bright : b.theme.line; strokeWidth: 1.4; fillColor: "transparent"
            PathAngleArc { centerX: 15; centerY: 15; radiusX: 14; radiusY: 14; startAngle: 40; sweepAngle: 280 }
        }
        ShapePath {
            strokeColor: b.hot ? b.theme.bright : b.theme.line; strokeWidth: 0.9
            fillColor: b.hot ? Qt.rgba(0.31, 0.71, 1, 0.28) : Qt.rgba(0.06, 0.16, 0.30, 0.6); joinStyle: ShapePath.MiterJoin
            startX: 26; startY: 8
            PathLine { x: b.width - 4; y: 8 } PathLine { x: b.width; y: 12 } PathLine { x: b.width; y: 22 }
            PathLine { x: 30; y: 22 } PathLine { x: 26; y: 18 } PathLine { x: 26; y: 8 }
        }
    }
    Rectangle { x: 4; y: 4; width: 22; height: 22; radius: 11; color: Qt.rgba(0.02, 0.06, 0.15, 0.95); border.color: b.theme.dim; border.width: 0.8 }
    Kirigami.Icon { x: 7.5; y: 7.5; width: 15; height: 15; source: b.icon; active: b.hot }
    Text {
        x: b.hot ? 38 : 36; y: 9.5; text: b.label; color: b.hot ? "#ffffff" : b.theme.bright
        font.family: b.theme.label; font.bold: true; font.pixelSize: 8+1; font.letterSpacing: b.hot ? 2.4 : 1.5
        Behavior on x { NumberAnimation { duration: 140 } }
        Behavior on font.letterSpacing { NumberAnimation { duration: 140 } }
    }
    Rectangle { x: b.width - 12; y: 14; width: 6; height: 2; color: b.theme.line; visible: !b.hot }
    Text {   // chevron that slides in on hover
        x: b.hot ? b.width - 14 : b.width - 22; y: 8; text: "❯"; color: b.theme.bright; font.pixelSize: 10; font.bold: true
        opacity: b.hot ? 1 : 0
        Behavior on x { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
        Behavior on opacity { NumberAnimation { duration: 120 } }
    }
    // light sweep across the pill when the cursor arrives
    Item {
        x: 26; y: 8; width: b.width - 26; height: 14; clip: true
        Rectangle {
            id: sheenBar; width: 18; height: 14; x: -24; rotation: 0; opacity: 0.85
            gradient: Gradient { orientation: Gradient.Horizontal
                GradientStop { position: 0; color: "transparent" } GradientStop { position: 0.5; color: Qt.rgba(0.8, 0.95, 1, 0.55) } GradientStop { position: 1; color: "transparent" } }
        }
        NumberAnimation { id: sheen; target: sheenBar; property: "x"; from: -24; to: b.width; duration: 420; easing.type: Easing.InOutQuad }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
}
