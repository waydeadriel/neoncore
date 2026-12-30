import QtQuick

// A canvas that renders at the stage's scaled size (crisp inside the scaled 1280x720 stage).
// Paint in logical units: call begin() for a context already scaled by k; use lw/lh for the size.
Canvas {
    id: hc
    property real k: 1
    property real lw: parent ? parent.width : 0
    property real lh: parent ? parent.height : 0
    width: Math.max(1, lw * k); height: Math.max(1, lh * k)
    scale: 1 / k
    transformOrigin: Item.TopLeft
    onKChanged: requestPaint()
    function begin() {
        const c = getContext("2d");
        c.reset();
        c.setTransform(k, 0, 0, k, 0, 0);
        return c;
    }
}
