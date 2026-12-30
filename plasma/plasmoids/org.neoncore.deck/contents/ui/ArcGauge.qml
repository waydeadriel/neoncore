import QtQuick

// segmented arc gauge: track, value arc, ticks, optional inner arc
Item {
    id: g
    property real k: 1
    property real value: 0        // 0..1
    property real inner: -1       // 0..1, -1 = none
    property color color: "#4fb4ff"
    property color innerColor: "#f2c14e"
    property real start: 135
    property real span: 270
    property real thickness: 6
    property int segments: 0      // 0 = continuous
    onValueChanged: cv.requestPaint()
    onInnerChanged: cv.requestPaint()
    onColorChanged: cv.requestPaint()
    onInnerColorChanged: cv.requestPaint()
    HC {
        id: cv; k: g.k
        onPaint: {
            const c = begin(); const w = lw, cx = w / 2, th = g.thickness, r = cx - th;
            const a0 = g.start * Math.PI / 180, sp = g.span * Math.PI / 180;
            c.lineWidth = th; c.lineCap = "butt";
            c.strokeStyle = "rgba(79,180,255,0.15)";
            c.beginPath(); c.arc(cx, cx, r, a0, a0 + sp); c.stroke();
            c.strokeStyle = g.color;
            const v = Math.max(0, Math.min(1, g.value));
            if (g.segments > 0) {
                const lit = Math.round(v * g.segments), seg = sp / g.segments;
                for (let i = 0; i < lit; ++i) { c.beginPath(); c.arc(cx, cx, r, a0 + i * seg + 0.02, a0 + (i + 1) * seg - 0.02); c.stroke(); }
            } else { c.beginPath(); c.arc(cx, cx, r, a0, a0 + sp * v); c.stroke(); }
            if (g.inner >= 0) {
                c.lineWidth = th * 0.6; c.strokeStyle = "rgba(242,193,78,0.15)";
                c.beginPath(); c.arc(cx, cx, r - th * 1.6, a0, a0 + sp); c.stroke();
                c.strokeStyle = g.innerColor;
                c.beginPath(); c.arc(cx, cx, r - th * 1.6, a0, a0 + sp * Math.max(0, Math.min(1, g.inner))); c.stroke();
            }
            c.lineWidth = 0.8; c.strokeStyle = "rgba(79,180,255,0.6)";
            for (let i = 0; i <= 10; ++i) {
                const a = a0 + sp * i / 10;
                c.beginPath(); c.moveTo(cx + (r + th * 0.7) * Math.cos(a), cx + (r + th * 0.7) * Math.sin(a));
                c.lineTo(cx + (r + th * 1.2) * Math.cos(a), cx + (r + th * 1.2) * Math.sin(a)); c.stroke();
            }
        }
    }
}
