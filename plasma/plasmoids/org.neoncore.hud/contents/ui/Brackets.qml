import QtQuick

// HUD frame: corner brackets plus a faint glass panel behind the module
Item {
    id: b
    property color color: "#4fb4ff"
    property real arm: 18
    property real weight: 2
    property bool glassFill: true

    Rectangle {
        visible: b.glassFill
        anchors.fill: parent
        anchors.margins: b.weight * 2
        color: Qt.rgba(0.06, 0.16, 0.30, 0.28)
        border.color: Qt.rgba(0.31, 0.71, 1.0, 0.12)
        border.width: 1
    }
    Repeater {
        model: 4
        Item {
            readonly property bool r: index % 2 === 1
            readonly property bool d: index > 1
            x: r ? b.width - width : 0
            y: d ? b.height - height : 0
            width: b.arm; height: b.arm
            Rectangle { width: parent.width; height: b.weight; color: b.color; y: parent.d ? parent.height - height : 0 }
            Rectangle { height: parent.height; width: b.weight; color: b.color; x: parent.r ? parent.width - width : 0 }
        }
    }
}
