/*
    NeonCore Random Desktop Switch: every virtual desktop switch plays a randomly picked
    transition (never the same one twice in a row):

      cascade   windows peel away one by one, the new ones drop in one by one
      slide     the whole desktop slides a screen-width across
      crossfade old windows dissolve while the new ones fade up
      tumble    windows fall off-screen spinning, the new ones fall in from above
      page      windows fold shut toward their leading edge like a turning page, the new ones unfold
      rotate    windows spin away shrinking, the new ones spin in
      cube      2.5D cube turn: windows squash toward the screen edge and darken as the face turns away

    Direction follows the switch: a later desktop moves things left, an earlier one right.
    Scripted effects have no 3D perspective, so cube and page are built from horizontal squash +
    shading. Translation and Scale share one easing curve, so a scale anchored on an edge stays put.
*/
"use strict";

const ALL = ["cascade", "slide", "crossfade", "tumble", "page", "rotate", "cube"];
const T = (x, y) => ({ value1: x, value2: y });

// Each style: stagger (cascade one window after another?), overlap (fraction of the outgoing
// animation after which incoming starts), curves, duration multiplier, and out/in builders that
// return {animation list}. ctx = { dir, W, H, i, n }.
const STYLES = {
    cascade: {
        stagger: true, overlap: 0.45, out: QEasingCurve.InCubic, in: QEasingCurve.OutCubic, mul: 1.0,
        leave: (w, c) => [
            { type: Effect.Translation, from: T(0, 0), to: T(-c.dir * 140, 70) },
            { type: Effect.Scale, from: 1.0, to: 0.86 },
            { type: Effect.Opacity, from: 1.0, to: 0.0 },
        ],
        enter: (w, c) => [
            { type: Effect.Translation, from: T(c.dir * 140, -70), to: T(0, 0) },
            { type: Effect.Scale, from: 0.86, to: 1.0 },
            { type: Effect.Opacity, from: 0.0, to: 1.0 },
        ],
    },
    slide: {
        stagger: false, overlap: 0, out: QEasingCurve.InOutCubic, in: QEasingCurve.InOutCubic, mul: 1.25,
        leave: (w, c) => [{ type: Effect.Translation, from: T(0, 0), to: T(-c.dir * c.W, 0) }],
        enter: (w, c) => [{ type: Effect.Translation, from: T(c.dir * c.W, 0), to: T(0, 0) }],
    },
    crossfade: {
        stagger: false, overlap: 0, out: QEasingCurve.InOutQuad, in: QEasingCurve.InOutQuad, mul: 1.1,
        leave: () => [
            { type: Effect.Opacity, from: 1.0, to: 0.0 },
            { type: Effect.Scale, from: 1.0, to: 1.03 },
        ],
        enter: () => [
            { type: Effect.Opacity, from: 0.0, to: 1.0 },
            { type: Effect.Scale, from: 0.97, to: 1.0 },
        ],
    },
    tumble: {
        stagger: true, overlap: 0.5, out: QEasingCurve.InQuad, in: QEasingCurve.OutBack, mul: 1.35,
        leave: (w, c) => {
            const spin = (c.i % 2 ? 1 : -1) * (18 + 14 * Math.random());
            return [
                { type: Effect.Translation, from: T(0, 0), to: T(-c.dir * 60, c.H * 0.75) },
                { type: Effect.Rotation, from: 0, to: spin },
                { type: Effect.Opacity, from: 1.0, to: 0.0 },
            ];
        },
        enter: (w, c) => [
            { type: Effect.Translation, from: T(c.dir * 40, -c.H * 0.6), to: T(0, 0) },
            { type: Effect.Rotation, from: (c.i % 2 ? -1 : 1) * 10, to: 0 },
            { type: Effect.Opacity, from: 0.0, to: 1.0 },
        ],
    },
    page: {
        stagger: true, overlap: 0.6, out: QEasingCurve.InQuad, in: QEasingCurve.OutQuad, mul: 1.2,
        // fold the window shut onto its leading edge: squash x and shift so that edge stays fixed
        leave: (w, c) => {
            const s = 0.04, shift = -c.dir * (w.width / 2) * (1 - s);
            return [
                { type: Effect.Scale, from: T(1, 1), to: T(s, 0.96) },
                { type: Effect.Translation, from: T(0, 0), to: T(shift, 0) },
                { type: Effect.Brightness, from: 1.0, to: 0.35 },
                { type: Effect.Opacity, from: 1.0, to: 0.6 },
            ];
        },
        // the next page unfolds from the opposite edge
        enter: (w, c) => {
            const s = 0.04, shift = c.dir * (w.width / 2) * (1 - s);
            return [
                { type: Effect.Scale, from: T(s, 0.96), to: T(1, 1) },
                { type: Effect.Translation, from: T(shift, 0), to: T(0, 0) },
                { type: Effect.Brightness, from: 0.35, to: 1.0 },
                { type: Effect.Opacity, from: 0.6, to: 1.0 },
            ];
        },
    },
    rotate: {
        stagger: false, overlap: 0.35, out: QEasingCurve.InCubic, in: QEasingCurve.OutCubic, mul: 1.15,
        leave: (w, c) => [
            { type: Effect.Rotation, from: 0, to: c.dir * 90 },
            { type: Effect.Scale, from: 1.0, to: 0.45 },
            { type: Effect.Opacity, from: 1.0, to: 0.0 },
        ],
        enter: (w, c) => [
            { type: Effect.Rotation, from: -c.dir * 90, to: 0 },
            { type: Effect.Scale, from: 0.45, to: 1.0 },
            { type: Effect.Opacity, from: 0.0, to: 1.0 },
        ],
    },
    cube: {
        stagger: false, overlap: 0, out: QEasingCurve.InOutSine, in: QEasingCurve.InOutSine, mul: 1.45,
        // each window moves to the cube's edge (scaled toward it, like a face turning away)
        leave: (w, c) => {
            const edge = c.dir > 0 ? 0 : c.W;                // the edge the old face turns toward
            const cx = w.x + w.width / 2;
            const s = 0.08;
            return [
                { type: Effect.Scale, from: T(1, 1), to: T(s, 0.88) },
                { type: Effect.Translation, from: T(0, 0), to: T((edge - cx) * (1 - s), 0) },
                { type: Effect.Brightness, from: 1.0, to: 0.25 },
            ];
        },
        enter: (w, c) => {
            const edge = c.dir > 0 ? c.W : 0;                // the new face comes round from the other side
            const cx = w.x + w.width / 2;
            const s = 0.08;
            return [
                { type: Effect.Scale, from: T(s, 0.88), to: T(1, 1) },
                { type: Effect.Translation, from: T((edge - cx) * (1 - s), 0), to: T(0, 0) },
                { type: Effect.Brightness, from: 0.25, to: 1.0 },
            ];
        },
    },
};

