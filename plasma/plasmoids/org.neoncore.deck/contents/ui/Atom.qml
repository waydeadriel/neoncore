import QtQuick

Item {
    id: at
    property real k: 1
    property real phase: 0
    width: 32; height: 32
    Item {
    anchors.fill: parent
    rotation: at.phase * 0.573
    HC {
        id: cv; k: at.k
        onPaint: {
            const c = begin(); const w = lw, cx = w / 2;
            c.strokeStyle = "#4fb4ff"; c.lineWidth = 1;
            for (let i = 0; i < 3; ++i) {
                c.save(); c.translate(cx, cx); c.rotate(i * Math.PI / 3);
                c.beginPath(); c.ellipse(-cx + 2, -5, w - 4, 10); c.stroke(); c.restore();
            }
            c.fillStyle = "#bfe8ff"; c.beginPath(); c.arc(cx, cx, 2.5, 0, 2 * Math.PI); c.fill();
        }
    }
    }
}
