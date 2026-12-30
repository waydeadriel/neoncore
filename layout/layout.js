// NeonCore Plasma layout. Run through the PlasmaShell scripting interface:
//   qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat layout.js)"
// install.sh substitutes the two placeholders below before running it.
//
// Result:
//   top panel    : launcher | global menu | HUD strip | desktop switcher | tray | show desktop (auto-hide)
//   bottom panel : NeonCore dock (dodges windows)
//   desktop      : plexus wallpaper, the full-screen command deck, four transparent system-monitor graphs

var HOME = "__HOME__";
var HIDE_DESKTOP_ICONS = __HIDE_ICONS__;

function cfg(widget, group, entries) {
    widget.currentConfigGroup = group;
    for (var key in entries) widget.writeConfig(key, entries[key]);
}

// ---------------------------------------------------------------- panels
panels().forEach(function (p) { p.remove(); });

var top = new Panel("org.kde.panel");
top.location = "top";
top.height = 34;
top.hiding = "autohide";
top.floating = false;

var launcher = top.addWidget("org.neoncore.launcher");
cfg(launcher, ["General"], { icon: HOME + "/.local/share/neoncore/logo/blackarc-512.png",
                             systemFavorites: "suspend,hibernate,reboot,shutdown" });
launcher.globalShortcut = "Alt+F1";
top.addWidget("org.kde.plasma.appmenu");
top.addWidget("org.neoncore.topbar");
top.addWidget("org.neoncore.pager");
top.addWidget("org.kde.plasma.marginsseparator");
top.addWidget("org.kde.plasma.systemtray");
top.addWidget("org.kde.plasma.marginsseparator");
var showDesktop = top.addWidget("org.kde.plasma.showdesktop");
cfg(showDesktop, ["General"], { icon: HOME + "/.local/share/neoncore/icons/hud-showdesktop.svg" });

var bottom = new Panel("org.kde.panel");
bottom.location = "bottom";
bottom.height = 92;
bottom.hiding = "dodgewindows";
bottom.floating = false;
bottom.lengthMode = "fit";
var dock = bottom.addWidget("org.neoncore.dock");
cfg(dock, ["General"], { launchers: "preferred://filemanager,preferred://browser,applications:org.kde.konsole.desktop,applications:systemsettings.desktop" });

// ---------------------------------------------------------------- desktops
var monitors = [
    { plugin: "org.kde.plasma.systemmonitor.cpu", title: "CPU", rate: 0,
      sensors: '["cpu/all/usage","cpu/all/system","cpu/all/wait","cpu/loadaverages/loadaverage1"]', total: '["cpu/all/usage"]',
      colors: { "cpu/all/usage": "79,180,255", "cpu/all/system": "242,193,78", "cpu/all/user": "191,232,255", "cpu/all/wait": "255,74,74", "cpu/loadaverages/loadaverage1": "169,139,255" },
      labels: { "cpu/all/usage": "Total", "cpu/all/system": "System", "cpu/all/wait": "Wait", "cpu/loadaverages/loadaverage1": "Load" } },
    { plugin: "org.kde.plasma.systemmonitor.net", title: "NET", rate: 1000,
      sensors: '["network/all/download","network/all/upload"]', total: null,
      colors: { "network/all/download": "79,180,255", "network/all/upload": "242,193,78" },
      labels: { "network/all/download": "Down", "network/all/upload": "Up" } },
    { plugin: "org.kde.plasma.systemmonitor.memory", title: "RAM", rate: 1000,
      sensors: '["memory/physical/used","memory/physical/cache","memory/physical/buffer","memory/physical/application"]', total: '["memory/physical/usedPercent"]',
      colors: { "memory/physical/used": "79,180,255", "memory/physical/cache": "169,139,255", "memory/physical/buffer": "191,232,255",
                "memory/physical/application": "242,193,78", "memory/physical/total": "31,95,168" },
      labels: { "memory/physical/used": "Used", "memory/physical/cache": "Cache", "memory/physical/buffer": "Buffer", "memory/physical/application": "Application" } },
    { plugin: "org.kde.plasma.systemmonitor.diskactivity", title: "SSD", rate: 1000,
      sensors: '["disk/all/write","disk/all/read"]', total: null,
      colors: { "disk/all/write": "79,180,255", "disk/all/read": "242,193,78" },
      labels: { "disk/all/write": "Write", "disk/all/read": "Read" } }
];

desktops().forEach(function (d) {
    d.wallpaperPlugin = "org.neoncore.plexus";
    d.currentConfigGroup = ["Wallpaper", "org.neoncore.plexus", "General"];
    d.writeConfig("Nodes", 220);
    d.writeConfig("Speed", 100);
    if (HIDE_DESKTOP_ICONS) {
        d.currentConfigGroup = ["General"];
        d.writeConfig("url", "file://" + HOME + "/.local/share/neoncore/empty-desktop");
    }
    if (d.screen !== 0) return;
    d.widgets().forEach(function (w) { w.remove(); });

    // geometry is finalised by fixup.py (Plasma ignores positions set from scripts)
    d.addWidget("org.neoncore.deck", 0, 0, 1280, 720);
    monitors.forEach(function (m) {
        var w = d.addWidget(m.plugin, 0, 0, 192, 240);
        cfg(w, [], { UserBackgroundHints: "NoBackground", CurrentPreset: "org.kde.plasma.systemmonitor" });
        cfg(w, ["Appearance"], { chartFace: "org.kde.ksysguard.linechart", title: m.title, updateRateLimit: m.rate });
        cfg(w, ["Sensors"], m.total ? { highPrioritySensorIds: m.sensors, totalSensors: m.total, lowPrioritySensorIds: "[]" }
                                    : { highPrioritySensorIds: m.sensors });
        cfg(w, ["SensorColors"], m.colors);
        cfg(w, ["SensorLabels"], m.labels);
        cfg(w, ["org.kde.ksysguard.linechart", "General"], { historyAmount: 40, lineChartSmooth: false });
    });
});
