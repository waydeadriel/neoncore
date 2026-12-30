import QtQuick

// Holographic earth: Blender-rendered turntable (globe_sheet.png, 23.4 deg axial tilt) between a
// static back layer (halo, dotted spirals, rear hexagons, back half of the orbit ring) and a static
// front layer (front half of the ring, hexagons crossing the sphere, glow nodes, light streak).
Item {
    id: hg
    property real k: 1
    property real phase: 0          // drives the flare along the orbit ring (degrees)
    width: 196; height: 204

    readonly property real cx: 98
    readonly property real cy: 102
    readonly property real rad: 62
    // orbit ring: ellipse around the globe, major axis leaning top-left -> bottom-right
    readonly property real rx: rad * 1.2
    readonly property real ry: rad * 0.3
    readonly property real ringRot: 58 * Math.PI / 180

    function ringPt(th) {
        const x = rx * Math.cos(th), y = ry * Math.sin(th);
        return [cx + x * Math.cos(ringRot) - y * Math.sin(ringRot), cy + x * Math.sin(ringRot) + y * Math.cos(ringRot)];
    }
    function hex(c, x, y, r) {
        c.beginPath();
        for (let i = 0; i <= 6; ++i) {
            const a = Math.PI / 3 * i;
            const px = x + r * Math.cos(a), py = y + r * Math.sin(a);
            if (i === 0) c.moveTo(px, py); else c.lineTo(px, py);
        }
        c.stroke();
    }
    function ring(c, th0, th1, width, alpha) {
        c.lineWidth = width; c.strokeStyle = "rgba(120,210,255," + alpha + ")";
        c.beginPath();
        for (let i = 0; i <= 64; ++i) {
            const p = ringPt(th0 + (th1 - th0) * i / 64);
            if (i === 0) c.moveTo(p[0], p[1]); else c.lineTo(p[0], p[1]);
        }
        c.stroke();
    }
    function glowDot(c, x, y, r, a) {
        const g = c.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, "rgba(220,245,255," + a + ")");
        g.addColorStop(0.3, "rgba(90,190,255," + (a * 0.6) + ")");
        g.addColorStop(1, "rgba(60,160,255,0)");
        c.fillStyle = g; c.beginPath(); c.arc(x, y, r, 0, 2 * Math.PI); c.fill();
    }

    // ---- back layer
    HC {
        k: hg.k
        onPaint: {
            const c = begin();
            // halo
            const h = c.createRadialGradient(hg.cx, hg.cy, hg.rad * 0.85, hg.cx, hg.cy, hg.rad * 1.5);
            h.addColorStop(0, "rgba(79,180,255,0.32)"); h.addColorStop(1, "rgba(79,180,255,0)");
            c.fillStyle = h; c.beginPath(); c.arc(hg.cx, hg.cy, hg.rad * 1.5, 0, 2 * Math.PI); c.fill();
            // dotted spiral arcs, fading toward their ends
            const arcs = [[hg.rad + 9, 140, 250], [hg.rad + 17, 150, 245], [hg.rad + 25, 160, 235],
                          [hg.rad + 11, -75, 35], [hg.rad + 20, -65, 28], [hg.rad + 29, -55, 18]];
            for (const a of arcs) {
                const n = Math.round((a[2] - a[1]) / 3.2);
                for (let i = 0; i <= n; ++i) {
                    const t = i / n, deg = (a[1] + (a[2] - a[1]) * t) * Math.PI / 180;
                    const al = Math.sin(t * Math.PI) * 0.85;
                    c.fillStyle = "rgba(110,215,255," + al.toFixed(2) + ")";
                    c.fillRect(hg.cx + a[0] * Math.cos(deg) - 0.55, hg.cy + a[0] * Math.sin(deg) - 0.55, 1.1, 1.1);
                }
            }
            // rear hexagons
            c.lineWidth = 0.9; c.strokeStyle = "rgba(90,190,255,0.75)";
            hg.hex(c, 18, 76, 15); hg.hex(c, 42, 54, 15); hg.hex(c, 42, 98, 15);
            hg.hex(c, 176, 122, 14); hg.hex(c, 160, 148, 14);
            // back half of the orbit ring
            hg.ring(c, Math.PI, 2 * Math.PI, 1.0, 0.45);
        }
    }

    // ---- the globe: a real sphere drawn on the GPU (shaders/globe.frag) from the earth texture.
    // Rotation is continuous; the 30 fps clock only advances the longitude uniform.
    property real rot: 0                      // 0..1 of a turn
    property int turnMs: 90000                // one full rotation
    Timer { interval: 33; repeat: true; running: hg.visible; onTriggered: hg.rot = (hg.rot + interval / hg.turnMs) % 1 }
    Image { id: earthTex; source: "earth_holo.png"; visible: false; mipmap: true; smooth: true }
    ShaderEffect {
        x: hg.cx - 64; y: hg.cy - 64; width: 128; height: 128
        property var src: earthTex
        property real lon: -hg.rot * 2 * Math.PI    // west-to-east: surface moves left to right
        property real tilt: 23.4 * Math.PI / 180
        property real tip: 14 * Math.PI / 180
        property real px: 64 * hg.k
        fragmentShader: "shaders/globe.frag.qsb"
    }

    // ---- front layer
    HC {
        k: hg.k
        onPaint: {
            const c = begin();
            // front half of the orbit ring with a faint companion
            hg.ring(c, 0, Math.PI, 1.4, 0.95);
            c.save(); c.translate(1.5, 2.5); hg.ring(c, 0.15, Math.PI - 0.15, 0.7, 0.4); c.restore();
            // hexagons crossing the sphere
            c.lineWidth = 0.9; c.strokeStyle = "rgba(150,225,255,0.85)";
            hg.hex(c, 70, 62, 15); hg.hex(c, 132, 126, 14); hg.hex(c, 114, 150, 13);
            // light streak across the lower sphere
            const sy = hg.cy + hg.rad * 0.28;
            const s = c.createLinearGradient(hg.cx - hg.rad * 1.35, sy, hg.cx + hg.rad * 0.5, sy);
            s.addColorStop(0, "rgba(120,210,255,0)"); s.addColorStop(0.55, "rgba(200,240,255,0.9)"); s.addColorStop(1, "rgba(120,210,255,0)");
            c.strokeStyle = s; c.lineWidth = 1.2;
            c.beginPath(); c.moveTo(hg.cx - hg.rad * 1.35, sy + 3); c.lineTo(hg.cx + hg.rad * 0.5, sy - 3); c.stroke();
            // glow nodes on hexagon corners and where the ring meets the limb
            hg.glowDot(c, 33, 76, 6, 0.9); hg.glowDot(c, 85, 62, 5, 0.8); hg.glowDot(c, 147, 122, 5, 0.85);
            hg.glowDot(c, hg.cx - hg.rad * 0.38, sy - 1, 7, 1.0);
            const p0 = hg.ringPt(0.25), p1 = hg.ringPt(Math.PI - 0.3);
            hg.glowDot(c, p0[0], p0[1], 6, 0.9); hg.glowDot(c, p1[0], p1[1], 5, 0.7);
        }
    }

    // ---- flare travelling along the front of the ring
    Rectangle {
        readonly property real th: ((hg.rot * 1440) % 180) * Math.PI / 180
        readonly property var p: hg.ringPt(th)
        x: p[0] - 5; y: p[1] - 5; width: 10; height: 10; radius: 5
        gradient: null
        color: "transparent"
        Rectangle { anchors.centerIn: parent; width: 10; height: 10; radius: 5; color: Qt.rgba(0.31, 0.71, 1, 0.35) }
        Rectangle { anchors.centerIn: parent; width: 3.5; height: 3.5; radius: 1.75; color: "#e6f8ff" }
        opacity: Math.sin(th)   // fades in and out at the ends of the front arc
    }
}
