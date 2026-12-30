import QtQuick

Rectangle {
    id: root
    color: "#03050c"

    // set by ksplashqml: 1..6 as the session starts
    property int stage: 0
    readonly property color cyan: "#00e5ff"
    readonly property color magenta: "#ff2bd6"
    readonly property color violet: "#7a5cff"
    readonly property real s: Math.min(width, height) / 1080

    readonly property var bootLog: [
        "[ OK ] NEONCORE KERNEL LINK ............ ESTABLISHED",
        "[ OK ] MOUNTING NEURAL FILESYSTEM ....... /dev/nvme0n1p2",
        "[ OK ] KWIN COMPOSITOR .................. ONLINE",
        "[ OK ] PLASMA SHELL ..................... INJECTING",
        "[ OK ] HUD TELEMETRY .................... SYNCED",
        "[ OK ] WELCOME BACK, OPERATOR"
    ]

    // background grid
    Repeater {
        model: Math.ceil(root.width / (60 * root.s))
        Rectangle { x: index * 60 * root.s; width: 1; height: root.height; color: root.cyan; opacity: 0.05 }
    }
    Repeater {
        model: Math.ceil(root.height / (60 * root.s))
        Rectangle { y: index * 60 * root.s; height: 1; width: root.width; color: root.cyan; opacity: 0.05 }
    }

    Item {
        id: hud
        width: 520 * root.s
        height: width
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -90 * root.s

        component Ring: Canvas {
            id: ring
            property color c: root.cyan
            property real lw: 4
            property var arcs: [[0, 360]]
            property int spin: 0
            anchors.fill: parent
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.strokeStyle = c;
                ctx.lineWidth = lw * root.s;
                ctx.shadowColor = c;
                ctx.shadowBlur = 14 * root.s;
                var r = width / 2 - lw * root.s - 16 * root.s;
                for (var i = 0; i < arcs.length; i++) {
                    ctx.beginPath();
                    ctx.arc(width / 2, height / 2, r, arcs[i][0] * Math.PI / 180, arcs[i][1] * Math.PI / 180);
                    ctx.stroke();
                }
            }
            RotationAnimator on rotation {
                running: ring.spin !== 0
                from: 0; to: 360 * (ring.spin > 0 ? 1 : -1)
                duration: Math.abs(ring.spin)
                loops: Animation.Infinite
            }
        }

        Ring { c: root.cyan; lw: 5; arcs: [[0, 70], [100, 200], [230, 320]]; spin: 6000 }
        Ring { anchors.margins: 50 * root.s; c: root.magenta; lw: 3; arcs: [[20, 160], [200, 340]]; spin: -4200 }
        Ring { anchors.margins: 95 * root.s; c: root.violet; lw: 10; arcs: [[0, 40], [60, 100], [120, 160], [180, 220], [240, 280], [300, 340]]; spin: 9000 }
        Ring { anchors.margins: 150 * root.s; c: root.cyan; lw: 2; arcs: [[0, 360]]; spin: 0 }

        // progress arc driven by the session stage
        Canvas {
            id: progress
            anchors.fill: parent
            anchors.margins: 150 * root.s
            property real p: root.stage / 6
            Behavior on p { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }
            onPChanged: requestPaint()
            onPaint: {
                var ctx = getContext("2d");
                ctx.reset();
                ctx.strokeStyle = root.cyan;
                ctx.lineWidth = 8 * root.s;
                ctx.lineCap = "round";
                ctx.shadowColor = root.cyan;
                ctx.shadowBlur = 20 * root.s;
                ctx.beginPath();
                ctx.arc(width / 2, height / 2, width / 2 - 14 * root.s, -Math.PI / 2, -Math.PI / 2 + p * 2 * Math.PI);
                ctx.stroke();
            }
        }

        // blackarc logo in the core, breathing
        Image {
            anchors.centerIn: parent
            source: "images/blackarc.png"
            width: 300 * root.s
            fillMode: Image.PreserveAspectFit
            smooth: true
            mipmap: true
            SequentialAnimation on scale {
                loops: Animation.Infinite
                NumberAnimation { from: 0.94; to: 1.04; duration: 1400; easing.type: Easing.InOutSine }
                NumberAnimation { from: 1.04; to: 0.94; duration: 1400; easing.type: Easing.InOutSine }
            }
        }

        // pulsing core glow
        Rectangle {
            anchors.centerIn: parent
            width: 190 * root.s; height: width; radius: width / 2
            color: "transparent"
            border.color: root.cyan
            border.width: 1
            SequentialAnimation on opacity {
                loops: Animation.Infinite
                NumberAnimation { from: 0.15; to: 0.7; duration: 900 }
                NumberAnimation { from: 0.7; to: 0.15; duration: 900 }
            }
        }
    }

    // title with RGB-split glitch
    Item {
        id: title
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: hud.bottom
        anchors.topMargin: 30 * root.s
        width: main.width; height: main.height
        property real jitter: 0

        Text { x: -3 * root.s + title.jitter; text: main.text; font: main.font; color: root.magenta; opacity: 0.8 }
        Text { x: 3 * root.s - title.jitter; text: main.text; font: main.font; color: root.cyan; opacity: 0.8 }
        Text {
            id: main
            text: "NEONCORE"
            color: "#f0ffff"
            font.family: "Orbitron"
            font.weight: Font.Black
            font.pixelSize: 72 * root.s
            font.letterSpacing: 14 * root.s
        }
        Timer {
            interval: 90; running: true; repeat: true
            onTriggered: title.jitter = Math.random() < 0.18 ? (Math.random() * 16 - 8) * root.s : 0
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: title.bottom
        anchors.topMargin: 8 * root.s
        text: "// NEURAL INTERFACE " + (root.stage >= 6 ? "ONLINE" : "BOOTING") + " · " + Math.round(progress.p * 100) + "% //"
        color: root.magenta
        font.family: "JetBrains Mono"
        font.pixelSize: 20 * root.s
        font.letterSpacing: 4 * root.s
    }

    // boot log, one line per stage, typed out
    Column {
        anchors.left: parent.left
        anchors.bottom: parent.bottom
        anchors.margins: 60 * root.s
        spacing: 6 * root.s
        Repeater {
            model: root.bootLog.length
            Text {
                id: line
                required property int index
                visible: root.stage > index
                property int shown: 0
                text: root.bootLog[index].substring(0, shown) + (shown < root.bootLog[index].length ? "█" : "")
                color: index === root.bootLog.length - 1 ? root.cyan : "#7fa8b8"
                font.family: "JetBrains Mono"
                font.pixelSize: 17 * root.s
                Timer {
                    interval: 12; repeat: true
                    running: line.visible && line.shown < root.bootLog[line.index].length
                    onTriggered: line.shown += 4
                }
            }
        }
    }

    // corner brackets
    Repeater {
        model: 4
        Item {
            readonly property bool onRight: index % 2 === 1
            readonly property bool onBottom: index > 1
            x: onRight ? root.width - 40 * root.s - width : 40 * root.s
            y: onBottom ? root.height - 40 * root.s - height : 40 * root.s
            width: 120 * root.s; height: width
            Rectangle { width: parent.width; height: 3 * root.s; color: root.cyan; y: parent.onBottom ? parent.height - height : 0 }
            Rectangle { height: parent.height; width: 3 * root.s; color: root.cyan; x: parent.onRight ? parent.width - width : 0 }
        }
    }

    // scan beam
    Rectangle {
        width: root.width; height: 120 * root.s
        opacity: 0.12
        gradient: Gradient {
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 1; color: root.cyan }
        }
        NumberAnimation on y { from: -120 * root.s; to: root.height; duration: 2600; loops: Animation.Infinite }
    }
}
