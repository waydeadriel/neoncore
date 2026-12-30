import QtQuick
import org.kde.plasma.plasmoid

// Plexus over flowing gas. The network is painted once into three oversized layers that drift, sway,
// zoom and breathe slowly; one 30 fps clock drives all motion. Every ~45 s one layer fades out,
// re-seeds and fades back in, so the web keeps changing shape. The nebula underneath is a GPU
// shader (shaders/gas.frag) rendered at 1/6 resolution.
WallpaperItem {
    id: root

    readonly property int count: Math.max(60, configuration.Nodes || 220)
    readonly property real speed: Math.max(0.2, (configuration.Speed || 100) / 100)   // 100 = default pace

    // one shared 30 fps clock drives all motion
    property real t: 0
    Timer { interval: 33; repeat: true; running: true; onTriggered: root.t += 0.033 * root.speed }
    function wave(period, phase) { return Math.sin(2 * Math.PI * root.t / period + (phase || 0)); }

    function rng(seed) {
        let s = seed >>> 0;
        return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    }
    function gauss(r) { return (r() + r() + r() + r() - 2) / 2; }

    // nodes for one layer, in that layer's coordinates (screen + 10 % margin on every side)
    function buildNodes(seed, n) {
        const r = rng(seed), W = width, H = height, mx = W * 0.1, my = H * 0.1, out = [];
        for (let i = 0; i < n; ++i) {
            const tt = r();
            out.push({
                x: mx + tt * W * 1.1 - W * 0.05 + (r() - 0.5) * 40,
                y: my + H * (0.75 - 0.45 * tt) + gauss(r) * H * 0.16 + H * 0.075 * Math.sin(tt * 6),
                z: 0.25 + r() * 0.75
            });
        }
        return out;
    }

    // static sky: gradient, violet glow and stars
    Canvas {
        id: sky
        anchors.fill: parent
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            const c = getContext("2d"), W = width, H = height;
            c.reset();
            const g = c.createLinearGradient(0, 0, 0, H);
            g.addColorStop(0, "#06061a"); g.addColorStop(1, "#140b33");
            c.fillStyle = g; c.fillRect(0, 0, W, H);
            const rg = c.createRadialGradient(W * 0.62, H * 0.46, 0, W * 0.62, H * 0.46, W * 0.62);
            rg.addColorStop(0, "rgba(122,92,255,0.20)"); rg.addColorStop(1, "rgba(122,92,255,0)");
            c.fillStyle = rg; c.fillRect(0, 0, W, H);
            const r = root.rng(11);
            for (let i = 0; i < 380; ++i) {
                c.fillStyle = "rgba(205,230,255," + (0.15 + r() * 0.6).toFixed(2) + ")";
                c.beginPath(); c.arc(r() * W, r() * H, 0.4 + r() * 1.1, 0, 6.283); c.fill();
            }
            const v = c.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, W * 0.75);
            v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.5)");
            c.fillStyle = v; c.fillRect(0, 0, W, H);
        }
    }

    // flowing nebula gas (GPU shader, rendered at 1/6 resolution: it is soft anyway)
    ShaderEffect {
        id: gas
        anchors.fill: parent
        property real time: Math.floor(root.t * 10) / 10   // 10 fps is plenty for slow smoke
        property real aspect: root.width / Math.max(1, root.height)
        property real strength: 0.55
        fragmentShader: "shaders/gas.frag.qsb"
        layer.enabled: true
        layer.textureSize: Qt.size(Math.ceil(width / 6), Math.ceil(height / 6))
        layer.smooth: true
    }

    // one network layer, painted once at half resolution
    component NetLayer: Canvas {
        id: nl
        property var nodes: []
        readonly property real res: 0.5
        readonly property real lw: root.width * 1.2
        readonly property real lh: root.height * 1.2
        width: Math.ceil(lw * res); height: Math.ceil(lh * res)
        scale: 1 / res
        transformOrigin: Item.TopLeft
        onNodesChanged: requestPaint()
        renderStrategy: Canvas.Cooperative

        readonly property int bands: 8
        readonly property int levels: 4
        readonly property var palette: {
            const out = [];
            for (let b = 0; b < bands; ++b) {
                const u = (b + 0.5) / bands, a = [0, 229, 255], v = [122, 92, 255], m = [255, 43, 214];
                const p = u < 0.5 ? a : v, q = u < 0.5 ? v : m, f = u < 0.5 ? u * 2 : (u - 0.5) * 2;
                out.push([Math.round(p[0] + (q[0] - p[0]) * f), Math.round(p[1] + (q[1] - p[1]) * f), Math.round(p[2] + (q[2] - p[2]) * f)]);
            }
            return out;
        }
        function rgba(band, alpha) { const c = palette[band]; return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + alpha.toFixed(3) + ")"; }

        onPaint: {
            const c = getContext("2d"), ns = nodes, n = ns.length, W = root.width;
            c.reset();
            c.setTransform(res, 0, 0, res, 0, 0);
            if (!n) return;
            const D = 118 * W / 1829, D2 = D * D;
            const buckets = [], dots = [];
            for (let i = 0; i < bands * levels; ++i) { buckets.push([]); dots.push([]); }
            const band = (x) => Math.max(0, Math.min(bands - 1, ((x - lw * 0.083) / W * bands) | 0));
            for (let i = 0; i < n; ++i) {
                const o = ns[i];
                dots[band(o.x) * levels + Math.min(levels - 1, (o.z * levels) | 0)].push(o.x, o.y);
            }
            for (let i = 0; i < n; ++i) {
                const a = ns[i];
                for (let j = i + 1; j < n; ++j) {
                    const b = ns[j], dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy;
                    if (d2 > D2) continue;
                    const al = (1 - Math.sqrt(d2) / D) * Math.min(a.z, b.z);
                    if (al < 0.08) continue;
                    buckets[band(a.x) * levels + Math.min(levels - 1, (al * levels) | 0)].push(a.x, a.y, b.x, b.y);
                }
            }
            for (let b = 0; b < bands; ++b) for (let l = 0; l < levels; ++l) {
                const seg = buckets[b * levels + l];
                if (!seg.length) continue;
                c.strokeStyle = rgba(b, 0.6 * (l + 0.6) / levels);
                c.lineWidth = 0.7 + 0.45 * l;
                c.beginPath();
                for (let i = 0; i < seg.length; i += 4) { c.moveTo(seg[i], seg[i + 1]); c.lineTo(seg[i + 2], seg[i + 3]); }
                c.stroke();
            }
            for (let b = 0; b < bands; ++b) for (let l = 0; l < levels; ++l) {
                const pts = dots[b * levels + l];
                if (!pts.length) continue;
                const z = (l + 0.5) / levels, r = 1 + 2.6 * z * z;
                const layers = [[r * 2.4, rgba(b, 0.22 * z)], [r, rgba(b, z)], [r * 0.45, "rgba(255,255,255," + (0.85 * z).toFixed(3) + ")"]];
                for (let q = 0; q < 3; ++q) {
                    c.fillStyle = layers[q][1];
                    c.beginPath();
                    for (let i = 0; i < pts.length; i += 2) { c.moveTo(pts[i] + layers[q][0], pts[i + 1]); c.arc(pts[i], pts[i + 1], layers[q][0], 0, 6.283); }
                    c.fill();
                }
            }
        }
    }

    // a drifting layer: outer item = slow regen fade, inner = drift / sway / zoom / breathing
    component Drift: Item {
        id: dr
        property int seed: 1
        property real share: 0.5              // fraction of the node count in this layer
        property real ampX: 40                // drift amplitude in px
        property real ampY: 26
        property int px: 52000                // drift periods
        property int py: 41000
        property real sway: 1.2               // degrees
        property real depth: 1.0              // parallax: bigger = nearer, moves more
        width: root.width; height: root.height
        function reseed() { dr.seed = dr.seed + 7919; layer.nodes = root.buildNodes(dr.seed, Math.round(root.count * dr.share)); }
        Component.onCompleted: layer.nodes = root.buildNodes(seed, Math.round(root.count * share))
        Connections { target: root; function onWidthChanged() { layer.nodes = root.buildNodes(dr.seed, Math.round(root.count * dr.share)); } }

        Item {
            id: mover
            width: root.width * 1.2; height: root.height * 1.2
            x: -root.width * 0.1 + dr.ampX * dr.depth * root.wave(dr.px / 1000, dr.seed)
            y: -root.height * 0.1 + dr.ampY * dr.depth * root.wave(dr.py / 1000, dr.seed * 0.7)
            rotation: dr.sway * root.wave(dr.px * 1.4 / 1000, dr.seed * 0.3)
            scale: 1.0 + 0.02 * dr.depth * (1 + root.wave(dr.py * 1.3 / 1000, dr.seed * 1.1))
            opacity: 0.85 + 0.15 * root.wave(dr.py * 0.6 / 1000, dr.seed * 0.5)
            NetLayer { id: layer }
        }
        // regeneration: fade out over 7 s, re-seed, fade back in over 7 s
        property real regenAt: -1000
        property bool reseeded: true
        readonly property real dt: root.t - regenAt
        opacity: dt < 0 || dt > 14 ? 1 : dt < 7 ? 0.5 + 0.5 * Math.cos(Math.PI * dt / 7) : 0.5 - 0.5 * Math.cos(Math.PI * (dt - 7) / 7)
        onDtChanged: if (!reseeded && dt >= 7) { reseeded = true; reseed(); }
        function regen() { regenAt = root.t; reseeded = false; }
    }

    Drift { id: d1; seed: 21; share: 0.8; ampX: 46; ampY: 30; px: 58000; py: 47000; sway: 1.0; depth: 0.7 }
    Drift { id: d2; seed: 57; share: 0.45; ampX: 60; ampY: 36; px: 44000; py: 53000; sway: 1.6; depth: 1.0 }
    Drift { id: d3; seed: 93; share: 0.4; ampX: 80; ampY: 44; px: 66000; py: 39000; sway: 2.0; depth: 1.3 }

    // keep the web evolving: one layer at a time regenerates
    Timer {
        property int next: 0
        interval: 45000 / root.speed; running: true; repeat: true
        onTriggered: { [d1, d2, d3][next].regen(); next = (next + 1) % 3; }
    }
}
