import QtQuick

// DNA helix strip beside the dossier
Item {
    id: hx
    property real k: 1
    property real phase: 0
    width: 56; height: 98
    property real painted: -1000
    onPhaseChanged: if (Math.abs(phase - painted) >= 2.7) { painted = phase; cv.requestPaint() }
    HC {
        id: cv; k: hx.k
        onPaint: {
            const c = begin(); const w = lw, h = lh, cx = w / 2, A = w * 0.36;
            for (let y = 2; y < h - 2; y += 4) {
                const t = y / 12 + hx.phase * 0.05;
                const x1 = cx + A * Math.sin(t), x2 = cx - A * Math.sin(t), depth = Math.cos(t);
                c.strokeStyle = "rgba(79,180,255," + (0.15 + 0.25 * Math.abs(depth)) + ")"; c.lineWidth = 0.8;
                c.beginPath(); c.moveTo(x1, y); c.lineTo(x2, y); c.stroke();
                c.fillStyle = depth > 0 ? "#bfe8ff" : "#1f5fa8";
                c.beginPath(); c.arc(x1, y, 1.3, 0, 2 * Math.PI); c.fill();
                c.fillStyle = depth > 0 ? "#1f5fa8" : "#bfe8ff";
                c.beginPath(); c.arc(x2, y, 1.3, 0, 2 * Math.PI); c.fill();
            }
        }
    }
}
