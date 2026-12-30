import QtQuick

Item {
    id: ac
    property real k: 1
    property date now: new Date()
    width: 82; height: 82
    onNowChanged: cv.requestPaint()
    HC {
        id: cv; k: ac.k
        onPaint: {
            const c = begin(); const w = lw, cx = w / 2, R = cx - 2;
            const g = c.createRadialGradient(cx, cx, 0, cx, cx, R);
            g.addColorStop(0, "rgba(20,60,160,0.9)"); g.addColorStop(1, "rgba(4,12,40,0.95)");
            c.fillStyle = g; c.beginPath(); c.arc(cx, cx, R, 0, 2 * Math.PI); c.fill();
            c.strokeStyle = "#4fb4ff"; c.lineWidth = 2.5; c.beginPath(); c.arc(cx, cx, R - 1, 0, 2 * Math.PI); c.stroke();
            c.strokeStyle = "rgba(79,180,255,0.35)"; c.lineWidth = 5; c.beginPath(); c.arc(cx, cx, R - 5, 0, 2 * Math.PI); c.stroke();
            c.strokeStyle = "#bfe8ff";
            for (let i = 0; i < 60; ++i) {
                const a = i * Math.PI / 30, l = i % 5 === 0 ? 6 : 2.5;
                c.lineWidth = i % 5 === 0 ? 1.4 : 0.7;
                c.beginPath(); c.moveTo(cx + (R - 9) * Math.cos(a), cx + (R - 9) * Math.sin(a));
                c.lineTo(cx + (R - 9 - l) * Math.cos(a), cx + (R - 9 - l) * Math.sin(a)); c.stroke();
            }
            const d = ac.now, s = d.getSeconds(), m = d.getMinutes() + s / 60, h = d.getHours() % 12 + m / 60;
            function hand(frac, len, wd, col) {
                const a = frac * 2 * Math.PI - Math.PI / 2;
                c.strokeStyle = col; c.lineWidth = wd; c.lineCap = "round";
                c.beginPath(); c.moveTo(cx, cx); c.lineTo(cx + len * Math.cos(a), cx + len * Math.sin(a)); c.stroke();
            }
            hand(h / 12, R * 0.45, 2.6, "#bfe8ff");
            hand(m / 60, R * 0.65, 1.8, "#bfe8ff");
            hand(s / 60, R * 0.72, 0.9, "#ff4a4a");
            c.fillStyle = "#4fb4ff"; c.beginPath(); c.arc(cx, cx, 2.6, 0, 2 * Math.PI); c.fill();
        }
    }
}
