import QtQuick

// "LABEL ........ VALUE" with a dotted leader, like the SYS.STATUS block
Item {
    id: s
    property string label
    property string value
    property color valueColor: theme.bright
    property HudTheme theme
    property int size: 13
    implicitHeight: lab.implicitHeight + 3

    Text {
        id: lab
        text: s.label
        color: s.theme.line
        font.family: s.theme.mono
        font.pixelSize: s.size
        font.letterSpacing: 1
    }
    Text {
        id: val
        anchors.right: parent.right
        text: s.value
        color: s.valueColor
        font.family: s.theme.mono
        font.pixelSize: s.size
        font.bold: true
        font.letterSpacing: 1
    }
    Text {
        anchors.left: lab.right
        anchors.right: val.left
        anchors.leftMargin: 6
        anchors.rightMargin: 6
        clip: true
        text: ".".repeat(80)
        color: s.theme.dim
        font.family: s.theme.mono
        font.pixelSize: s.size
        elide: Text.ElideNone
    }
}
