/*
 * SPDX-FileCopyrightText: 2020 Carson Black <uhhadd@gmail.com>
 * NeonCore HUD restyle.
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Shapes

import org.kde.kirigami 2.12 as Kirigami

AbstractButton {
    id: controlRoot

    property bool menuIsOpen: false

    signal activated()

    hoverEnabled: true
    onHoveredChanged: if (hovered && menuIsOpen) { activated(); }
    onPressed: activated()

    enum State {
        Rest,
        Hover,
        Down
    }

    property int menuState: {
        if (down) {
            return MenuDelegate.State.Down;
        } else if (hovered && !menuIsOpen) {
            return MenuDelegate.State.Hover;
        }
        return MenuDelegate.State.Rest;
    }

    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color gold: "#f2c14e"
    readonly property real slant: 6

    Kirigami.MnemonicData.controlType: Kirigami.MnemonicData.SecondaryControl
    Kirigami.MnemonicData.label: text

    topPadding: 4
    bottomPadding: 4
    leftPadding: 11
    rightPadding: 11

    Accessible.description: i18nc("@info:usagetip", "Open a menu")

    background: Item {
        Shape {
            id: hl
            anchors.fill: parent
            anchors.topMargin: 5; anchors.bottomMargin: 5
            visible: controlRoot.menuState !== MenuDelegate.State.Rest
            readonly property real w: width
            readonly property real h: height
            ShapePath {
                strokeColor: controlRoot.menuState === MenuDelegate.State.Down ? controlRoot.bright : controlRoot.line
                strokeWidth: 1.1
                fillColor: controlRoot.menuState === MenuDelegate.State.Down ? Qt.rgba(0.14, 0.40, 0.75, 0.6) : Qt.rgba(0.31, 0.71, 1, 0.14)
                joinStyle: ShapePath.MiterJoin
                startX: controlRoot.slant; startY: 0
                PathLine { x: hl.w; y: 0 }
                PathLine { x: hl.w - controlRoot.slant; y: hl.h }
                PathLine { x: 0; y: hl.h }
                PathLine { x: controlRoot.slant; y: 0 }
            }
        }
        Rectangle {   // gold underline on the open menu
            visible: controlRoot.menuState === MenuDelegate.State.Down
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height - 4; width: hl.width - 16; height: 2
            color: controlRoot.gold
        }
        Rectangle {   // faint separator tick between items
            anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
            width: 1; height: 8
            color: controlRoot.line; opacity: 0.35
            visible: controlRoot.menuState === MenuDelegate.State.Rest
        }
    }

    contentItem: Text {
        text: controlRoot.Kirigami.MnemonicData.richTextLabel
        textFormat: Text.StyledText
        verticalAlignment: Text.AlignVCenter
        horizontalAlignment: Text.AlignHCenter
        elide: Text.ElideRight
        font.family: "Rajdhani"
        font.bold: true
        font.pixelSize: 12
        font.letterSpacing: 1.2
        font.capitalization: Font.AllUppercase
        color: controlRoot.menuState === MenuDelegate.State.Rest ? controlRoot.line : controlRoot.bright
    }
}
