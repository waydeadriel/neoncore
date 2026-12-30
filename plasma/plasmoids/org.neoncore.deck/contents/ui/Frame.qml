import QtQuick
import QtQuick.Shapes

// decorative frame, in the stage's 1280x720 coordinates
Item {
    id: fr
    property HudTheme theme
    width: 1280; height: 720

    Shape {
        anchors.fill: parent
        // top band: outer contour
        ShapePath {
            strokeColor: fr.theme.line; strokeWidth: 1.4; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
            startX: 0; startY: 7
            PathLine { x: 214; y: 7 } PathLine { x: 240; y: 30 } PathLine { x: 452; y: 30 } PathLine { x: 468; y: 46 }
            PathLine { x: 812; y: 46 } PathLine { x: 828; y: 30 } PathLine { x: 1040; y: 30 } PathLine { x: 1066; y: 7 } PathLine { x: 1280; y: 7 }
        }
        // top band: inner parallel line and fill
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.35); strokeWidth: 1
            fillColor: Qt.rgba(0.04, 0.12, 0.26, 0.35); joinStyle: ShapePath.MiterJoin
            startX: 246; startY: 0
            PathLine { x: 1034; y: 0 } PathLine { x: 1034; y: 24 } PathLine { x: 822; y: 24 } PathLine { x: 806; y: 40 }
            PathLine { x: 474; y: 40 } PathLine { x: 458; y: 24 } PathLine { x: 246; y: 24 } PathLine { x: 246; y: 0 }
        }
        // left rail with a kink
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.5); strokeWidth: 1.2; fillColor: "transparent"
            startX: 4; startY: 90
            PathLine { x: 4; y: 300 } PathLine { x: 12; y: 312 } PathLine { x: 12; y: 520 } PathLine { x: 4; y: 532 } PathLine { x: 4; y: 600 }
        }
        // right rail (behind the app strip)
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.5); strokeWidth: 1.2; fillColor: "transparent"
            startX: 1240; startY: 70
            PathLine { x: 1240; y: 300 } PathLine { x: 1232; y: 312 } PathLine { x: 1232; y: 520 } PathLine { x: 1240; y: 532 } PathLine { x: 1240; y: 668 }
        }
        // bottom band with the central arch (the dock sits inside it)
        ShapePath {
            strokeColor: fr.theme.line; strokeWidth: 1.4; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
            startX: 0; startY: 712
            PathLine { x: 150; y: 712 } PathLine { x: 176; y: 694 } PathLine { x: 388; y: 694 }
            PathArc { x: 892; y: 694; radiusX: 260; radiusY: 70; useLargeArc: false }
            PathLine { x: 1104; y: 694 } PathLine { x: 1130; y: 712 } PathLine { x: 1280; y: 712 }
        }
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.35); strokeWidth: 1; fillColor: "transparent"
            startX: 400; startY: 704
            PathArc { x: 880; y: 704; radiusX: 250; radiusY: 66; useLargeArc: false }
        }
        // centre ellipse arcs around the core
        ShapePath {
            strokeColor: Qt.rgba(0.31, 0.71, 1, 0.22); strokeWidth: 1; fillColor: "transparent"
            startX: 352; startY: 300
            PathArc { x: 928; y: 300; radiusX: 300; radiusY: 220; useLargeArc: false }
            PathMove { x: 380; y: 480 }
            PathArc { x: 900; y: 480; radiusX: 300; radiusY: 220; useLargeArc: false; direction: PathArc.Counterclockwise }
        }
    }

    // bottom-left corner figure: swirl arcs and rings
    Repeater {
        model: [[60, 0.55], [46, 0.35], [32, 0.6]]
        Shape {
            x: 34 - modelData[0]; y: 690 - modelData[0]
            width: modelData[0] * 2; height: width
            ShapePath {
                strokeColor: Qt.rgba(0.31, 0.71, 1, modelData[1]); strokeWidth: index === 1 ? 4 : 1.4; fillColor: "transparent"
                PathAngleArc { centerX: modelData[0]; centerY: modelData[0]; radiusX: modelData[0] - 2; radiusY: modelData[0] - 2; startAngle: -90 + index * 40; sweepAngle: 200 - index * 30 }
            }
        }
    }
    Rectangle { x: 92; y: 630; width: 30; height: 30; radius: 15; color: "transparent"; border.color: fr.theme.line; border.width: 1.2 }
    Rectangle { x: 102; y: 640; width: 10; height: 10; radius: 5; color: fr.theme.line; opacity: 0.6 }
    // bottom-right corner figure: chevrons and ring
    Repeater {
        model: 4
        Text { x: 1180 + index * 14; y: 690; text: "❯"; color: fr.theme.line; opacity: 0.3 + index * 0.18; font.pixelSize: 14 }
    }
    Rectangle { x: 1146; y: 680; width: 26; height: 26; radius: 13; color: "transparent"; border.color: fr.theme.line; border.width: 1.2 }
    // tick marks along the top band
    Repeater {
        model: 24
        Rectangle { x: 486 + index * 13.5; y: 42; width: 1; height: index % 4 === 0 ? 6 : 3; color: fr.theme.line; opacity: 0.6 }
    }
}
