import QtQuick
import Qt.labs.folderlistmodel
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root

    readonly property string folder: configuration.Folder
    readonly property int intervalMs: Math.max(10, configuration.IntervalSeconds) * 1000
    readonly property color cyan: "#00e5ff"
    readonly property color magenta: "#ff2bd6"
    readonly property string glyphs: "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789"

    Rectangle {
        anchors.fill: parent
        color: "#05070f"
    }

    // ------------------------------------------------------------ slideshow
    FolderListModel {
        id: files
        folder: root.folder.indexOf("file://") === 0 ? root.folder : "file://" + root.folder
        nameFilters: ["*.jpg", "*.jpeg", "*.png", "*.webp"]
        showDirs: false
        onStatusChanged: if (status === FolderListModel.Ready && root.showing === null) root.advance()
    }

    property int current: -1
    property Item showing: null

    function advance() {
        if (files.count === 0)
            return;
        var next = files.count === 1 ? 0 : Math.floor(Math.random() * files.count);
        if (next === current && files.count > 1)
            next = (next + 1) % files.count;
        current = next;
        var url = files.get(next, "fileUrl");
        var incoming = showing === front ? back : front;
        incoming.pending = true;
        incoming.source = url;
        if (incoming.status === Image.Ready)
            incoming.reveal();
    }

    component Slide: Image {
        anchors.centerIn: parent
        width: parent.width
        height: parent.height
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        cache: false
        sourceSize.width: root.width * 1.15
        opacity: 0
        Behavior on opacity { NumberAnimation { duration: 2200; easing.type: Easing.InOutQuad } }
        property real zoom: 1.0
        scale: zoom
        NumberAnimation on zoom {
            id: burns
            running: false
            from: 1.0; to: 1.09
            duration: root.intervalMs + 3000
        }
        property bool pending: false
        function reveal() {
            pending = false;
            zoom = 1.0;
            if (root.configuration.KenBurns)
                burns.restart();
            z = 1;
            opacity = 1;
            if (root.showing && root.showing !== this) {
                root.showing.z = 0;
                root.showing.opacity = 0;
            }
            var first = root.showing === null;
            root.showing = this;
            if (!first)
                glitch.fire();
        }
        onStatusChanged: if (status === Image.Ready && pending) reveal()
    }

    Item {
        id: stage
        anchors.fill: parent
        clip: true
        Slide { id: front }
        Slide { id: back }
    }

    Timer {
        interval: root.intervalMs
        running: true
        repeat: true
        onTriggered: root.advance()
    }

    // glitch burst on slide change: displaced scan bars + cyan flash
    Item {
        id: glitch
        anchors.fill: parent
        visible: false
        z: 2

        function fire() {
            for (var i = 0; i < bars.count; i++)
                bars.itemAt(i).shuffle();
            burst.restart();
        }

        Repeater {
            id: bars
            model: 14
            Rectangle {
                function shuffle() {
                    y = Math.random() * glitch.height;
                    height = 4 + Math.random() * 40;
                    x = (Math.random() - 0.5) * 240;
                    color = Math.random() < 0.6 ? Qt.rgba(0, 0.9, 1, 0.55) : Qt.rgba(1, 0.17, 0.84, 0.5);
                }
                width: glitch.width
            }
        }
        Rectangle {
            id: flash
            anchors.fill: parent
            color: root.cyan
            opacity: 0
        }

        SequentialAnimation {
            id: burst
            PropertyAction { target: glitch; property: "visible"; value: true }
            NumberAnimation { target: flash; property: "opacity"; from: 0.22; to: 0; duration: 380; easing.type: Easing.OutQuad }
            ScriptAction { script: { for (var i = 0; i < bars.count; i++) bars.itemAt(i).shuffle(); } }
            PauseAnimation { duration: 70 }
            ScriptAction { script: { for (var i = 0; i < bars.count; i++) bars.itemAt(i).shuffle(); } }
            PauseAnimation { duration: 70 }
            PropertyAction { target: glitch; property: "visible"; value: false }
        }
    }

    // darken slightly so widgets and icons stay readable
    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#40000000" }
            GradientStop { position: 0.6; color: "#10000000" }
            GradientStop { position: 1.0; color: "#60000000" }
        }
    }

    // ------------------------------------------------------------ digital rain
    Item {
        id: rain
        anchors.fill: parent
        visible: root.configuration.RainEnabled
        opacity: root.configuration.RainOpacity / 100
        readonly property int cell: 26

        // low-CPU mode: each column is a pre-rendered glyph strip (images/rain), and one shared
        // timer steps them all down ~15 times a second (classic stepped matrix rain) instead of
        // 60 fps animations, so the wallpaper repaints far less often and no text is laid out
        Repeater {
            id: strips
            model: rain.visible && root.configuration.RainLowCpu ? Math.ceil(rain.width / rain.cell) : 0
            delegate: Image {
                id: strip
                required property int index
                property int depthIndex: 0
                readonly property real depth: [0.55, 0.75, 0.95][depthIndex]
                // pixels per second, matching the text rain's 7-16 s fall time at full depth
                property real speed: 0
                x: index * rain.cell
                // only a share of columns fall at any time
                visible: Math.random() < 0.55
                smooth: false
                function pick() {
                    depthIndex = Math.floor(Math.random() * 3);
                    source = "../images/rain/d" + depthIndex + "-" + (Math.random() < 0.15 ? "m" : "c") + "-" + Math.floor(Math.random() * 8) + ".png";
                    speed = rain.height * 1.4 * depth / (7 + Math.random() * 9);
                }
                function step(dt) {
                    y += speed * dt;
                    if (y > rain.height + 40) {
                        pick();
                        y = -height - Math.random() * rain.height * 0.5;
                    }
                }
                Component.onCompleted: {
                    pick();
                    y = -Math.random() * rain.height * 1.5;
                }
            }
        }

        Timer {
            interval: 66
            repeat: true
            running: strips.count > 0
            onTriggered: {
                for (var i = 0; i < strips.count; i++) {
                    var s = strips.itemAt(i);
                    if (s && s.visible)
                        s.step(interval / 1000);
                }
            }
        }

        Repeater {
            model: rain.visible && !root.configuration.RainLowCpu ? Math.ceil(rain.width / rain.cell) : 0
            delegate: Column {
                id: drop
                required property int index
                readonly property int len: 8 + Math.floor(Math.random() * 16)
                readonly property bool hot: Math.random() < 0.15
                readonly property real depth: 0.45 + Math.random() * 0.55
                x: index * rain.cell
                // only a share of columns fall at any time
                visible: Math.random() < 0.55
                spacing: 0

                Repeater {
                    model: drop.visible ? drop.len : 0
                    delegate: Text {
                        required property int index
                        text: root.glyphs.charAt(Math.floor(Math.random() * root.glyphs.length))
                        font.pixelSize: Math.round(rain.cell * 0.82 * drop.depth + 6)
                        font.family: "Droid Sans Fallback"
                        color: index === drop.len - 1 ? "#e8ffff" : (drop.hot ? root.magenta : root.cyan)
                        opacity: Math.pow((index + 1) / drop.len, 1.6) * drop.depth
                        height: rain.cell
                        Timer {
                            interval: 180 + Math.random() * 900
                            running: drop.visible && index > drop.len - 4
                            repeat: true
                            onTriggered: parent.text = root.glyphs.charAt(Math.floor(Math.random() * root.glyphs.length))
                        }
                    }
                }

                NumberAnimation on y {
                    running: drop.visible
                    loops: Animation.Infinite
                    from: -drop.height - Math.random() * rain.height
                    to: rain.height + 40
                    duration: (7000 + Math.random() * 9000) / drop.depth
                }
            }
        }
    }

    // ------------------------------------------------------------ scan beam + scanlines
    Rectangle {
        id: beam
        visible: root.configuration.ScanEnabled
        width: parent.width
        height: 140
        opacity: 0.18
        gradient: Gradient {
            GradientStop { position: 0.0; color: "transparent" }
            GradientStop { position: 0.92; color: Qt.rgba(0, 0.9, 1, 0.35) }
            GradientStop { position: 1.0; color: Qt.rgba(0.85, 1, 1, 0.9) }
        }
        NumberAnimation on y {
            running: beam.visible
            loops: Animation.Infinite
            from: -beam.height
            to: root.height
            duration: 9000
        }
    }

    Image {
        anchors.fill: parent
        visible: root.configuration.ScanEnabled
        source: "../images/scanline.png"
        fillMode: Image.Tile
        smooth: false
    }
}
