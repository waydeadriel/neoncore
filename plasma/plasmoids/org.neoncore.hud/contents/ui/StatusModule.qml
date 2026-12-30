import QtQuick
import org.kde.ksysguard.sensors as Sensors
import org.kde.plasma.plasma5support as P5Support
import "Format.js" as F

// SYS.STATUS block: every line is live, values turn amber/red on warnings
Item {
    id: m
    implicitWidth: 430
    implicitHeight: col.implicitHeight + 44

    HudTheme { id: t }

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: temp; sensorId: "cpu/all/averageTemperature"; updateRateLimit: 3000 }
    Sensors.Sensor { id: freq; sensorId: "cpu/cpu0/frequency"; updateRateLimit: 3000 }
    Sensors.Sensor { id: memUsed; sensorId: "memory/physical/used"; updateRateLimit: 3000 }
    Sensors.Sensor { id: memTotal; sensorId: "memory/physical/total"; updateRateLimit: 60000 }
    Sensors.Sensor { id: disk; sensorId: "disk/all/usedPercent"; updateRateLimit: 30000 }
    Sensors.Sensor { id: down; sensorId: "network/all/download"; updateRateLimit: 2000 }
    Sensors.Sensor { id: up; sensorId: "network/all/upload"; updateRateLimit: 2000 }
    Sensors.Sensor { id: upt; sensorId: "os/system/uptime"; updateRateLimit: 30000 }
    Sensors.Sensor { id: host; sensorId: "os/system/hostname"; updateRateLimit: 600000 }
    Sensors.Sensor { id: kernel; sensorId: "os/kernel/version"; updateRateLimit: 600000 }

    P5Support.DataSource {
        id: pm
        engine: "powermanagement"
        connectedSources: ["Battery", "AC Adapter"]
    }
    // active NetworkManager connections, polled every 10 s
    P5Support.DataSource {
        id: nm
        engine: "executable"
        interval: 10000
        readonly property string cmd: "nmcli -t -f TYPE,STATE connection show --active"
        connectedSources: [cmd]
        property string out: ""
        onNewData: (source, data) => out = data["stdout"] || ""
    }

    readonly property real load: Number(cpu.value) || 0
    readonly property real tempC: Number(temp.value) || 0
    readonly property int batt: pm.data["Battery"] ? Number(pm.data["Battery"]["Percent"]) || 0 : -1
    readonly property string battState: pm.data["Battery"] ? pm.data["Battery"]["State"] || "" : ""
    readonly property bool vpn: /vpn|wireguard|tun/i.test(nm.out)
    readonly property bool online: /activated/.test(nm.out)
    readonly property int level: (load > 90 || tempC > 85) ? 2 : (load > 70 || tempC > 72) ? 1 : 0

    function col(lvl) { return lvl === 2 ? t.alert : lvl === 1 ? t.warn : t.bright }

    Brackets { anchors.fill: parent; color: t.line }

    Column {
        id: col
        x: 22; y: 18
        width: parent.width - 44
        spacing: 3

        Row {
            spacing: 10
            Text { text: "SYS // STATUS"; color: t.line; font.family: t.head; font.pixelSize: 17; font.bold: true; font.letterSpacing: 3 }
            Rectangle {
                id: cursor
                width: 9; height: 15; y: 3; color: t.line
                Timer { interval: 600; running: true; repeat: true; onTriggered: cursor.visible = !cursor.visible }
            }
        }
        Text { text: "NEON-NET LINK " + (host.value || "NODE") + " // " + Qt.formatDateTime(new Date(), "yyyy.MM.dd"); color: t.dim; font.family: t.mono; font.pixelSize: 10; font.letterSpacing: 1 }
        Item { width: 1; height: 6 }

        StatusLine { width: col.width; theme: t; label: "SYS.STATUS"; value: ["NOMINAL", "ELEVATED", "CRITICAL"][m.level]; valueColor: m.col(m.level) }
        StatusLine { width: col.width; theme: t; label: "CORE TEMP"; value: m.tempC.toFixed(1) + "°C"; valueColor: m.col(m.tempC > 85 ? 2 : m.tempC > 72 ? 1 : 0) }
        StatusLine { width: col.width; theme: t; label: "CPU LOAD"; value: m.load.toFixed(0) + "% @ " + ((Number(freq.value) || 0) / 1000).toFixed(2) + " GHz"; valueColor: m.col(m.load > 90 ? 2 : m.load > 70 ? 1 : 0) }
        StatusLine { width: col.width; theme: t; label: "MEMORY"; value: F.gib(memUsed.value) + " / " + F.gib(memTotal.value) + " GiB" }
        StatusLine { width: col.width; theme: t; label: "STORAGE"; value: (Number(disk.value) || 0).toFixed(0) + "% ALLOCATED"; valueColor: m.col((Number(disk.value) || 0) > 90 ? 2 : (Number(disk.value) || 0) > 80 ? 1 : 0) }
        StatusLine {
            width: col.width; theme: t; label: "POWER"
            value: m.batt < 0 ? "MAINS" : m.batt + "% " + (m.battState === "Charging" ? "CHARGING" : m.battState === "FullyCharged" ? "FULL" : "DISCHARGING")
            valueColor: m.col(m.batt >= 0 && m.batt < 10 && m.battState !== "Charging" ? 2 : m.batt >= 0 && m.batt < 25 && m.battState !== "Charging" ? 1 : 0)
        }
        StatusLine { width: col.width; theme: t; label: "UPLINK"; value: m.vpn ? "SECURE" : m.online ? "OPEN" : "OFFLINE"; valueColor: m.online ? (m.vpn ? t.bright : t.warn) : t.alert }
        StatusLine { width: col.width; theme: t; label: "SIGNAL"; value: "↓" + F.rate(down.value) + "  ↑" + F.rate(up.value) }
        StatusLine { width: col.width; theme: t; label: "SESSION"; value: "ACTIVE " + F.uptime(upt.value) }
        StatusLine { width: col.width; theme: t; label: "KERNEL"; value: String(kernel.value || "").split("-")[0] }

        Item { width: 1; height: 8 }
        Rectangle { width: col.width; height: 1; color: t.dim }
        Item { width: 1; height: 6 }

        // contextual alert banner, in the show's style
        Item {
            width: col.width
            height: banner.implicitHeight + sub.implicitHeight + 4
            readonly property bool red: !m.online || (m.batt >= 0 && m.batt < 10 && m.battState !== "Charging") || m.level === 2
            Text {
                id: banner
                width: parent.width
                wrapMode: Text.WordWrap
                text: !m.online ? "UPLINK OFFLINE"
                    : (m.batt >= 0 && m.batt < 10 && m.battState !== "Charging") ? "POWER DOWN SEQUENCE INITIATED"
                    : m.level === 2 ? "CORE OVERLOAD DETECTED"
                    : m.vpn ? "SPECTRAL CLOAKING ACTIVATED"
                    : "ALL SYSTEMS NOMINAL"
                color: parent.red ? t.alert : t.line
                font.family: t.head
                font.pixelSize: 17
                font.letterSpacing: 2
            }
            Text {
                id: sub
                anchors.top: banner.bottom
                anchors.topMargin: 4
                text: !m.online ? "ATTEMPTING TO RECALIBRATE..." : m.vpn ? "TRACE ROUTE: ENCRYPTED" : "TRACE ROUTE: OPEN CHANNEL"
                color: parent.red ? t.alert : t.dim
                font.family: t.mono
                font.pixelSize: 11
                font.letterSpacing: 1
            }
        }
    }
}
