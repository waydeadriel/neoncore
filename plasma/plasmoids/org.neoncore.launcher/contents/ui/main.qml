import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker

// NeonCore HUD application launcher (same models as Kickoff: favourites, categories, search, power).
PlasmoidItem {
    id: root
    Plasmoid.icon: Qt.resolvedUrl("blackarc.png")
    switchWidth: -1
    switchHeight: -1
    hideOnWindowDeactivate: true

    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color faint: Qt.rgba(0.31, 0.71, 1, 0.13)
    readonly property color gold: "#f2c14e"
    readonly property color alert: "#ff4a4a"

    property string query: ""

    Kicker.RootModel {
        id: rootModel
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showSeparators: false
        showTopLevelItems: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: false
        Component.onCompleted: {
            favoritesModel.initForClient("org.kde.plasma.kickoff.favorites.instance-" + Plasmoid.id);
            refresh();
        }
    }
    Kicker.RunnerModel {
        id: runner
        query: root.query
        appletInterface: root
        mergeResults: true
        favoritesModel: rootModel.favoritesModel
    }
    Kicker.SystemModel { id: sys; favoritesModel: rootModel.systemFavoritesModel }
    Kicker.RecentUsageModel { id: frequent; favoritesModel: rootModel.favoritesModel; ordering: 1 }

    Component.onCompleted: {
        if (Plasmoid.hasOwnProperty("activationTogglesExpanded")) Plasmoid.activationTogglesExpanded = true;
    }

    // ------------------------------------------------------------------ panel button
    compactRepresentation: MouseArea {
        id: btn
        hoverEnabled: true
        Layout.minimumWidth: 34
        Layout.preferredWidth: 34
        onClicked: root.expanded = !root.expanded
        Shape {
            id: hex
            anchors.centerIn: parent
            width: 30; height: 30
            readonly property real w: width
            ShapePath {   // hexagon housing
                strokeColor: root.expanded || btn.containsMouse ? root.bright : root.line; strokeWidth: 1.2
                fillColor: root.expanded ? Qt.rgba(0.14, 0.40, 0.75, 0.55) : Qt.rgba(0.04, 0.12, 0.26, 0.7)
                joinStyle: ShapePath.MiterJoin
                startX: hex.w * 0.25; startY: 1
                PathLine { x: hex.w * 0.75; y: 1 } PathLine { x: hex.w - 1; y: hex.w / 2 } PathLine { x: hex.w * 0.75; y: hex.w - 1 }
                PathLine { x: hex.w * 0.25; y: hex.w - 1 } PathLine { x: 1; y: hex.w / 2 } PathLine { x: hex.w * 0.25; y: 1 }
            }
        }
        Image {
            anchors.centerIn: parent
            width: parent.height * 0.62; height: width
            source: "blackarc.png"; sourceSize.width: 128; fillMode: Image.PreserveAspectFit; smooth: true; mipmap: true
        }
    }

    // ------------------------------------------------------------------ popup
    fullRepresentation: Item {
        id: pop
        Layout.minimumWidth: 800
        Layout.minimumHeight: 560
        Layout.preferredWidth: 800
        Layout.preferredHeight: 560
        focus: true

        property int cat: -2   // -2 favourites, -1 frequent, >=0 rootModel row
        readonly property bool searching: root.query.length > 0
        readonly property var appsModel: {
            if (searching) return runner.count ? runner.modelForRow(0) : null;
            if (cat === -2) return rootModel.favoritesModel;
            if (cat === -1) return frequent;
            return rootModel.modelForRow(cat);
        }
        readonly property string section: {
            if (searching) return "SEARCH // " + root.query.toUpperCase();
            if (cat === -2) return "FAVOURITES";
            if (cat === -1) return "FREQUENT";
            return String(rootModel.data(rootModel.index(cat, 0), Qt.DisplayRole) || "").toUpperCase();
        }

        function launch(i) {
            if (!grid.model || i < 0) return;
            if (grid.model.trigger(i, "", null)) root.expanded = false;
            else root.expanded = false;
        }

        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) {
                    search.text = ""; pop.cat = rootModel.favoritesModel.count > 0 ? -2 : 0;
                    search.forceActiveFocus();
                }
            }
        }

        // ---- frame
        Shape {
            anchors.fill: parent
            ShapePath {
                strokeColor: root.line; strokeWidth: 1.4; joinStyle: ShapePath.MiterJoin
                fillGradient: LinearGradient {
                    x1: 0; y1: 0; x2: 0; y2: pop.height
                    GradientStop { position: 0; color: Qt.rgba(0.02, 0.06, 0.15, 0.96) }
                    GradientStop { position: 1; color: Qt.rgba(0.01, 0.03, 0.09, 0.97) }
                }
                startX: 18; startY: 1
                PathLine { x: pop.width - 220; y: 1 } PathLine { x: pop.width - 208; y: 8 } PathLine { x: pop.width - 18; y: 8 }
                PathLine { x: pop.width - 1; y: 25 } PathLine { x: pop.width - 1; y: pop.height - 18 } PathLine { x: pop.width - 18; y: pop.height - 1 }
                PathLine { x: 18; y: pop.height - 1 } PathLine { x: 1; y: pop.height - 18 } PathLine { x: 1; y: 18 } PathLine { x: 18; y: 1 }
            }
            ShapePath {   // gold corner brackets
                strokeColor: root.gold; strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                startX: 4; startY: 34
                PathLine { x: 4; y: 20 } PathLine { x: 20; y: 4 } PathLine { x: 60; y: 4 }
                PathMove { x: pop.width - 4; y: pop.height - 34 }
                PathLine { x: pop.width - 4; y: pop.height - 20 } PathLine { x: pop.width - 20; y: pop.height - 4 } PathLine { x: pop.width - 60; y: pop.height - 4 }
            }
            ShapePath {   // dividers
                strokeColor: Qt.rgba(0.31, 0.71, 1, 0.4); strokeWidth: 1; fillColor: "transparent"
                startX: 14; startY: 66
                PathLine { x: pop.width - 14; y: 66 }
                PathMove { x: 206; y: 76 } PathLine { x: 206; y: pop.height - 60 }
                PathMove { x: 14; y: pop.height - 52 } PathLine { x: pop.width - 14; y: pop.height - 52 }
            }
        }
        Canvas {   // tick rail under the header
            x: 14; y: 67; width: parent.width - 28; height: 6
            onWidthChanged: requestPaint()
            onPaint: {
                const c = getContext("2d"); c.reset();
                c.strokeStyle = "rgba(79,180,255,0.35)"; c.lineWidth = 1; c.beginPath();
                for (let x = 0; x < width; x += 8) { const b = (x / 8) % 8 === 0; c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, b ? 6 : 3); }
                c.stroke();
            }
        }

        // ---- header
        Image {
            x: 18; y: 12; width: 64; height: 44
            source: "blackarc.png"; sourceSize.width: 256; fillMode: Image.PreserveAspectFit; mipmap: true
        }
        Column {
            x: 90; y: 14; spacing: 0
            Text { text: "NEONCORE // APPLICATION INDEX"; color: root.bright; font.family: "Orbitron"; font.pixelSize: 13; font.letterSpacing: 2 }
            Text { text: rootModel.count + " SECTORS  ·  OPERATOR CONSOLE"; color: root.line; font.family: "Share Tech Mono"; font.pixelSize: 10 }
        }
        // search field
        Item {
            id: searchBox
            x: pop.width - 330; y: 18; width: 312; height: 34
            Shape {
                anchors.fill: parent
                ShapePath {
                    strokeColor: search.activeFocus ? root.bright : root.line; strokeWidth: 1.3; joinStyle: ShapePath.MiterJoin
                    fillColor: Qt.rgba(0.04, 0.12, 0.26, 0.85)
                    startX: 14; startY: 0
                    PathLine { x: searchBox.width - 14; y: 0 } PathLine { x: searchBox.width; y: 17 } PathLine { x: searchBox.width - 14; y: 34 }
                    PathLine { x: 14; y: 34 } PathLine { x: 0; y: 17 } PathLine { x: 14; y: 0 }
                }
            }
            Kirigami.Icon { x: 14; anchors.verticalCenter: parent.verticalCenter; width: 16; height: 16; source: "search" }
            QQC2.TextField {
                id: search
                x: 36; width: parent.width - 80; anchors.verticalCenter: parent.verticalCenter
                background: null
                color: root.bright
                placeholderText: "search apps, files, commands"
                placeholderTextColor: Qt.rgba(0.31, 0.71, 1, 0.55)
                font.family: "Share Tech Mono"; font.pixelSize: 13
                onTextChanged: root.query = text
                Keys.onDownPressed: { grid.forceActiveFocus(); grid.currentIndex = 0; }
                Keys.onReturnPressed: pop.launch(Math.max(0, grid.currentIndex))
                Keys.onEnterPressed: pop.launch(Math.max(0, grid.currentIndex))
                Keys.onEscapePressed: { if (text) text = ""; else root.expanded = false; }
            }
            Row {   // segment rail that fills with the query length
                anchors.right: parent.right; anchors.rightMargin: 18; anchors.verticalCenter: parent.verticalCenter; spacing: 2
                Repeater { model: 6; Rectangle { width: 3; height: 12; color: index < search.text.length ? root.line : root.faint } }
            }
        }

        // ---- sidebar
        ListView {
            id: side
            x: 14; y: 80; width: 184; height: pop.height - 80 - 60
            clip: true; spacing: 2
            boundsBehavior: Flickable.StopAtBounds
            header: Column {
                width: side.width; spacing: 2
                bottomPadding: 6
                Repeater {
                    model: [["FAVOURITES", "starred-symbolic", -2], ["FREQUENT", "view-history", -1]]
                    SideItem { label: modelData[0]; icon: modelData[1]; rowId: modelData[2] }
                }
                Rectangle { width: parent.width - 10; height: 1; color: root.faint }
            }
            model: rootModel
            delegate: SideItem {
                required property int index
                required property var model
                label: String(model.display || "").toUpperCase()
                icon: model.decoration
                rowId: index
            }
            QQC2.ScrollBar.vertical: QQC2.ScrollBar { width: 4 }
        }
        component SideItem: Item {
            id: si
            property string label
            property var icon
            property int rowId
            readonly property bool current: pop.cat === rowId && !pop.searching
            width: side.width - 6; height: 26
            Rectangle {
                anchors.fill: parent
                color: si.current ? Qt.rgba(0.14, 0.40, 0.75, 0.45) : sm.containsMouse ? Qt.rgba(0.31, 0.71, 1, 0.12) : "transparent"
                border.color: si.current ? root.line : "transparent"; border.width: 1
            }
            Rectangle { visible: si.current; width: 3; height: parent.height; color: root.gold }
            Kirigami.Icon { x: 10; anchors.verticalCenter: parent.verticalCenter; width: 16; height: 16; source: si.icon }
            Text {
                x: 34; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 40; elide: Text.ElideRight
                text: si.label; color: si.current ? root.bright : root.line
                font.family: "Rajdhani"; font.bold: true; font.pixelSize: 12; font.letterSpacing: 1
            }
            MouseArea {
                id: sm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                onClicked: { search.text = ""; pop.cat = si.rowId; grid.currentIndex = -1; }
            }
        }

        // ---- app grid
        Text {
            x: 222; y: 80
            text: "◆ " + pop.section + "   [" + (grid.count) + "]"
            color: root.gold; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 12; font.letterSpacing: 1.5
            width: pop.width - 240; elide: Text.ElideRight
        }
        GridView {
            id: grid
            x: 218; y: 102; width: pop.width - 232; height: pop.height - 102 - 60
            clip: true
            cellWidth: Math.floor(width / 5); cellHeight: 104
            model: pop.appsModel
            currentIndex: -1
            keyNavigationEnabled: true
            boundsBehavior: Flickable.StopAtBounds
            Keys.onReturnPressed: pop.launch(currentIndex)
            Keys.onEnterPressed: pop.launch(currentIndex)
            Keys.onEscapePressed: root.expanded = false
            Keys.onPressed: (ev) => {
                if (ev.text && ev.text.length === 1 && ev.text.charCodeAt(0) > 32) { search.forceActiveFocus(); search.text += ev.text; ev.accepted = true; }
            }
            QQC2.ScrollBar.vertical: QQC2.ScrollBar { width: 4 }
            delegate: Item {
                id: tile
                required property int index
                required property var model
                width: grid.cellWidth; height: grid.cellHeight
                readonly property bool hot: grid.currentIndex === index || tm.containsMouse
                readonly property real bw: width - 12
                readonly property real bh: height - 10
                readonly property real c: 12
                Shape {
                    x: 6; y: 4; width: tile.bw; height: tile.bh
                    ShapePath {
                        strokeColor: tile.hot ? root.bright : Qt.rgba(0.31, 0.71, 1, 0.35); strokeWidth: tile.hot ? 1.5 : 1
                        joinStyle: ShapePath.MiterJoin
                        fillGradient: LinearGradient {
                            x1: 0; y1: 0; x2: 0; y2: tile.bh
                            GradientStop { position: 0; color: tile.hot ? Qt.rgba(0.14, 0.40, 0.75, 0.55) : Qt.rgba(0.05, 0.14, 0.30, 0.45) }
                            GradientStop { position: 1; color: Qt.rgba(0.02, 0.05, 0.13, 0.6) }
                        }
                        startX: tile.c; startY: 0
                        PathLine { x: tile.bw - tile.c; y: 0 } PathLine { x: tile.bw; y: tile.c } PathLine { x: tile.bw; y: tile.bh - tile.c }
                        PathLine { x: tile.bw - tile.c; y: tile.bh } PathLine { x: tile.c; y: tile.bh } PathLine { x: 0; y: tile.bh - tile.c }
                        PathLine { x: 0; y: tile.c } PathLine { x: tile.c; y: 0 }
                    }
                    ShapePath {
                        strokeColor: tile.hot ? root.gold : "transparent"; strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                        startX: 1; startY: tile.c + 6
                        PathLine { x: 1; y: tile.c } PathLine { x: tile.c; y: 1 } PathLine { x: tile.c + 6; y: 1 }
                        PathMove { x: tile.bw - 1; y: tile.bh - tile.c - 6 }
                        PathLine { x: tile.bw - 1; y: tile.bh - tile.c } PathLine { x: tile.bw - tile.c; y: tile.bh - 1 } PathLine { x: tile.bw - tile.c - 6; y: tile.bh - 1 }
                    }
                }
                Kirigami.Icon {
                    anchors.horizontalCenter: parent.horizontalCenter; y: 14
                    width: 42; height: 42
                    source: tile.model.decoration
                    active: tile.hot
                }
                Text {
                    x: 10; y: 62; width: parent.width - 20; height: 30
                    horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignTop
                    wrapMode: Text.Wrap; maximumLineCount: 2; elide: Text.ElideRight
                    text: tile.model.display || ""
                    color: tile.hot ? root.bright : root.line
                    font.family: "Rajdhani"; font.bold: true; font.pixelSize: 12
                }
                MouseArea {
                    id: tm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                    onEntered: grid.currentIndex = tile.index
                    onClicked: pop.launch(tile.index)
                }
                PlasmaCore.ToolTipArea {
                    anchors.fill: parent
                    mainText: tile.model.display || ""
                    subText: tile.model.description || ""
                    active: tm.containsMouse
                }
            }
        }
        Text {
            visible: grid.count === 0
            x: 222; y: 140
            text: pop.searching ? "NO MATCH IN INDEX" : "SECTOR EMPTY"
            color: root.dim; font.family: "Orbitron"; font.pixelSize: 14; font.letterSpacing: 2
        }

        // ---- footer: power / session
        Text {
            x: 22; y: pop.height - 36
            text: "SESSION CONTROL"
            color: root.dim; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 11; font.letterSpacing: 2
        }
        Row {
            anchors.right: parent.right; anchors.rightMargin: 22; y: pop.height - 44; spacing: 8
            Repeater {
                model: sys
                Item {
                    id: pb
                    required property int index
                    required property var model
                    visible: ["lock-screen", "logout", "suspend", "reboot", "shutdown"].indexOf(String(model.favoriteId)) >= 0
                    width: visible ? Math.max(96, lbl.implicitWidth + 40) : 0; height: 30
                    readonly property bool danger: /shutdown|reboot|restart|logout|leave/i.test(String(model.favoriteId || model.display))
                    Shape {
                        anchors.fill: parent
                        ShapePath {
                            strokeColor: pm.containsMouse ? (pb.danger ? root.alert : root.bright) : root.line; strokeWidth: 1.2
                            fillColor: pm.containsMouse ? (pb.danger ? Qt.rgba(1, 0.29, 0.29, 0.2) : Qt.rgba(0.31, 0.71, 1, 0.2)) : Qt.rgba(0.04, 0.12, 0.26, 0.7)
                            joinStyle: ShapePath.MiterJoin
                            startX: 8; startY: 0
                            PathLine { x: pb.width; y: 0 } PathLine { x: pb.width - 8; y: pb.height } PathLine { x: 0; y: pb.height } PathLine { x: 8; y: 0 }
                        }
                    }
                    Kirigami.Icon { x: 12; anchors.verticalCenter: parent.verticalCenter; width: 16; height: 16; source: pb.model.decoration }
                    Text {
                        id: lbl
                        x: 32; anchors.verticalCenter: parent.verticalCenter
                        text: String(pb.model.display || "").toUpperCase()
                        color: pm.containsMouse ? root.bright : root.line
                        font.family: "Rajdhani"; font.bold: true; font.pixelSize: 11; font.letterSpacing: 1
                    }
                    MouseArea {
                        id: pm; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                        onClicked: { root.expanded = false; sys.trigger(pb.index, "", null); }
                    }
                }
            }
        }
    }
}
