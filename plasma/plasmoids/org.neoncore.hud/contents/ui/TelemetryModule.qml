import QtQuick
import org.kde.ksysguard.sensors as Sensors
import "Format.js" as F

// per-core bars, a peaked CPU/network history chart, and coordinate readouts
Item {
    id: m
    implicitWidth: 430
    implicitHeight: 336

    HudTheme { id: t }

    Sensors.Sensor { id: cores; sensorId: "cpu/all/coreCount"; updateRateLimit: 600000 }
    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: down; sensorId: "network/all/download"; updateRateLimit: 2000 }
    Sensors.Sensor { id: up; sensorId: "network/all/upload"; updateRateLimit: 2000 }
    Sensors.Sensor { id: dread; sensorId: "disk/all/read"; updateRateLimit: 2000 }
    Sensors.Sensor { id: dwrite; sensorId: "disk/all/write"; updateRateLimit: 2000 }
    Sensors.Sensor { id: memUsed; sensorId: "memory/physical/used"; updateRateLimit: 3000 }
    Sensors.Sensor { id: upt; sensorId: "os/system/uptime"; updateRateLimit: 10000 }

    property var cpuHist: []
    property var netHist: []
    Timer {
        interval: 2000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: {
            const c = m.cpuHist.slice(-39); c.push(Number(cpu.value) || 0); m.cpuHist = c;
            const n = m.netHist.slice(-39); n.push(Number(down.value) || 0); m.netHist = n;
            chart.requestPaint();
        }
    }

    Brackets { anchors.fill: parent; color: t.line }

    Text { x: 22; y: 16; text: "TELEMETRY // CORE ARRAY"; color: t.line; font.family: t.head; font.pixelSize: 15; font.bold: true; font.letterSpacing: 3 }

    // core bars
    Column {
        x: 22; y: 46; spacing: 4
        Repeater {
            model: Number(cores.value) || 4
            Item {
                width: 190; height: 12
                Sensors.Sensor { id: core; sensorId: "cpu/cpu" + index + "/usage"; updateRateLimit: 2000 }
                readonly property real v: Math.max(0, Math.min(100, Number(core.value) || 0))
                Text { text: "C" + index; color: t.dim; font.family: t.mono; font.pixelSize: 10; anchors.verticalCenter: parent.verticalCenter }
                Rectangle { x: 24; y: 5; width: 150; height: 2; color: t.faint }
                Repeater { model: 11; Rectangle { x: 24 + index * 15; y: 3; width: 1; height: 6; color: t.dim } }
                Rectangle {
                    x: 24; y: 4; height: 4; width: 150 * parent.v / 100
                    color: parent.v > 90 ? t.alert : parent.v > 70 ? t.warn : t.line
                    Behavior on width { NumberAnimation { duration: 500 } }
                }
                Rectangle { x: 24 + 150 * parent.v / 100 - 3; y: 2; width: 6; height: 8; radius: 1; color: t.bright; Behavior on x { NumberAnimation { duration: 500 } } }
            }
        }
    }

    // coordinate readouts from real counters
    Column {
        x: 236; y: 46; spacing: 3
        Repeater {
            model: [["A", down.value], ["B", up.value], ["C", dread.value], ["D", dwrite.value], ["E", (Number(memUsed.value) || 0) / 1048576], ["F", upt.value]]
            Text { text: modelData[0] + "-" + F.coord(modelData[1]); color: index < 2 ? t.bright : t.line; font.family: t.mono; font.pixelSize: 13; font.letterSpacing: 1 }
        }
        Item { width: 1; height: 4 }
        Text { text: "ELEVATION  " + (Number(cpu.value) || 0).toFixed(1); color: t.dim; font.family: t.mono; font.pixelSize: 10 }
        Text { text: "DISTANCE   " + F.rate(down.value); color: t.dim; font.family: t.mono; font.pixelSize: 10 }
    }

    // peaked history chart
    Canvas {
        id: chart
        x: 22; y: 200
        width: parent.width - 44; height: 110
        onPaint: {
            const c = getContext("2d"); const w = width, h = height;
            c.reset();
            c.strokeStyle = "rgba(79,180,255,0.25)"; c.lineWidth = 1;
            for (let i = 0; i <= 8; ++i) { c.beginPath(); c.moveTo(i * w / 8, 0); c.lineTo(i * w / 8, h); c.stroke(); }
            c.beginPath(); c.moveTo(0, h - 0.5); c.lineTo(w, h - 0.5); c.stroke();
            function peaks(data, max, fill, stroke) {
                if (data.length < 2) return;
                const step = w / 39;
                c.beginPath(); c.moveTo(0, h);
                for (let i = 0; i < data.length; ++i) c.lineTo(i * step, h - Math.min(1, data[i] / max) * (h - 8));
                c.lineTo((data.length - 1) * step, h); c.closePath();
                c.fillStyle = fill; c.fill();
                c.beginPath();
                for (let i = 0; i < data.length; ++i) { const y = h - Math.min(1, data[i] / max) * (h - 8); i ? c.lineTo(i * step, y) : c.moveTo(0, y); }
                c.strokeStyle = stroke; c.lineWidth = 1.5; c.stroke();
                c.fillStyle = "#bfe8ff";
                for (let i = 1; i < data.length - 1; ++i)
                    if (data[i] > data[i - 1] && data[i] >= data[i + 1] && data[i] > max * 0.08) {
                        c.beginPath(); c.arc(i * step, h - Math.min(1, data[i] / max) * (h - 8), 2.2, 0, 2 * Math.PI); c.fill();
                    }
            }
            peaks(m.netHist, Math.max(65536, Math.max.apply(null, m.netHist.concat([1]))), "rgba(31,95,168,0.35)", "rgba(31,95,168,0.9)");
            peaks(m.cpuHist, 100, "rgba(79,180,255,0.22)", "#4fb4ff");
        }
    }
    Text { x: 22; y: 186; text: "CPU ▲  NET ▲   T-80s → NOW"; color: t.dim; font.family: t.mono; font.pixelSize: 10 }
}
