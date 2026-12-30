// NeonCore frame geometry and painting, shared by the KDecoration plugin and the test renderer.
//
// Structure: a HUD panel with hard 45-degree chamfers (top
// corners, the main body's bottom-left corner and the foot's bottom-right corner), small glowing
// light plates that stand out of the left and right edges, detached outer bracket contours at
// three corners, and a title bar drawn as a banner: a hexagonal caption plate flanked by stepped
// bars and slanted dashes.
//
// The bottom edge is stepped. Left of the tab the window ends at the main bottom line; from the
// tab rightwards a "foot" drops lower. The foot is a tab bar: an application tab (raised, light
// cyan), a PIN tab (keep above), and the window buttons at its right end. Tab position and
// widths are fractions of the window width.
//
// The glow is painted by us along the real outline (KWin's DecorationShadow is always a
// rectangle and would glow across the empty space under the step), so the frame is drawn
// inset by a transparent glow margin, which also holds the outer brackets and light plates.
#pragma once

#include <QColor>
#include <QFont>
#include <QIcon>
#include <QImage>
#include <QPainterPath>
#include <QPolygonF>
#include <QRectF>
#include <QSizeF>
#include <QString>
#include <QVector>

class QPainter;

namespace NeonCore
{

struct Metrics {
    qreal titleHeight = 36;
    qreal side = 3;     // left/right border
    qreal bottom = 7;   // border under the content (room for the bottom-left chamfer)
    qreal foot = 40;    // how far the foot drops below the main bottom line
    qreal glow = 12;    // transparent margin that holds the glow, brackets and light plates
    qreal chamfer = 14;        // top corners and the foot's bottom-right corner
    qreal bottomChamfer = 9;   // main body bottom-left corner (must stay <= side + bottom)
    qreal plate = 4;           // how far the side light plates stand out of the edge
    qreal bracket = 6;         // offset of the detached outer bracket contours
    // tab placement, as fractions of the frame width
    qreal tabStart = 0.30;
    qreal appTabWidth = 0.20;
    qreal pinTabWidth = 0.10;
    qreal slant = 0.7;  // horizontal run per unit of foot height
    qreal buttonArea = 104;  // room at the foot's right end for the three buttons

    qreal margin(bool maximized) const { return maximized ? 0 : glow; }
};

struct Palette {
    QColor title{11, 15, 28, 240};
    QColor titleTop{18, 26, 48, 240};
    QColor foot{9, 13, 25, 245};
    QColor plate{6, 22, 34, 250};       // caption plate fill
    QColor edge{0, 229, 255};
    QColor edgeInactive{58, 84, 112};
    QColor appTab{120, 230, 255};      // raised light-cyan tab
    QColor appTabText{4, 18, 30};
    QColor pin{255, 43, 214};
    QColor accent{255, 43, 214};       // magenta lights
    QColor text{0, 229, 255};
    QColor textInactive{90, 110, 140};
};

struct Geometry {
    QRectF frame;          // visible frame (size minus the glow margin)
    QRectF content;        // where the client sits
    QPainterPath outline;  // outer shape of the visible frame
    QPolygonF foot;        // the dropped section
    QPolygonF appTab, pinTab;
    QRectF appTabText, pinTabText;
    QRectF buttons;        // where the button group goes (foot right end, or title bar when maximized)
    QVector<QPolygonF> plates;    // side light plates (outside the edge, in the margin)
    QVector<QPolygonF> brackets;  // detached outer contours (polylines)
    qreal mainBottom = 0;  // y of the main bottom line
    qreal tabX = 0;        // where the foot starts
    bool showPin = true;
};

Geometry geometry(const QSizeF &size, const Metrics &m, bool maximized, qreal buttonsWidth);

struct FrameState {
    bool active = true;
    bool maximized = false;
    bool keepAbove = false;
    int hovered = 0;  // 0 none, 1 app tab, 2 pin tab
    QString caption;  // document part of the caption (top bar)
    QString appName;  // shown on the app tab
    QIcon icon;
    qreal glowLevel = 1.0;  // flicker multiplier for the outline glow only
};

// Paints the frame chrome (title banner, edges, foot, tabs, glow, lights). Buttons are painted separately.
void paintFrame(QPainter *p, const QSizeF &size, const Metrics &m, const Palette &pal, const FrameState &st,
                const QFont &font, qreal buttonsWidth);

// "Projects : zsh — Konsole" -> {"Projects : zsh", "Konsole"}
std::pair<QString, QString> splitCaption(const QString &caption);

}