class NeonCoreDesktopSwitch {
    constructor() {
        effect.configChanged.connect(this.loadConfig.bind(this));
        effect.isActiveFullScreenEffectChanged.connect(this.fullScreenChanged.bind(this));
        effects.desktopChanged.connect(this.desktopChanged.bind(this));
        this.last = "";
        this.loadConfig();
    }

    loadConfig() {
        this.duration = animationTime(effect.readConfig("Duration", 340) || 340);
        this.stagger = animationTime(effect.readConfig("Stagger", 70) || 70);
        const raw = String(effect.readConfig("Styles", ALL.join(",")) || "");
        this.pool = raw.split(",").map(s => s.trim()).filter(s => STYLES[s]);
        if (!this.pool.length) {
            this.pool = ALL.slice();
        }
    }

    pick() {
        let choices = this.pool.filter(s => s != this.last);
        if (!choices.length) {
            choices = this.pool;
        }
        this.last = choices[Math.floor(Math.random() * choices.length)];
        return this.last;
    }

    static index(desktop) {
        const all = effects.desktops;
        for (let i = 0; i < all.length; ++i) {
            if (all[i] == desktop) {
                return i;
            }
        }
        return 0;
    }

    static screen() {
        const g = effects.virtualScreenGeometry || effects.virtualScreenSize;
        return { W: (g && g.width) || 1920, H: (g && g.height) || 1080 };
    }

    stop(w) {
        for (const key of ["switchIn", "switchOut"]) {
            if (w[key]) {
                cancel(w[key]);
                delete w[key];
            }
        }
    }

    desktopChanged(oldDesktop, newDesktop, movingWindow) {
        if (effects.hasActiveFullScreenEffect && !effect.isActiveFullScreenEffect) {
            return;
        }
        const dir = NeonCoreDesktopSwitch.index(newDesktop) >= NeonCoreDesktopSwitch.index(oldDesktop) ? 1 : -1;
        const outgoing = [], incoming = [];
        for (const w of effects.stackingOrder) {  // bottom to top
            if (w == movingWindow || w.minimized || !w.isOnActivity(effects.currentActivity)) {
                continue;
            }
            if (!(w.normalWindow || w.dialog) || w.desktopWindow || w.dock) {
                continue;
            }
            const onOld = w.isOnDesktop(oldDesktop), onNew = w.isOnDesktop(newDesktop);
            if (onOld != onNew) {
                (onOld ? outgoing : incoming).push(w);
            }
        }
        if (!outgoing.length && !incoming.length) {
            return;
        }
        outgoing.reverse();  // topmost leaves first

        const style = STYLES[this.pick()];
        const scr = NeonCoreDesktopSwitch.screen();
        const dur = Math.round(this.duration * style.mul);
        // a long stack must not drag on: squeeze the stagger to fit
        const step = (n) => style.stagger && n > 1 ? Math.min(this.stagger, (this.stagger * 4) / (n - 1)) : 0;
        const so = step(outgoing.length), si = step(incoming.length);

        outgoing.forEach((w, i) => {
            this.stop(w);
            w.switchOut = animate({
                window: w, duration: dur, delay: Math.round(i * so), curve: style.out,
                fullScreen: true, keepAlive: false,
                animations: style.leave(w, { dir, W: scr.W, H: scr.H, i, n: outgoing.length }),
            });
        });
        const base = outgoing.length ? Math.round(so * (outgoing.length - 1) + dur * style.overlap) : 0;
        incoming.forEach((w, i) => {
            this.stop(w);
            w.switchIn = animate({
                window: w, duration: dur, delay: Math.round(base + i * si), curve: style.in,
                fullScreen: true, keepAlive: false,
                animations: style.enter(w, { dir, W: scr.W, H: scr.H, i, n: incoming.length }),
            });
        });
    }

    fullScreenChanged() {
        const on = effect.isActiveFullScreenEffect;
        for (const w of effects.stackingOrder) {
            w.setData(Effect.WindowForceBlurRole, on);
            w.setData(Effect.WindowForceBackgroundContrastRole, on);
        }
    }
}

new NeonCoreDesktopSwitch();
