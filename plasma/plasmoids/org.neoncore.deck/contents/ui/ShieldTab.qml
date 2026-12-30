import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

// complex launch shield: double contour, flared wings, inset panel, top notch, LEDs, label plate
Item {
    id: t
    property string label
    property string icon
    property HudTheme theme
    signal clicked()
    width: 58; height: 50
    readonly property bool hot: mouse.containsMouse
    property real mag: hot ? 1.22 : 1
    scale: mag
    transformOrigin: Item.Top
    z: hot ? 10 : 0
    Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutBack; easing.overshoot: 2 } }
    onHotChanged: if (hot) { sweep.restart(); pulse.restart(); }
    // halo pulse behind the shield
    Rectangle {
        id: halo; anchors.horizontalCenter: parent.horizontalCenter; y: -4; width: 40; height: 40; radius: 20
        color: "transparent"; border.color: t.theme.bright; border.width: 1.2; opacity: 0
        ParallelAnimation {
            id: pulse
            NumberAnimation { target: halo; property: "scale"; from: 0.6; to: 1.5; duration: 520; easing.type: Easing.OutCubic }
            NumberAnimation { target: halo; property: "opacity"; from: 0.8; to: 0; duration: 520 }
        }
    }
    readonly property color edge: hot ? theme.bright : theme.line

    Shape {
        anchors.fill: parent
        // wings
        ShapePath {
            strokeColor: t.edge; strokeWidth: 0.9; fillColor: Qt.rgba(0.31, 0.71, 1, t.hot ? 0.25 : 0.10); joinStyle: ShapePath.MiterJoin
            startX: 0; startY: 6
            PathLine { x: 8; y: 6 } PathLine { x: 10; y: 20 } PathLine { x: 4; y: 16 } PathLine { x: 0; y: 6 }
            PathMove { x: t.width; y: 6 }
            PathLine { x: t.width - 8; y: 6 } PathLine { x: t.width - 10; y: 20 } PathLine { x: t.width - 4; y: 16 } PathLine { x: t.width; y: 6 }
        }
        // outer shield with top notch
        ShapePath {
            strokeColor: t.edge; strokeWidth: 1.2; fillColor: Qt.rgba(0.04, 0.12, 0.26, 0.85); joinStyle: ShapePath.MiterJoin
            startX: 10; startY: 2
            PathLine { x: t.width / 2 - 7; y: 2 } PathLine { x: t.width / 2 - 4; y: 5 } PathLine { x: t.width / 2 + 4; y: 5 }
            PathLine { x: t.width / 2 + 7; y: 2 } PathLine { x: t.width - 10; y: 2 } PathLine { x: t.width - 10; y: 22 }
            PathLine { x: t.width / 2; y: 36 } PathLine { x: 10; y: 22 } PathLine { x: 10; y: 2 }
        }
        // inner contour
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, t.hot ? 0.8 : 0.45); strokeWidth: 0.6; fillColor: Qt.rgba(0.31, 0.71, 1, t.hot ? 0.18 : 0.06)
            startX: 14; startY: 8
            PathLine { x: t.width - 14; y: 8 } PathLine { x: t.width - 14; y: 20 } PathLine { x: t.width / 2; y: 31 }
            PathLine { x: 14; y: 20 } PathLine { x: 14; y: 8 }
        }
        // label plate
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.6); strokeWidth: 0.7; fillColor: Qt.rgba(0.04, 0.12, 0.26, 0.9)
            startX: 8; startY: 40
            PathLine { x: t.width - 8; y: 40 } PathLine { x: t.width - 12; y: 49 } PathLine { x: 12; y: 49 } PathLine { x: 8; y: 40 }
        }
    }
    Rectangle { x: 12.5; y: 4; width: 2; height: 2; radius: 1; color: t.hot ? t.theme.ok : t.theme.dim }
    Rectangle { x: t.width - 14.5; y: 4; width: 2; height: 2; radius: 1; color: t.hot ? t.theme.ok : t.theme.dim }
    Kirigami.Icon { anchors.horizontalCenter: parent.horizontalCenter; y: 9; width: 17; height: 17; source: t.icon; active: t.hot }
    Text {
        anchors.horizontalCenter: parent.horizontalCenter; y: 41
        text: t.label; color: t.theme.bright
        font.family: t.theme.label; font.bold: true; font.pixelSize: 6+1; font.letterSpacing: 1
    }
    // scan line down the shield on hover
    Rectangle {
        id: scan; x: 10; width: t.width - 20; height: 1.5; y: 2; opacity: 0; color: t.theme.bright
        SequentialAnimation {
            id: sweep
            PropertyAction { target: scan; property: "opacity"; value: 0.9 }
            NumberAnimation { target: scan; property: "y"; from: 2; to: 34; duration: 380; easing.type: Easing.InOutQuad }
            NumberAnimation { target: scan; property: "opacity"; to: 0; duration: 120 }
        }
    }
    MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: t.clicked() }
}
