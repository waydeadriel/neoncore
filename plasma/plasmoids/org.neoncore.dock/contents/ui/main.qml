import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import QtQuick.Controls as QQC2
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.ksysguard.sensors as Sensors

// NeonCore application bar: octagonal app bays over a console base with arc wings and live meters.
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color alert: "#ff4a4a"

    readonly property color gold: "#f2c14e"
    readonly property color warn: "#ffb02e"

    readonly property real disc: 48
    readonly property real gap: 12
    readonly property real baseHeight: 24
    readonly property real cap: 40   // slanted end caps of the console
    readonly property real wing: 128 // arc wings carrying the meters
    readonly property real cut: 11   // octagon corner cut

    TaskManager.VirtualDesktopInfo { id: virtualDesktopInfo }
    TaskManager.ActivityInfo { id: activityInfo }

    TaskManager.TasksModel {
        id: tasksModel
        virtualDesktop: virtualDesktopInfo.currentDesktop
        screenGeometry: Plasmoid.containment.screenGeometry
        activity: activityInfo.currentActivity
        filterByVirtualDesktop: true
        filterByScreen: true
        filterByActivity: true
        hideActivatedLaunchers: true
        sortMode: TaskManager.TasksModel.SortManual
        launchInPlace: true
        separateLaunchers: false
        groupMode: TaskManager.TasksModel.GroupApplications
        launcherList: Plasmoid.configuration.launchers
        onLauncherListChanged: Plasmoid.configuration.launchers = launcherList
    }

    Sensors.Sensor { id: cpuS; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: memS; sensorId: "memory/physical/usedPercent"; updateRateLimit: 3000 }

    // segmented meter: slanted cells, colour rises with the value
    component Meter: Row {
        property real value: 0
        property int cells: 12
        spacing: 2
        Repeater {
            model: parent.cells
            Rectangle {
                readonly property bool lit: index < Math.round(parent.value / 100 * parent.cells)
                width: 5; height: 9
                transform: Matrix4x4 { matrix: Qt.matrix4x4(1, -0.35, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1) }
                color: lit ? (index >= parent.cells - 2 ? root.alert : index >= parent.cells - 4 ? root.warn : root.line) : Qt.rgba(0.31, 0.71, 1, 0.13)
            }
        }
    }
    // beveled label plaque
    component Plaque: Item {
        property string text
        property color tone: root.line
        width: label.implicitWidth + 22; height: 13
        Shape {
            anchors.fill: parent
            ShapePath {
                strokeColor: tone; strokeWidth: 1; fillColor: Qt.rgba(0.02, 0.07, 0.17, 0.95); joinStyle: ShapePath.MiterJoin
                startX: 6; startY: 0
                PathLine { x: width - 6; y: 0 } PathLine { x: width; y: 6.5 } PathLine { x: width - 6; y: 13 }
                PathLine { x: 6; y: 13 } PathLine { x: 0; y: 6.5 } PathLine { x: 6; y: 0 }
            }
        }
        Text { id: label; anchors.centerIn: parent; text: parent.text; color: root.bright; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; font.letterSpacing: 2 }
    }

    fullRepresentation: Item {
        id: dock
        readonly property real rowWidth: Math.max(1, discRow.count) * (root.disc + root.gap) - root.gap
        Layout.minimumWidth: rowWidth + 2 * root.cap + 2 * root.wing + 24
        Layout.preferredWidth: Layout.minimumWidth
        Layout.minimumHeight: root.disc + root.baseHeight + 16
        Layout.preferredHeight: Layout.minimumHeight

        readonly property real baseTop: height - root.baseHeight - 2
        property int activeIndex: -1
        readonly property int openWindows: {
            let n = 0;
            for (let i = 0; i < rep.count; ++i) { const it = rep.itemAt(i); if (it) n += it.windows; }
            return n;
        }

        // ---- console base with arc wings
        Item {
            id: base
            anchors.fill: parent

            readonly property real xl: root.wing + 4           // left end of the central console
            readonly property real xr: width - root.wing - 4   // right end
            readonly property real yTop: dock.baseTop
            readonly property real bot: height - 2

            Shape {
                anchors.fill: parent
                // glow under the console
                ShapePath {
                    strokeColor: Qt.rgba(0.31, 0.71, 1, 0.12); strokeWidth: 9; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
                    startX: base.xl + root.cap; startY: base.yTop
                    PathLine { x: base.xr - root.cap; y: base.yTop }
                    PathLine { x: base.xr; y: base.bot }
                    PathLine { x: base.xl; y: base.bot }
                    PathLine { x: base.xl + root.cap; y: base.yTop }
                }
                // wings: a filled band that sweeps outward and up, ending in a hook
                ShapePath {
                    strokeColor: root.line; strokeWidth: 1.3; joinStyle: ShapePath.MiterJoin
                    fillGradient: LinearGradient {
                        x1: 0; y1: base.yTop - 30; x2: 0; y2: base.bot
                        GradientStop { position: 0; color: Qt.rgba(0.06, 0.18, 0.38, 0.55) }
                        GradientStop { position: 1; color: Qt.rgba(0.02, 0.05, 0.12, 0.9) }
                    }
                    startX: base.xl; startY: base.bot
                    PathLine { x: 26; y: base.bot }
                    PathArc { x: 4; y: base.bot - 22; radiusX: 30; radiusY: 30; direction: PathArc.Clockwise }
                    PathLine { x: 4; y: base.yTop - 26 }
                    PathLine { x: 12; y: base.yTop - 32 }
                    PathArc { x: base.xl + root.cap * 0.55; y: base.yTop + 2; radiusX: 190; radiusY: 70; direction: PathArc.Clockwise }
                    PathLine { x: base.xl; y: base.bot }
                }
                ShapePath {
                    strokeColor: root.line; strokeWidth: 1.3; joinStyle: ShapePath.MiterJoin
                    fillGradient: LinearGradient {
                        x1: 0; y1: base.yTop - 30; x2: 0; y2: base.bot
                        GradientStop { position: 0; color: Qt.rgba(0.06, 0.18, 0.38, 0.55) }
                        GradientStop { position: 1; color: Qt.rgba(0.02, 0.05, 0.12, 0.9) }
                    }
                    startX: base.xr; startY: base.bot
                    PathLine { x: base.width - 26; y: base.bot }
                    PathArc { x: base.width - 4; y: base.bot - 22; radiusX: 30; radiusY: 30; direction: PathArc.Counterclockwise }
                    PathLine { x: base.width - 4; y: base.yTop - 26 }
                    PathLine { x: base.width - 12; y: base.yTop - 32 }
                    PathArc { x: base.xr - root.cap * 0.55; y: base.yTop + 2; radiusX: 190; radiusY: 70; direction: PathArc.Counterclockwise }
                    PathLine { x: base.xr; y: base.bot }
                }
                // outer accent arcs above the wings
                ShapePath {
                    strokeColor: Qt.rgba(0.31, 0.71, 1, 0.5); strokeWidth: 1; fillColor: "transparent"
                    startX: 20; startY: base.yTop - 40
                    PathArc { x: base.xl + root.cap * 0.2; y: base.yTop - 12; radiusX: 200; radiusY: 80; direction: PathArc.Clockwise }
                    PathMove { x: base.width - 20; y: base.yTop - 40 }
                    PathArc { x: base.xr - root.cap * 0.2; y: base.yTop - 12; radiusX: 200; radiusY: 80; direction: PathArc.Counterclockwise }
                }
                // central console body
                ShapePath {
                    strokeColor: root.line; strokeWidth: 1.6
                    fillGradient: LinearGradient {
                        x1: 0; y1: base.yTop; x2: 0; y2: base.bot
                        GradientStop { position: 0; color: Qt.rgba(0.10, 0.28, 0.52, 0.88) }
                        GradientStop { position: 1; color: Qt.rgba(0.02, 0.06, 0.14, 0.94) }
                    }
                    joinStyle: ShapePath.MiterJoin
                    startX: base.xl + root.cap; startY: base.yTop
                    PathLine { x: base.xr - root.cap; y: base.yTop }
                    PathLine { x: base.xr; y: base.bot }
                    PathLine { x: base.xl; y: base.bot }
                    PathLine { x: base.xl + root.cap; y: base.yTop }
                }
                // grooves and ticks
                ShapePath {
                    strokeColor: Qt.rgba(0.31, 0.71, 1, 0.45); strokeWidth: 1; fillColor: "transparent"
                    startX: base.xl + root.cap + 6; startY: base.yTop + 5
                    PathLine { x: base.xr - root.cap - 6; y: base.yTop + 5 }
                    PathMove { x: base.xl + root.cap * 0.5; y: base.bot - 5 }
                    PathLine { x: base.xr - root.cap * 0.5; y: base.bot - 5 }
                }
                // gold corner brackets on the console's top edge
                ShapePath {
                    strokeColor: root.gold; strokeWidth: 1.6; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                    startX: base.xl + root.cap - 4; startY: base.yTop + 6
                    PathLine { x: base.xl + root.cap + 2; y: base.yTop - 2 }
                    PathLine { x: base.xl + root.cap + 22; y: base.yTop - 2 }
                    PathMove { x: base.xr - root.cap + 4; y: base.yTop + 6 }
                    PathLine { x: base.xr - root.cap - 2; y: base.yTop - 2 }
                    PathLine { x: base.xr - root.cap - 22; y: base.yTop - 2 }
                }
            }

            // light strip, lit under the focused bay
            Rectangle {
                x: base.xl + root.cap + 8
                y: base.yTop + 9
                width: base.xr - base.xl - 2 * root.cap - 16
                height: 5
                color: Qt.rgba(0.31, 0.71, 1, 0.14)
                Rectangle {
                    visible: dock.activeIndex >= 0
                    width: root.disc
                    height: parent.height
                    x: discRow.x - parent.x + dock.activeIndex * (root.disc + root.gap)
                    color: root.bright
                    Behavior on x { NumberAnimation { duration: 220; easing.type: Easing.OutCubic } }
                    Rectangle { anchors.centerIn: parent; width: parent.width + 14; height: parent.height + 8; color: root.line; opacity: 0.25; z: -1 }
                }
            }

            // left wing: SYSTEM plaque + CPU meter
            Plaque { x: 30; y: base.yTop - 24; text: "SYSTEM" }
            Column {
                x: 22; y: base.yTop - 6; spacing: 2
                Row {
                    spacing: 6
                    Text { text: "CPU"; color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; width: 22 }
                    Meter { y: 1; value: Number(cpuS.value) || 0 }
                }
                Row {
                    spacing: 6
                    Text { text: "RAM"; color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; width: 22 }
                    Meter { y: 1; value: Number(memS.value) || 0 }
                }
            }
            Text {
                x: base.xl - 30; y: base.bot - 15
                text: ("00" + Math.round(Number(cpuS.value) || 0)).slice(-3)
                color: root.bright; font.family: "DSEG7 Classic"; font.pixelSize: 10
            }

            // right wing: PHASE plaque + window/bay counters
            Plaque { x: base.width - width - 30; y: base.yTop - 24; text: "PHASE"; tone: root.gold }
            Column {
                x: base.width - 118; y: base.yTop - 6; spacing: 1
                Row {
                    spacing: 6
                    Text { text: "WINDOWS"; color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; width: 44 }
                    Text { text: ("0" + dock.openWindows).slice(-2); color: root.bright; font.family: "DSEG7 Classic"; font.pixelSize: 9 }
                }
                Row {
                    spacing: 6
                    Text { text: "BAYS"; color: root.line; font.family: "Rajdhani"; font.bold: true; font.pixelSize: 9; width: 44 }
                    Text { text: ("0" + rep.count).slice(-2); color: root.bright; font.family: "DSEG7 Classic"; font.pixelSize: 9 }
                }
            }
            Row {
                x: base.width - 36; y: base.bot - 14; spacing: 5
                Repeater {
                    model: 2
                    Rectangle {
                        width: 9; height: 9; radius: 4.5
                        color: Qt.rgba(0.02, 0.06, 0.14, 1)
                        border.color: root.line; border.width: 1.2
                        Rectangle { anchors.centerIn: parent; width: 3; height: 3; radius: 1.5; color: index === 0 ? root.bright : root.gold }
                    }
                }
            }
        }

        // ---- app bays
        Row {
            id: discRow
            readonly property int count: rep.count
            anchors.horizontalCenter: parent.horizontalCenter
            y: dock.baseTop - root.disc + 10
            spacing: root.gap

            Repeater {
                id: rep
                model: tasksModel

                delegate: Item {
                    id: task
                    required property int index
                    required property var model
                    width: root.disc
                    height: root.disc

                    readonly property bool launcher: model.IsLauncher === true
                    readonly property bool active: model.IsActive === true
                    readonly property bool attention: model.IsDemandingAttention === true
                    readonly property bool minimized: model.IsMinimized === true
                    readonly property int windows: model.IsGroupParent ? model.ChildCount : (launcher ? 0 : 1)
                    readonly property color rim: attention ? root.alert : launcher ? root.dim : active ? root.bright : root.line

                    onActiveChanged: if (active) dock.activeIndex = index
                    Component.onCompleted: if (active) dock.activeIndex = index

                    function modelIndex() { return tasksModel.makeModelIndex(index) }

                    Item {
                        id: body
                        anchors.fill: parent
                        scale: mouse.containsMouse ? 1.1 : 1.0
                        opacity: task.minimized ? 0.6 : 1.0
                        Behavior on scale { NumberAnimation { duration: 140; easing.type: Easing.OutBack } }

                        readonly property real w: width
                        readonly property real c: root.cut

                        Shape {
                            anchors.fill: parent
                            opacity: task.launcher ? 0.08 : task.active || task.attention ? 0.35 : 0.18
                            // glow
                            ShapePath {
                                strokeColor: task.rim; strokeWidth: 6; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
                                strokeStyle: ShapePath.SolidLine
                                startX: body.c; startY: 0
                                PathLine { x: body.w - body.c; y: 0 } PathLine { x: body.w; y: body.c } PathLine { x: body.w; y: body.w - body.c }
                                PathLine { x: body.w - body.c; y: body.w } PathLine { x: body.c; y: body.w } PathLine { x: 0; y: body.w - body.c }
                                PathLine { x: 0; y: body.c } PathLine { x: body.c; y: 0 }
                            }
                        }
                        Shape {
                            anchors.fill: parent
                            opacity: 1
                            // octagon bay
                            ShapePath {
                                strokeColor: task.rim; strokeWidth: task.active ? 2.2 : 1.4; joinStyle: ShapePath.MiterJoin
                                fillGradient: LinearGradient {
                                    x1: 0; y1: 0; x2: 0; y2: body.w
                                    GradientStop { position: 0; color: task.attention ? Qt.rgba(0.75, 0.16, 0.16, 0.95) : task.launcher ? Qt.rgba(0.06, 0.16, 0.30, 0.88) : Qt.rgba(0.13, 0.36, 0.70, 0.92) }
                                    GradientStop { position: 1; color: task.attention ? Qt.rgba(0.30, 0.04, 0.06, 0.95) : Qt.rgba(0.02, 0.06, 0.15, 0.96) }
                                }
                                startX: body.c; startY: 0
                                PathLine { x: body.w - body.c; y: 0 } PathLine { x: body.w; y: body.c } PathLine { x: body.w; y: body.w - body.c }
                                PathLine { x: body.w - body.c; y: body.w } PathLine { x: body.c; y: body.w } PathLine { x: 0; y: body.w - body.c }
                                PathLine { x: 0; y: body.c } PathLine { x: body.c; y: 0 }
                            }
                            // inner contour
                            ShapePath {
                                strokeColor: Qt.rgba(0.75, 0.91, 1, 0.22); strokeWidth: 1; fillColor: "transparent"; joinStyle: ShapePath.MiterJoin
                                startX: body.c + 2; startY: 4
                                PathLine { x: body.w - body.c - 2; y: 4 } PathLine { x: body.w - 4; y: body.c + 2 } PathLine { x: body.w - 4; y: body.w - body.c - 2 }
                                PathLine { x: body.w - body.c - 2; y: body.w - 4 } PathLine { x: body.c + 2; y: body.w - 4 } PathLine { x: 4; y: body.w - body.c - 2 }
                                PathLine { x: 4; y: body.c + 2 } PathLine { x: body.c + 2; y: 4 }
                            }
                            // corner ticks on the cut edges
                            ShapePath {
                                strokeColor: task.active ? root.gold : Qt.rgba(0.75, 0.91, 1, 0.7); strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                                startX: 1; startY: body.c + 6
                                PathLine { x: 1; y: body.c } PathLine { x: body.c; y: 1 } PathLine { x: body.c + 6; y: 1 }
                                PathMove { x: body.w - 1; y: body.w - body.c - 6 }
                                PathLine { x: body.w - 1; y: body.w - body.c } PathLine { x: body.w - body.c; y: body.w - 1 } PathLine { x: body.w - body.c - 6; y: body.w - 1 }
                            }
                        }
                        // active halo arc above the bay
                        Shape {
                            visible: task.active
                            anchors.fill: parent
                            ShapePath {
                                strokeColor: root.bright; strokeWidth: 1.6; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                                PathAngleArc { centerX: body.w / 2; centerY: body.w / 2; radiusX: body.w / 2 + 6; radiusY: body.w / 2 + 6; startAngle: 215; sweepAngle: 110 }
                            }
                            ShapePath {
                                strokeColor: Qt.rgba(0.31, 0.71, 1, 0.35); strokeWidth: 4; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                                PathAngleArc { centerX: body.w / 2; centerY: body.w / 2; radiusX: body.w / 2 + 6; radiusY: body.w / 2 + 6; startAngle: 215; sweepAngle: 110 }
                            }
                        }
                        Kirigami.Icon {
                            anchors.centerIn: parent
                            width: root.disc * 0.6; height: width
                            source: task.model.decoration
                            active: mouse.containsMouse
                        }
                        // attention pulse
                        Rectangle {
                            visible: task.attention
                            anchors.centerIn: parent
                            width: parent.width; height: width; radius: width * 0.22
                            color: "transparent"; border.color: root.alert; border.width: 2
                            SequentialAnimation on scale {
                                running: task.attention; loops: Animation.Infinite
                                NumberAnimation { from: 1.0; to: 1.45; duration: 900 }
                                PropertyAction { value: 1.0 }
                            }
                            SequentialAnimation on opacity {
                                running: task.attention; loops: Animation.Infinite
                                NumberAnimation { from: 0.8; to: 0.0; duration: 900 }
                                PropertyAction { value: 0.8 }
                            }
                        }
                    }

                    // window-count pips on the console
                    Row {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: root.disc + 1
                        spacing: 3
                        Repeater {
                            model: Math.min(task.windows, 4)
                            Rectangle { width: 6; height: 2; color: task.active ? root.bright : root.line }
                        }
                    }

                    PlasmaCore.ToolTipArea {
                        anchors.fill: parent
                        mainText: task.model.display || ""
                        subText: task.launcher ? "Pinned — click to launch" : (task.windows > 1 ? task.windows + " windows" : "")
                    }

                    MouseArea {
                        id: mouse
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.LeftButton | Qt.MiddleButton | Qt.RightButton
                        onClicked: (ev) => {
                            if (ev.button === Qt.MiddleButton) {
                                tasksModel.requestNewInstance(task.modelIndex());
                            } else if (ev.button === Qt.RightButton) {
                                menu.popup();
                            } else if (task.launcher) {
                                tasksModel.requestActivate(task.modelIndex());
                            } else if (task.active && !task.model.IsGroupParent) {
                                tasksModel.requestToggleMinimized(task.modelIndex());
                            } else {
                                tasksModel.requestActivate(task.modelIndex());
                            }
                        }
                    }

                    QQC2.Menu {
                        id: menu
                        QQC2.MenuItem { text: "New window"; onTriggered: tasksModel.requestNewInstance(task.modelIndex()) }
                        QQC2.MenuItem {
                            visible: !task.launcher; height: visible ? implicitHeight : 0
                            text: task.minimized ? "Restore" : "Minimize"
                            onTriggered: tasksModel.requestToggleMinimized(task.modelIndex())
                        }
                        QQC2.MenuItem {
                            readonly property string url: task.model.LauncherUrlWithoutIcon ? task.model.LauncherUrlWithoutIcon.toString() : ""
                            readonly property bool pinned: url !== "" && tasksModel.launcherPosition(url) >= 0
                            visible: url !== ""; height: visible ? implicitHeight : 0
                            text: pinned ? "Unpin from dock" : "Pin to dock"
                            onTriggered: pinned ? tasksModel.requestRemoveLauncher(url) : tasksModel.requestAddLauncher(url)
                        }
                        QQC2.MenuItem {
                            visible: !task.launcher; height: visible ? implicitHeight : 0
                            text: "Close"
                            onTriggered: tasksModel.requestClose(task.modelIndex())
                        }
                    }
                }
            }
        }
    }
}
