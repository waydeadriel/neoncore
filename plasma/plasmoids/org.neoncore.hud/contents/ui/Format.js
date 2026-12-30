.pragma library

function rate(bytesPerSec) {
    const v = Number(bytesPerSec) || 0;
    if (v >= 1048576) return (v / 1048576).toFixed(1) + " MiB/s";
    if (v >= 1024) return (v / 1024).toFixed(0) + " KiB/s";
    return v.toFixed(0) + " B/s";
}

function gib(bytes) {
    return ((Number(bytes) || 0) / 1073741824).toFixed(1);
}

function uptime(seconds) {
    const s = Math.floor(Number(seconds) || 0);
    const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
    const pad = n => (n < 10 ? "0" : "") + n;
    return (d > 0 ? d + "D " : "") + pad(h) + ":" + pad(m);
}

// "39450.37"-style coordinate readout from any counter
function coord(v) {
    const n = Math.abs(Number(v) || 0) % 100000;
    const s = n.toFixed(2);
    return "0".repeat(Math.max(0, 8 - s.length)) + s;
}
