import QtQuick

// Radial HUD calendar: day segments around the rim (alternate weeks protrude), month ring inside,
// month/year + selected date + TODAY in the centre. Click a month or day, use the arrows, or scroll.
Item {
    id: cal
    property real k: 1
    property date now: new Date()
    width: 136; height: 136

    property int viewYear: now.getFullYear()
    property int viewMonth: now.getMonth()     // 0..11
    property int selDay: now.getDate()
    readonly property string todayKey: Qt.formatDate(now, "yyyyMMdd")
    onTodayKeyChanged: cv.requestPaint()
    onViewYearChanged: cv.requestPaint()
    onViewMonthChanged: cv.requestPaint()
    onSelDayChanged: cv.requestPaint()
    property int hoverDay: 0
    property int hoverMonth: -1
    property string hoverBtn: ""               // "prev" | "next" | "today"
    property bool inside: false
    // animated hover amounts (repaint while they move)
    property real grow: 0
    property real mgrow: 0
    property real pulse: 1
    onHoverDayChanged: { if (hoverDay) growAnim.restart(); else grow = 0; cv.requestPaint(); }
    onHoverMonthChanged: { if (hoverMonth >= 0) mgrowAnim.restart(); else mgrow = 0; cv.requestPaint(); }
    onHoverBtnChanged: cv.requestPaint()
    onGrowChanged: cv.requestPaint()
    onMgrowChanged: cv.requestPaint()
    onPulseChanged: cv.requestPaint()
    NumberAnimation { id: growAnim; target: cal; property: "grow"; from: 0; to: 1; duration: 180; easing.type: Easing.OutBack; easing.overshoot: 2.2 }
    NumberAnimation { id: mgrowAnim; target: cal; property: "mgrow"; from: 0; to: 1; duration: 160; easing.type: Easing.OutBack; easing.overshoot: 2 }
    NumberAnimation { id: pulseAnim; target: cal; property: "pulse"; from: 0; to: 1; duration: 520; easing.type: Easing.OutCubic }
    function relText(d) {
        const a = new Date(viewYear, viewMonth, d), b = new Date(now.getFullYear(), now.getMonth(), now.getDate());
        const n = Math.round((a - b) / 86400000);
        return n === 0 ? "TODAY" : n > 0 ? "T-MINUS " + n + (n === 1 ? " DAY" : " DAYS") : (-n) + (n === -1 ? " DAY AGO" : " DAYS AGO");
    }

    // rotating bracket ring that appears around the calendar while the cursor is over it
    HC {
        id: halo; k: cal.k
        opacity: cal.inside ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 220 } }
        onPaint: {
            const c = begin(), X = cal.cx, r = 66.5;
            c.lineWidth = 0.6; c.strokeStyle = "rgba(79,180,255,0.55)";
            for (let i = 0; i < 48; ++i) { const a = i * Math.PI / 24; c.beginPath(); c.arc(X, X, r, a, a + 0.04); c.stroke(); }
            c.lineWidth = 1.4; c.strokeStyle = "rgba(191,232,255,0.9)";
            for (let q = 0; q < 4; ++q) { const a = q * Math.PI / 2 + 0.35; c.beginPath(); c.arc(X, X, r, a, a + 0.5); c.stroke(); }
        }
        transform: Rotation { id: haloRot; origin.x: cal.cx; origin.y: cal.cx }
        NumberAnimation { target: haloRot; property: "angle"; from: 0; to: 360; duration: 14000; loops: Animation.Infinite; running: cal.inside }
    }

    readonly property real cx: width / 2
    readonly property real rDayIn: 40
    readonly property real rDayOut: 52
    readonly property real rDayLong: 61
    readonly property real rMonIn: 28
    readonly property real rMonOut: 37
    readonly property var monthNames: ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    readonly property var dayNames: ["SU", "MO", "TU", "WE", "TH", "FR", "SA"]

    function daysIn(y, m) { return new Date(y, m + 1, 0).getDate(); }
    function shift(d) {
        let m = viewMonth + d, y = viewYear;
        while (m < 0) { m += 12; y--; }
        while (m > 11) { m -= 12; y++; }
        viewYear = y; viewMonth = m;
        selDay = Math.min(selDay, daysIn(y, m));
    }
    function goToday() { viewYear = now.getFullYear(); viewMonth = now.getMonth(); selDay = now.getDate(); }
    // canvas angle (0 = right, clockwise) of the start of slot i out of n, starting at the top
    function ang(i, n) { return -Math.PI / 2 + 2 * Math.PI * i / n; }
    function slotAt(x, y, n) {
        let a = Math.atan2(y - cx, x - cx) + Math.PI / 2;
        if (a < 0) a += 2 * Math.PI;
        return Math.floor(a / (2 * Math.PI) * n) % n;
    }
    function weekLong(d) {   // protrude every other calendar week (Mon-start)
        const first = (new Date(viewYear, viewMonth, 1).getDay() + 6) % 7;
        return Math.floor((d - 1 + first) / 7) % 2 === 0;
    }

    HC {
        id: cv; k: cal.k
        function seg(c, a0, a1, r0, r1) {
            c.beginPath(); c.arc(cal.cx, cal.cx, r1, a0, a1); c.arc(cal.cx, cal.cx, r0, a1, a0, true); c.closePath();
        }
        function radialText(c, txt, a, r, font, color) {
            c.save();
            c.translate(cal.cx + r * Math.cos(a), cal.cx + r * Math.sin(a));
            c.rotate(Math.sin(a) > 0.05 ? a - Math.PI / 2 : a + Math.PI / 2);
            c.font = font; c.fillStyle = color; c.textAlign = "center"; c.textBaseline = "middle";
            c.fillText(txt, 0, 0);
            c.restore();
        }
        onPaint: {
            const c = begin(), X = cal.cx;
            const n = cal.daysIn(cal.viewYear, cal.viewMonth);
            const isNowMonth = cal.viewYear === cal.now.getFullYear() && cal.viewMonth === cal.now.getMonth();
            // backing disc
            const bg = c.createRadialGradient(X, X, 10, X, X, cal.rDayLong + 3);
            bg.addColorStop(0, "rgba(4,14,34,0.92)"); bg.addColorStop(1, "rgba(4,14,34,0.55)");
            c.fillStyle = bg; c.beginPath(); c.arc(X, X, cal.rDayOut + 1, 0, 2 * Math.PI); c.fill();
            // day segments
            for (let d = 1; d <= n; ++d) {
                const a0 = cal.ang(d - 1, n) + 0.012, a1 = cal.ang(d, n) - 0.012, am = (a0 + a1) / 2;
                const isLong = cal.weekLong(d), r1 = isLong ? cal.rDayLong : cal.rDayOut;
                const wd = new Date(cal.viewYear, cal.viewMonth, d).getDay();
                const today = isNowMonth && d === cal.now.getDate(), sel = d === cal.selDay;
                const hov = d === cal.hoverDay, g = hov ? cal.grow : 0;
                const ha = hov ? 0.018 * g : 0;   // hovered segment also widens a little
                seg(c, a0 - ha, a1 + ha, cal.rDayIn - 1.5 * g, r1 + 7 * g);
                c.fillStyle = today ? "rgba(79,180,255,0.85)" : hov ? "rgba(79,180,255," + (0.35 + 0.3 * g).toFixed(2) + ")" : isLong ? "rgba(20,60,110,0.55)" : "rgba(10,34,70,0.55)";
                c.fill();
                c.lineWidth = hov ? 1.3 : sel ? 1.3 : 0.6;
                c.strokeStyle = hov ? "#e6f8ff" : sel ? "#f2c14e" : "rgba(79,180,255,0.75)";
                c.stroke();
                if (sel && cal.pulse < 1) {   // click flash: an outline that expands away from the segment
                    seg(c, a0 - 0.03 * cal.pulse, a1 + 0.03 * cal.pulse, cal.rDayIn - 3 * cal.pulse, r1 + 10 * cal.pulse);
                    c.lineWidth = 1.2; c.strokeStyle = "rgba(242,193,78," + (1 - cal.pulse).toFixed(2) + ")"; c.stroke();
                }
                const weekend = wd === 0 || wd === 6;
                radialText(c, String(d), am, cal.rDayIn + 6 + 2 * g, hov ? "bold " + Math.round(7 + 2 * g) + "px Rajdhani" : "bold 7px Rajdhani",
                           today ? "#041220" : hov ? "#ffffff" : weekend ? "#f2c14e" : "#bfe8ff");
                if (isLong || hov) radialText(c, cal.dayNames[wd], am, (isLong ? cal.rDayOut : cal.rDayOut - 3) + 4.5 + 5 * g, hov ? "bold 5px Rajdhani" : "bold 4px Rajdhani",
                           today ? "#041220" : hov ? "#e6f8ff" : "rgba(120,200,255,0.9)");
            }
            // tick ring between days and months
            c.fillStyle = "rgba(79,180,255,0.7)";
            for (let i = 0; i < 72; ++i) {
                const a = i * Math.PI / 36, r = 38.6;
                c.fillRect(X + r * Math.cos(a) - 0.35, X + r * Math.sin(a) - 0.35, 0.7, 0.7);
            }
            // month ring
            for (let m = 0; m < 12; ++m) {
                const a0 = cal.ang(m, 12) + 0.01, a1 = cal.ang(m + 1, 12) - 0.01;
                const cur = m === cal.viewMonth, mh = m === cal.hoverMonth, mg = mh ? cal.mgrow : 0;
                seg(c, a0, a1, cal.rMonIn - 1 * mg, cal.rMonOut + 2.5 * mg);
                c.fillStyle = cur ? "rgba(79,180,255,0.45)" : mh ? "rgba(79,180,255," + (0.2 + 0.25 * mg).toFixed(2) + ")" : "rgba(8,26,56,0.6)"; c.fill();
                c.lineWidth = mh ? 1 : 0.5; c.strokeStyle = mh ? "#e6f8ff" : "rgba(79,180,255,0.6)"; c.stroke();
                radialText(c, cal.monthNames[m], (a0 + a1) / 2, (cal.rMonIn + cal.rMonOut) / 2 + 0.7 * mg, mh ? "bold 5px Rajdhani" : "bold 4px Rajdhani",
                           mh || cur ? "#ffffff" : (m === cal.now.getMonth() && cal.viewYear === cal.now.getFullYear()) ? "#f2c14e" : "rgba(120,200,255,0.85)");
            }
            // centre: arc ornaments
            c.lineWidth = 1.6; c.strokeStyle = "rgba(79,180,255,0.8)";
            c.beginPath(); c.arc(X, X, 24, -2.4, -0.75); c.stroke();
            c.beginPath(); c.arc(X, X, 24, 0.75, 2.4); c.stroke();
            c.lineWidth = 0.7; c.strokeStyle = "rgba(242,193,78,0.8)";
            c.beginPath(); c.arc(X, X, 26.3, -0.6, 0.6); c.stroke();
            c.beginPath(); c.arc(X, X, 26.3, Math.PI - 0.6, Math.PI + 0.6); c.stroke();
            // centre text
            c.textAlign = "center"; c.textBaseline = "middle";
            c.font = "bold 7px Rajdhani"; c.fillStyle = "#e6f8ff";
            c.fillText(Qt.formatDate(new Date(cal.viewYear, cal.viewMonth, 1), "MMMM yyyy").toUpperCase(), X, X - 9);
            const showDay = cal.hoverDay || cal.selDay;
            const sd = new Date(cal.viewYear, cal.viewMonth, showDay);
            c.font = "5px 'Share Tech Mono'"; c.fillStyle = cal.hoverDay ? "#f2c14e" : "#4fb4ff";
            c.fillText(Qt.formatDate(sd, "ddd dd.MM.yy").toUpperCase(), X, X - 1.5);
            if (cal.hoverDay) {
                c.font = "bold 4px Rajdhani"; c.fillStyle = "rgba(230,248,255," + (0.5 + 0.5 * Math.min(1, cal.grow)).toFixed(2) + ")";
                c.fillText(cal.relText(cal.hoverDay), X, X - 16);
            }
            // arrows (glow + nudge outward on hover)
            for (const [btn, sx] of [["prev", -1], ["next", 1]]) {
                const h = cal.hoverBtn === btn, ax = X + sx * (19 + (h ? 1.5 : 0));
                if (h) { c.fillStyle = "rgba(79,180,255,0.3)"; c.beginPath(); c.arc(ax, X - 1, 5, 0, 2 * Math.PI); c.fill();
                         c.lineWidth = 0.7; c.strokeStyle = "#e6f8ff"; c.stroke(); }
                c.font = h ? "bold 11px Rajdhani" : "bold 9px Rajdhani"; c.fillStyle = h ? "#ffffff" : "#bfe8ff";
                c.fillText(sx < 0 ? "‹" : "›", ax, X - 1.5);
            }
            // TODAY pill
            const th = cal.hoverBtn === "today";
            c.lineWidth = th ? 1.2 : 0.8; c.strokeStyle = th ? "#ffffff" : isNowMonth && cal.selDay === cal.now.getDate() ? "rgba(79,180,255,0.6)" : "#f2c14e";
            c.fillStyle = th ? "rgba(79,180,255,0.75)" : "rgba(20,60,110,0.8)";
            c.beginPath(); c.moveTo(X - 9, X + 5); c.lineTo(X + 9, X + 5); c.lineTo(X + 11, X + 8.5); c.lineTo(X + 9, X + 12);
            c.lineTo(X - 9, X + 12); c.lineTo(X - 11, X + 8.5); c.closePath(); c.fill(); c.stroke();
            c.font = "bold 5px Rajdhani"; c.fillStyle = "#e6f8ff"; c.fillText("TODAY", X, X + 8.7);
        }
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        hoverEnabled: true
        onEntered: cal.inside = true
        onExited: { cal.hoverDay = 0; cal.hoverMonth = -1; cal.hoverBtn = ""; cal.inside = false; }
        onPositionChanged: (m) => {
            const dx = m.x - cal.cx, dy = m.y - cal.cx, r = Math.sqrt(dx * dx + dy * dy);
            cal.hoverBtn = (Math.abs(dx) <= 12 && dy >= 4 && dy <= 13) ? "today"
                         : (Math.abs(dy) <= 7 && Math.abs(dx + 19) <= 6) ? "prev"
                         : (Math.abs(dy) <= 7 && Math.abs(dx - 19) <= 6) ? "next" : "";
            cal.hoverMonth = (r >= cal.rMonIn && r <= cal.rMonOut) ? cal.slotAt(m.x, m.y, 12) : -1;
            let d = 0;
            if (r >= cal.rDayIn && r <= cal.rDayLong) {
                const n = cal.daysIn(cal.viewYear, cal.viewMonth), dd = cal.slotAt(m.x, m.y, n) + 1;
                if (r <= (cal.weekLong(dd) ? cal.rDayLong : cal.rDayOut)) d = dd;
            }
            cal.hoverDay = d;
        }
        onClicked: (m) => {
            const dx = m.x - cal.cx, dy = m.y - cal.cx, r = Math.sqrt(dx * dx + dy * dy);
            if (Math.abs(dx) <= 12 && dy >= 4 && dy <= 13) { cal.goToday(); pulseAnim.restart(); return; }
            if (Math.abs(dy) <= 7 && Math.abs(dx + 19) <= 6) { cal.shift(-1); return; }
            if (Math.abs(dy) <= 7 && Math.abs(dx - 19) <= 6) { cal.shift(1); return; }
            if (r >= cal.rMonIn && r <= cal.rMonOut) { cal.viewMonth = cal.slotAt(m.x, m.y, 12); cal.selDay = Math.min(cal.selDay, cal.daysIn(cal.viewYear, cal.viewMonth)); return; }
            if (r >= cal.rDayIn && r <= cal.rDayLong) {
                const n = cal.daysIn(cal.viewYear, cal.viewMonth), d = cal.slotAt(m.x, m.y, n) + 1;
                if (r <= (cal.weekLong(d) ? cal.rDayLong : cal.rDayOut)) { cal.selDay = d; pulseAnim.restart(); }
            }
        }
        onWheel: (w) => cal.shift(w.angleDelta.y > 0 ? -1 : 1)
    }
}
