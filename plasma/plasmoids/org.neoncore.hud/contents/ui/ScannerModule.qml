import QtQuick
import org.kde.ksysguard.sensors as Sensors
import "Format.js" as F

// radar sweep (blips on network bursts) + gyro horizon (tilts with CPU load, pitches with memory)
Item {
    id: m
    implicitWidth: 430
    implicitHeight: 270

    HudTheme { id: t }

    Sensors.Sensor { id: down; sensorId: "network/all/download"; updateRateLimit: 1000 }
    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 2000 }
    Sensors.Sensor { id: mem; sensorId: "memory/physical/usedPercent"; updateRateLimit: 3000 }

    property real sweep: 0
    property real lastDown: 0
    ListModel { id: blips }

    // one cheap timer drives the sweep (~12 fps) and fades blips
    Timer {
        interval: 80; running: true; repeat: true
        onTriggered: {
            m.sweep = (m.sweep + 6) % 360;
            for (let i = blips.count - 1; i >= 0; --i) {
                const o = blips.get(i).life - 0.025;
                if (o <= 0) blips.remove(i); else blips.setProperty(i, "life", o);
            }
        }
    }
    Connections {
        target: down
        function onValueChanged() {
            const v = Number(down.value) || 0;
            if (v > 4096 && v > m.lastDown * 1.3) {
                const n = Math.min(4, 1 + Math.floor(Math.log10(v / 4096)));
                for (let i = 0; i < n; ++i)
                    blips.append({ a: (m.sweep - 10 - Math.random() * 30) * Math.PI / 180, r: 0.2 + Math.random() * 0.75, life: 1.0 });
            }
            m.lastDown = v;
        }
    }

    Brackets { anchors.fill: parent; color: t.line }

    Text { x: 22; y: 16; text: "SCAN // PERIMETER"; color: t.line; font.family: t.head; font.pixelSize: 15; font.bold: true; font.letterSpacing: 3 }

    // radar
    Item {
        id: radar
        x: 22; y: 44
        width: 190; height: 190

        Canvas {
            anchors.fill: parent
            onPaint: {
                const c = getContext("2d"); const w = width, cx = w / 2;
                c.reset(); c.strokeStyle = "#1f5fa8"; c.lineWidth = 1;
                for (let r = 1; r <= 4; ++r) { c.beginPath(); c.arc(cx, cx, cx * r / 4 - 1, 0, 2 * Math.PI); c.stroke(); }
                c.beginPath(); c.moveTo(cx, 0); c.lineTo(cx, w); c.moveTo(0, cx); c.lineTo(w, cx); c.stroke();
                c.strokeStyle = "#4fb4ff";
                for (let k = 0; k < 72; ++k) {
                    const a = k * 5 * Math.PI / 180, l = k % 6 === 0 ? 8 : 3;
                    c.beginPath(); c.moveTo(cx + (cx - 1) * Math.cos(a), cx + (cx - 1) * Math.sin(a));
                    c.lineTo(cx + (cx - 1 - l) * Math.cos(a), cx + (cx - 1 - l) * Math.sin(a)); c.stroke();
                }
            }
        }
        Canvas {
            id: wedge
            anchors.fill: parent
            rotation: m.sweep
            onPaint: {
                const c = getContext("2d"); const w = width, cx = w / 2;
                c.reset();
                const g = c.createConicalGradient(cx, cx, 0);
                g.addColorStop(0.0, "rgba(79,180,255,0.55)");
                g.addColorStop(0.12, "rgba(79,180,255,0.0)");
                g.addColorStop(1.0, "rgba(79,180,255,0.0)");
                c.fillStyle = g;
                c.beginPath(); c.moveTo(cx, cx); c.arc(cx, cx, cx - 2, -0.75, 0.02); c.closePath(); c.fill();
                c.strokeStyle = "#bfe8ff"; c.lineWidth = 1.5;
                c.beginPath(); c.moveTo(cx, cx); c.lineTo(w - 2, cx); c.stroke();
            }
        }
        Repeater {
            model: blips
            Rectangle {
                width: 7; height: 7; radius: 3.5
                color: "#bfe8ff"
                opacity: model.life
                x: radar.width / 2 + Math.cos(model.a) * model.r * radar.width / 2 - 3.5
                y: radar.height / 2 + Math.sin(model.a) * model.r * radar.height / 2 - 3.5
                Rectangle { anchors.centerIn: parent; width: 16; height: 16; radius: 8; color: "transparent"; border.color: "#4fb4ff"; opacity: 0.5 }
            }
        }
    }

    // gyro horizon
    Item {
        id: gyro
        x: 236; y: 50
        width: 172; height: 120
        readonly property real roll: ((Number(cpu.value) || 0) - 50) * 0.6
        readonly property real pitch: ((Number(mem.value) || 0) - 50) * 0.5

        Text { text: "GYROHORIZON"; color: t.dim; font.family: t.mono; font.pixelSize: 10; font.letterSpacing: 2 }
        Item {
            id: dial
            y: 16
            width: 100; height: 100
            clip: true
            Rectangle { anchors.fill: parent; radius: width / 2; color: "transparent"; border.color: t.line; border.width: 1.5 }
            Item {
                anchors.centerIn: parent
                width: 160; height: 160
                rotation: gyro.roll
                Behavior on rotation { NumberAnimation { duration: 800 } }
                Rectangle { x: 20; y: 80 + gyro.pitch; width: 120; height: 1.5; color: t.bright }
                Repeater {
                    model: 4
                    Rectangle { x: 62; y: 80 + gyro.pitch + (index - 1.5) * 16; width: 36; height: 1; color: t.dim }
                }
            }
            Rectangle { anchors.centerIn: parent; width: 22; height: 2; color: t.warn }
        }
        Column {
            x: 112; y: 26; spacing: 4
            Text { text: "ROLL  " + gyro.roll.toFixed(1); color: t.bright; font.family: t.mono; font.pixelSize: 11 }
            Text { text: "PITCH " + gyro.pitch.toFixed(1); color: t.bright; font.family: t.mono; font.pixelSize: 11 }
            Text { text: "TRK STAT"; color: t.dim; font.family: t.mono; font.pixelSize: 10 }
            Text { text: "LOCKED"; color: t.line; font.family: t.head; font.pixelSize: 11 }
        }
    }

    Column {
        x: 236; y: 182; spacing: 3
        Text { text: "CONTACTS ...... " + blips.count; color: t.line; font.family: t.mono; font.pixelSize: 11 }
        Text { text: "SIGNAL ........ " + F.rate(down.value); color: t.line; font.family: t.mono; font.pixelSize: 11 }
        Text { text: "SWEEP ......... " + ("00" + Math.round(m.sweep)).slice(-3) + "°"; color: t.line; font.family: t.mono; font.pixelSize: 11 }
    }
}
