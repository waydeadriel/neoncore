import QtQuick
import QtQuick.Layouts
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager

// NeonCore HUD desktop switcher: one angled bay per virtual desktop with its windows' icons.
PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property color line: "#4fb4ff"
    readonly property color bright: "#bfe8ff"
    readonly property color dim: "#1f5fa8"
    readonly property color gold: "#f2c14e"

    P5Support.DataSource { id: exec; engine: "executable"; onNewData: (src) => disconnectSource(src) }
    function run(cmd) { exec.connectSource(cmd) }
    function go(n) { run("qdbus6 org.kde.KWin /KWin org.kde.KWin.setCurrentDesktop " + n) }

    TaskManager.VirtualDesktopInfo { id: vdi }
    TaskManager.ActivityInfo { id: acti }
    TaskManager.TasksModel {
        id: tasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        filterByVirtualDesktop: false
        filterByActivity: true
        activity: acti.currentActivity
        property int rev: 0
        onDataChanged: rev++
        onRowsInserted: rev++
        onRowsRemoved: rev++
        onModelReset: rev++
    }
    // desktop id -> list of { icon, title }
    readonly property var perDesktop: {
        tasks.rev; vdi.desktopIds;
        const out = {};
        for (const id of vdi.desktopIds) out[id] = [];
        for (let r = 0; r < tasks.count; ++r) {
            const i = tasks.makeModelIndex(r);
            if (tasks.data(i, TaskManager.AbstractTasksModel.IsWindow) !== true) continue;
            if (tasks.data(i, TaskManager.AbstractTasksModel.SkipTaskbar) === true) continue;
            const entry = { icon: tasks.data(i, Qt.DecorationRole), title: tasks.data(i, Qt.DisplayRole) || "" };
            if (tasks.data(i, TaskManager.AbstractTasksModel.IsOnAllVirtualDesktops) === true) {
                for (const id of vdi.desktopIds) out[id].push(entry);
            } else {
                const ds = tasks.data(i, TaskManager.AbstractTasksModel.VirtualDesktops) || [];
                for (const d of ds) if (out[d]) out[d].push(entry);
            }
        }
        return out;
    }

    fullRepresentation: Item {
        id: pager
        readonly property real bayW: 46
        readonly property real slant: 6
        Layout.minimumWidth: rowItem.implicitWidth + 8
        Layout.preferredWidth: Layout.minimumWidth
        Layout.fillHeight: true

        WheelHandler {
            property real acc: 0
            onWheel: (ev) => {
                acc += ev.angleDelta.y + ev.angleDelta.x;
                if (acc >= 120) { root.run("qdbus6 org.kde.KWin /KWin org.kde.KWin.previousDesktop"); acc = 0; }
                else if (acc <= -120) { root.run("qdbus6 org.kde.KWin /KWin org.kde.KWin.nextDesktop"); acc = 0; }
            }
        }

        Row {
            id: rowItem
            anchors.centerIn: parent
            spacing: -pager.slant + 3
            Repeater {
                model: vdi.desktopIds
                Item {
                    id: bay
                    required property int index
                    required property var modelData
                    readonly property bool current: vdi.currentDesktop === modelData
                    readonly property var wins: root.perDesktop[modelData] || []
                    readonly property string name: vdi.desktopNames[index] || ("Desktop " + (index + 1))
                    width: pager.bayW; height: Math.min(28, pager.height - 4)
                    readonly property real w: width
                    readonly property real h: height
                    readonly property real s: pager.slant

                    Shape {
                        anchors.fill: parent
                        ShapePath {   // parallelogram bay
                            strokeColor: bay.current ? root.bright : hover.hovered ? root.line : root.dim
                            strokeWidth: bay.current ? 1.6 : 1
                            joinStyle: ShapePath.MiterJoin
                            fillGradient: LinearGradient {
                                x1: 0; y1: 0; x2: 0; y2: bay.h
                                GradientStop { position: 0; color: bay.current ? Qt.rgba(0.14, 0.40, 0.75, 0.9) : Qt.rgba(0.04, 0.12, 0.26, hover.hovered ? 0.9 : 0.7) }
                                GradientStop { position: 1; color: Qt.rgba(0.02, 0.05, 0.13, 0.92) }
                            }
                            startX: bay.s; startY: 0
                            PathLine { x: bay.w; y: 0 }
                            PathLine { x: bay.w - bay.s; y: bay.h }
                            PathLine { x: 0; y: bay.h }
                            PathLine { x: bay.s; y: 0 }
                        }
                        ShapePath {   // gold underline + corner tick on the current desktop
                            strokeColor: bay.current ? root.gold : "transparent"; strokeWidth: 2; fillColor: "transparent"; capStyle: ShapePath.FlatCap
                            startX: 4; startY: bay.h + 2
                            PathLine { x: bay.w - bay.s - 4; y: bay.h + 2 }
                            PathMove { x: bay.w - 9; y: 1 }
                            PathLine { x: bay.w - 1; y: 1 }
                        }
                    }
                    // desktop number
                    Text {
                        x: bay.s + 2; y: 1
                        text: ("0" + (bay.index + 1)).slice(-2)
                        color: bay.current ? root.bright : root.line
                        font.family: "DSEG7 Classic"; font.pixelSize: 8
                    }
                    // window-count pips
                    Row {
                        anchors.right: parent.right; anchors.rightMargin: 4; y: 3; spacing: 1.5
                        Repeater {
                            model: Math.min(4, bay.wins.length)
                            Rectangle { width: 2; height: 5; color: bay.current ? root.gold : root.line }
                        }
                    }
                    // icons of the windows on that desktop
                    Row {
                        x: 4; anchors.bottom: parent.bottom; anchors.bottomMargin: 2; spacing: 1
                        Repeater {
                            model: bay.wins.slice(0, 3)
                            Kirigami.Icon { width: 11; height: 11; source: modelData.icon; opacity: bay.current ? 1 : 0.7 }
                        }
                    }

                    HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                    TapHandler {
                        acceptedButtons: Qt.LeftButton | Qt.MiddleButton
                        onTapped: (ev, btn) => {
                            if (btn === Qt.MiddleButton)
                                root.run("qdbus6 org.kde.kglobalaccel /component/kwin org.kde.kglobalaccel.Component.invokeShortcut Overview");
                            else
                                root.go(bay.index + 1);
                        }
                    }
                    PlasmaCore.ToolTipArea {
                        anchors.fill: parent
                        mainText: bay.name.toUpperCase()
                        subText: bay.wins.length ? bay.wins.map(w => "• " + w.title).slice(0, 8).join("\n") : "No windows"
                    }
                }
            }
        }
    }
}
