/*
    NeonCore Random Open/Close: every window opens and closes with a randomly
    picked animation. Window filtering follows KWin's own scale effect.
*/

"use strict";

const blacklist = [
    "ksmserver ksmserver",
    "ksmserver-logout-greeter ksmserver-logout-greeter",
    "ksplashqml ksplashqml",
    "spectacle spectacle",
    "spectacle org.kde.spectacle",
];

// Each style is a function returning the animation list; `d` is +1 for opening, -1 for closing.
// Opening animates *from* the values, closing animates *to* them.
const styles = {
    zoom: () => [
        { type: Effect.Scale, value: 0.6 },
        { type: Effect.Opacity, value: 0 },
    ],
    drop: () => [
        { type: Effect.Translation, value: { value1: 0, value2: -90 } },
        { type: Effect.Opacity, value: 0 },
    ],
    rise: () => [
        { type: Effect.Translation, value: { value1: 0, value2: 90 } },
        { type: Effect.Scale, value: 0.92 },
        { type: Effect.Opacity, value: 0 },
    ],
    slideLeft: () => [
        { type: Effect.Translation, value: { value1: -180, value2: 0 } },
        { type: Effect.Opacity, value: 0 },
    ],
    slideRight: () => [
        { type: Effect.Translation, value: { value1: 180, value2: 0 } },
        { type: Effect.Opacity, value: 0 },
    ],
    // old CRT monitor: a bright horizontal line that opens up vertically
    crt: () => [
        { type: Effect.Scale, value: { value1: 1.0, value2: 0.02 } },
        { type: Effect.Brightness, value: 2.6 },
        { type: Effect.Opacity, value: 0.2 },
    ],
    // energy flare that settles into the window
    materialize: () => [
        { type: Effect.Brightness, value: 3.0 },
        { type: Effect.Scale, value: 1.08 },
        { type: Effect.Opacity, value: 0 },
    ],
    spin: () => [
        { type: Effect.Rotation, value: -9 },
        { type: Effect.Scale, value: 0.75 },
        { type: Effect.Opacity, value: 0 },
    ],
};
const names = Object.keys(styles);

class NeonCoreRandomEffect {
    constructor() {
        effect.configChanged.connect(this.loadConfig.bind(this));
        effect.animationEnded.connect(this.cleanupForcedRoles.bind(this));
        effects.windowAdded.connect(this.slotWindowAdded.bind(this));
        effects.windowClosed.connect(this.slotWindowClosed.bind(this));
        effects.windowActivated.connect(this.slotWindowActivated.bind(this));
        this.loadConfig();
    }

    loadConfig() {
        const duration = effect.readConfig("Duration", 280) || 280;
        this.duration = animationTime(duration);
        this.focusFlash = effect.readConfig("FocusFlash", true);
    }

    static isAnimated(window) {
        if (window.windowClass == "plasmashell plasmashell"
                || window.windowClass == "plasmashell org.kde.plasmashell") {
            return window.hasDecoration;
        }
        if (blacklist.indexOf(window.windowClass) != -1) {
            return false;
        }
        // modal dialogs are animated by the Sheet effect
        if (window.modal) {
            return false;
        }
        if (window.hasDecoration) {
            return true;
        }
        if (window.popupWindow || window.lockScreen || window.outline || !window.managed) {
            return false;
        }
        return window.normalWindow || window.dialog;
    }

    static pick() {
        return names[Math.floor(Math.random() * names.length)];
    }

    setupForcedRoles(window) {
        window.setData(Effect.WindowForceBackgroundContrastRole, true);
        window.setData(Effect.WindowForceBlurRole, true);
    }

    cleanupForcedRoles(window) {
        window.setData(Effect.WindowForceBackgroundContrastRole, null);
        window.setData(Effect.WindowForceBlurRole, null);
    }

    build(style, opening) {
        return styles[style]().map(a => opening
            ? { type: a.type, from: a.value }
            : { type: a.type, to: a.value });
    }

    slotWindowAdded(window) {
        if (effects.hasActiveFullScreenEffect || !NeonCoreRandomEffect.isAnimated(window) || !window.visible) {
            return;
        }
        if (effect.isGrabbed(window, Effect.WindowAddedGrabRole)) {
            return;
        }
        const style = NeonCoreRandomEffect.pick();
        this.setupForcedRoles(window);
        window.neonInStart = Date.now();
        window.neonInAnimation = animate({
            window: window,
            curve: style == "zoom" ? QEasingCurve.OutBack : QEasingCurve.OutCubic,
            duration: style == "crt" ? this.duration * 1.3 : this.duration,
            animations: this.build(style, true),
        });
    }

    slotWindowClosed(window) {
        if (effects.hasActiveFullScreenEffect || !NeonCoreRandomEffect.isAnimated(window)) {
            return;
        }
        if (!window.visible || window.skipsCloseAnimation) {
            return;
        }
        if (effect.isGrabbed(window, Effect.WindowClosedGrabRole)) {
            return;
        }
        if (window.neonInAnimation) {
            cancel(window.neonInAnimation);
            delete window.neonInAnimation;
        }
        const style = NeonCoreRandomEffect.pick();
        this.setupForcedRoles(window);
        window.neonOutAnimation = animate({
            window: window,
            curve: QEasingCurve.InCubic,
            duration: style == "crt" ? this.duration * 1.3 : this.duration,
            animations: this.build(style, false),
        });
    }

    // brief cyan-white flash on focus
    slotWindowActivated(window) {
        if (!this.focusFlash || !window || effects.hasActiveFullScreenEffect) {
            return;
        }
        if (!NeonCoreRandomEffect.isAnimated(window) || window.neonInStart && Date.now() - window.neonInStart < this.duration * 1.4) {
            return;
        }
        animate({
            window: window,
            curve: QEasingCurve.OutQuad,
            duration: animationTime(220),
            animations: [{ type: Effect.Brightness, from: 1.35, to: 1.0 }],
        });
    }
}

new NeonCoreRandomEffect();
