import QtQuick

// small shaded planet with a sliding surface band, optional ring and pedestal
Item {
    id: pl
    property real k: 1
    property real phase: 0
    property color tint: "#3fd6c8"
    property bool ring: false
    property bool pedestal: false
    width: 60; height: 60
    property real painted: -1000
    onPhaseChanged: if (Math.abs(phase - painted) >= 2.7) { painted = phase; cv.requestPaint() }
    HC {
        id: cv; k: pl.k
        onPaint: {
            const c = begin(); const w = lw, cx = w / 2, R = cx - 3;
            const g = c.createRadialGradient(cx - R * 0.35, cx - R * 0.35, R * 0.1, cx, cx, R);
            g.addColorStop(0, Qt.lighter(pl.tint, 1.4)); g.addColorStop(0.55, pl.tint); g.addColorStop(1, "rgba(2,8,20,0.95)");
            c.fillStyle = g; c.beginPath(); c.arc(cx, cx, R, 0, 2 * Math.PI); c.fill();
            c.save(); c.beginPath(); c.arc(cx, cx, R, 0, 2 * Math.PI); c.clip();
            c.strokeStyle = "rgba(255,255,255,0.16)"; c.lineWidth = 2;
            for (let i = -3; i <= 3; ++i) {
                const off = ((pl.phase * 0.5 + i * 12) % 84) - 42;
                c.beginPath(); c.ellipse(cx + off - R, cx - R * 0.18 + i * 5, R * 2, R * 0.35); c.stroke();
            }
            c.restore();
            c.strokeStyle = "rgba(191,232,255,0.7)"; c.lineWidth = 1;
            c.beginPath(); c.arc(cx, cx, R, -2.4, -0.6); c.stroke();
            if (pl.ring) { c.strokeStyle = "rgba(79,180,255,0.7)"; c.beginPath(); c.ellipse(1, cx - 6, w - 2, 12); c.stroke(); }
        }
    }
    Repeater {
        model: pl.pedestal ? 2 : 0
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            y: pl.height + 2 + index * 6
            width: pl.width * (0.5 - index * 0.12); height: width * 0.25; radius: height / 2
            color: "transparent"; border.color: "#4fb4ff"; opacity: 0.7 - index * 0.25
        }
    }
}
