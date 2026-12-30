#include "frame.h"

#include <QFontMetricsF>
#include <QLinearGradient>
#include <QPainter>
#include <QPen>

#include <algorithm>
#include <cmath>

namespace NeonCore
{

static constexpr qreal Tan22 = 0.41421356;  // offset of a 45-degree chamfer's corner per unit of outward offset

static QPolygonF slantedCell(qreal x, qreal width, qreal top, qreal bottom, qreal s)
{
    return QPolygonF{QPointF(x, top), QPointF(x + width, top), QPointF(x + width + s, bottom), QPointF(x + s, bottom)};
}

Geometry geometry(const QSizeF &size, const Metrics &m, bool maximized, qreal buttonsWidth)
{
    Geometry g;
    const qreal gm = m.margin(maximized);
    g.frame = QRectF(gm, gm, size.width() - 2 * gm, size.height() - 2 * gm);
    const qreal x0 = g.frame.left(), y0 = g.frame.top(), x1 = g.frame.right(), y1 = g.frame.bottom();
    const qreal w = g.frame.width();

    if (maximized) {
        g.mainBottom = y1;
        g.content = QRectF(x0, y0 + m.titleHeight, w, y1 - y0 - m.titleHeight);
        g.outline.addRect(g.frame);
        g.buttons = QRectF(x1 - 10 - buttonsWidth, y0, buttonsWidth, m.titleHeight);
        g.showPin = false;
        return g;
    }

    const qreal mb = y1 - m.foot;
    const qreal s = m.foot * m.slant;
    const qreal xa = std::round(x0 + w * m.tabStart);
    const qreal aw = std::round(w * m.appTabWidth);
    const qreal pw = std::round(w * m.pinTabWidth);
    const qreal c = m.chamfer, cb = m.bottomChamfer, cf = m.chamfer;
    g.mainBottom = mb;
    g.tabX = xa;
    g.content = QRectF(x0 + m.side, y0 + m.titleHeight, w - 2 * m.side, mb - m.bottom - y0 - m.titleHeight);

    QPolygonF shape;
    shape << QPointF(x0, y0 + c) << QPointF(x0 + c, y0) << QPointF(x1 - c, y0) << QPointF(x1, y0 + c) << QPointF(x1, y1 - cf)
          << QPointF(x1 - cf, y1) << QPointF(xa + s, y1) << QPointF(xa, mb) << QPointF(x0 + cb, mb) << QPointF(x0, mb - cb);
    g.outline.addPolygon(shape);
    g.outline.closeSubpath();
    g.foot << QPointF(xa, mb) << QPointF(x1, mb) << QPointF(x1, y1 - cf) << QPointF(x1 - cf, y1) << QPointF(xa + s, y1);

    // light plates standing out of the side edges: upper left, lower right
    const qreal bodyTop = y0 + m.titleHeight, bodyBottom = mb - m.bottom, bh = bodyBottom - bodyTop;
    if (bh > 120) {
        const qreal len = std::clamp(bh * 0.2, 36.0, 120.0), b = m.plate;
        const qreal ly = bodyTop + bh * 0.14, ry = bodyTop + bh * 0.58;
        g.plates << QPolygonF{QPointF(x0, ly), QPointF(x0 - b, ly + b), QPointF(x0 - b, ly + len - b), QPointF(x0, ly + len)};
        g.plates << QPolygonF{QPointF(x1, ry), QPointF(x1 + b, ry + b), QPointF(x1 + b, ry + len - b), QPointF(x1, ry + len)};
    }

    // detached outer brackets following the chamfers: top-right, main bottom-left, foot bottom-right
    const qreal d = m.bracket;
    const qreal run = std::min(w * 0.2, 150.0), drop = std::clamp((y1 - y0) * 0.14, 24.0, 90.0);
    g.brackets << QPolygonF{QPointF(x1 - c - run, y0 - d), QPointF(x1 - c + d * Tan22, y0 - d), QPointF(x1 + d, y0 + c - d * Tan22),
                            QPointF(x1 + d, y0 + c + drop)};
    const qreal blRun = std::min(run, xa - x0 - cb - 24);
    if (blRun > 12) {
        g.brackets << QPolygonF{QPointF(x0 - d, mb - cb - drop), QPointF(x0 - d, mb - cb + d * Tan22), QPointF(x0 + cb - d * Tan22, mb + d),
                                QPointF(x0 + cb + blRun, mb + d)};
    }
    g.brackets << QPolygonF{QPointF(x1 + d, y1 - cf - std::min(drop, m.foot + 10)), QPointF(x1 + d, y1 - cf + d * Tan22),
                            QPointF(x1 - cf + d * Tan22, y1 + d), QPointF(std::max(x1 - cf - run, xa + s + 20), y1 + d)};

    g.appTab = slantedCell(xa, aw, mb, y1, s);
    g.appTabText = QRectF(xa + s * 0.5 + 6, mb, aw - 12, m.foot);
    // the PIN tab only fits when there is room left of the buttons
    const qreal pinEnd = xa + aw + pw + s;
    g.showPin = pinEnd < x1 - buttonsWidth - 16;
    if (g.showPin) {
        g.pinTab = slantedCell(xa + aw, pw, mb, y1, s);
        g.pinTabText = QRectF(xa + aw + s * 0.5 + 4, mb, pw - 8, m.foot);
    }
    g.buttons = QRectF(x1 - cf - 8 - buttonsWidth, mb, buttonsWidth, m.foot);
    return g;
}

static void stroke(QPainter *p, const QPainterPath &path, const QColor &c, qreal width)
{
    p->setBrush(Qt::NoBrush);
    p->setPen(QPen(c, width, Qt::SolidLine, Qt::SquareCap, Qt::MiterJoin));
    p->drawPath(path);
}

static QPainterPath polyPath(const QPolygonF &poly, bool closed = true)
{
    QPainterPath path;
    if (closed) {
        path.addPolygon(poly);
        path.closeSubpath();
    } else if (!poly.isEmpty()) {
        path.moveTo(poly.first());
        for (int i = 1; i < poly.size(); ++i) {
            path.lineTo(poly[i]);
        }
    }
    return path;
}

static QColor alpha(QColor c, int a)
{
    c.setAlpha(a);
    return c;
}

// soft glow: a few wide faint strokes under the shape
static void glowPath(QPainter *p, const QPainterPath &path, const QColor &c, qreal radius, qreal strength)
{
    for (const auto &[width, a] : {std::pair{radius * 2.0, 14}, std::pair{radius * 1.3, 28}, std::pair{radius * 0.7, 55}}) {
        p->setBrush(Qt::NoBrush);
        p->setPen(QPen(alpha(c, int(a * strength)), width, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
        p->drawPath(path);
    }
}

// elongated hexagon: pointed left/right ends at 45 degrees
static QPolygonF hexPlate(qreal cx, qreal cy, qreal w, qreal h)
{
    const qreal hw = w / 2, hh = h / 2;
    return QPolygonF{QPointF(cx - hw, cy), QPointF(cx - hw + hh, cy - hh), QPointF(cx + hw - hh, cy - hh),
                     QPointF(cx + hw, cy), QPointF(cx + hw - hh, cy + hh), QPointF(cx - hw + hh, cy + hh)};
}

std::pair<QString, QString> splitCaption(const QString &caption)
{
    for (const QString &sep : {QStringLiteral(" — "), QStringLiteral(" – "), QStringLiteral(" - ")}) {
        const int i = caption.lastIndexOf(sep);
        if (i > 0) {
            return {caption.left(i).trimmed(), caption.mid(i + sep.size()).trimmed()};
        }
    }
    return {caption, QString()};
}

// Title bar as a HUD banner: a hexagonal caption plate with stepped bars and dashes either side.
static void paintBanner(QPainter *p, const Geometry &g, const Metrics &m, const Palette &pal, const FrameState &st,
                        const QFont &font, qreal buttonsWidth)
{
    const QRectF f = g.frame;
    const QColor edge = st.active ? pal.edge : pal.edgeInactive;
    const QColor accent = st.active ? pal.accent : pal.edgeInactive;
    const qreal strength = st.active ? 1.0 : 0.35;
    const qreal cy = f.top() + m.titleHeight / 2 + (st.maximized ? 0 : 1);
    const qreal ph = m.titleHeight - 9, pd = ph / 2, pad = 14;
    const qreal leftLimit = f.left() + (st.maximized ? 10 : m.chamfer + 8);
    const qreal rightLimit = st.maximized ? g.buttons.left() - 12 : f.right() - m.chamfer - 8;
    (void)buttonsWidth;
    const qreal cx = f.center().x();
    const qreal half = std::min(cx - leftLimit, rightLimit - cx);
    if (half < 40) {
        return;
    }

    QFont capFont = font;
    capFont.setLetterSpacing(QFont::AbsoluteSpacing, 1.2);
    const QFontMetricsF fm(capFont);
    const qreal textW = st.caption.isEmpty() ? 40 : fm.horizontalAdvance(st.caption);
    const qreal plateW = std::max(std::min(textW + 2 * pad + 2 * pd, 2 * half - 48), std::min(96.0, 2 * half));
    const qreal xl = cx - plateW / 2, xr = cx + plateW / 2;

    // flanks, mirrored: X(u) walks outward from the plate's point
    for (const int sd : {-1, 1}) {
        const qreal xp = sd < 0 ? xl : xr;
        const qreal R = sd < 0 ? xp - leftLimit : rightLimit - xp;
        if (R < 24) {
            continue;
        }
        auto X = [&](qreal u) { return xp + sd * u; };
        const qreal tuck = pd * 0.7;
        const bool dashes = R >= 70;
        const qreal uA = dashes ? std::min(R * 0.72, R - 38) : R * 0.85;
        const qreal uB = R * 0.42;
        QPainterPath bands;
        bands.addPolygon(QPolygonF{QPointF(X(-tuck), cy - 10.5), QPointF(X(uA - 7), cy - 10.5), QPointF(X(uA), cy - 3.5), QPointF(X(-tuck), cy - 3.5)});
        bands.closeSubpath();
        bands.addPolygon(QPolygonF{QPointF(X(-tuck), cy + 3), QPointF(X(uB), cy + 3), QPointF(X(uB - 5), cy + 8), QPointF(X(-tuck), cy + 8)});
        bands.closeSubpath();
        glowPath(p, bands, edge, 6, strength * 0.8);
        p->fillPath(bands, alpha(edge, st.active ? 210 : 150));

        // circuit traces
        p->setBrush(Qt::NoBrush);
        p->setPen(QPen(alpha(edge, st.active ? 150 : 90), 1.0, Qt::SolidLine, Qt::FlatCap, Qt::MiterJoin));
        const qreal k1 = std::min(R * 0.62, R - 10);
        p->drawPolyline(QPolygonF{QPointF(X(uB + 2), cy + 5.5), QPointF(X(k1), cy + 5.5), QPointF(X(k1 + 4), cy + 1.5), QPointF(X(R - 2), cy + 1.5)});
        const qreal k2 = R * 0.34;
        p->drawPolyline(QPolygonF{QPointF(X(pd * 0.6), cy - 13.5), QPointF(X(k2), cy - 13.5), QPointF(X(k2 + 3), cy - 16.5), QPointF(X(std::min(R * 0.6, R - 6)), cy - 16.5)});

        if (dashes) {
            QPainterPath dp;
            for (int i = 0; i < 3; ++i) {
                const qreal u = uA + 6 + i * 10;
                dp.addPolygon(QPolygonF{QPointF(X(u), cy - 10.5), QPointF(X(u + 4), cy - 10.5), QPointF(X(u + 11), cy - 3.5), QPointF(X(u + 7), cy - 3.5)});
                dp.closeSubpath();
            }
            glowPath(p, dp, accent, 5, strength);
            p->fillPath(dp, accent);
        }
    }

    // the caption plate: bright rim, dark glass, thin inner line
    const QPolygonF outer = hexPlate(cx, cy, plateW, ph);
    glowPath(p, polyPath(outer), edge, 7, strength);
    p->fillPath(polyPath(outer), alpha(edge, st.active ? 235 : 160));
    p->fillPath(polyPath(hexPlate(cx, cy, plateW - 2 * 2.2 * 1.414, ph - 2 * 2.2)), pal.plate);
    stroke(p, polyPath(hexPlate(cx, cy, plateW - 2 * 4.6 * 1.414, ph - 2 * 4.6)), alpha(edge, st.active ? 120 : 70), 1.0);

    if (!st.caption.isEmpty()) {
        const QRectF area(xl + pd + 6, cy - ph / 2, plateW - 2 * pd - 12, ph);
        p->setFont(capFont);
        p->setPen(st.active ? pal.text : pal.textInactive);
        p->drawText(area, Qt::AlignCenter, fm.elidedText(st.caption, Qt::ElideRight, area.width()));
    }
}

void paintFrame(QPainter *p, const QSizeF &size, const Metrics &m, const Palette &pal, const FrameState &st,
                const QFont &font, qreal buttonsWidth)
{
    const Geometry g = geometry(size, m, st.maximized, buttonsWidth);
    const QColor edge = st.active ? pal.edge : pal.edgeInactive;
    const QColor accent = st.active ? pal.accent : pal.edgeInactive;
    const qreal strength = st.active ? 1.0 : 0.35;
    const QRectF f = g.frame;
    p->save();
    p->setRenderHint(QPainter::Antialiasing, true);

    // glow along the real outline: wide faint strokes, outer half lands in the transparent margin
    if (!st.maximized && m.glow > 0) {
        for (const auto &[width, a] : {std::pair{m.glow * 1.6, 14}, std::pair{m.glow * 1.1, 28}, std::pair{m.glow * 0.6, 55}}) {
            stroke(p, g.outline, alpha(edge, int(a * strength * st.glowLevel)), width);
        }
    }

    // chrome: everything inside the outline except the client area
    QPainterPath contentPath;
    contentPath.addRect(g.content);
    p->fillPath(g.outline.subtracted(contentPath), pal.title);
    {
        QLinearGradient tg(0, f.top(), 0, f.top() + m.titleHeight);
        tg.setColorAt(0, pal.titleTop);
        tg.setColorAt(1, pal.title);
        QPainterPath titleArea;
        titleArea.addRect(QRectF(f.left(), f.top(), f.width(), m.titleHeight));
        p->fillPath(titleArea.intersected(g.outline), tg);
    }

    if (!st.maximized) {
        p->fillPath(polyPath(g.foot), pal.foot);

        // application tab: raised light cyan with dark text
        p->fillPath(polyPath(g.appTab), alpha(pal.appTab, st.active ? (st.hovered == 1 ? 255 : 215) : 70));
        stroke(p, polyPath(g.appTab), edge, 1.2);
        QRectF tr = g.appTabText;
        const qreal iconSize = std::min<qreal>(20, m.foot - 14);
        if (!st.icon.isNull()) {
            st.icon.paint(p, QRectF(tr.left(), tr.center().y() - iconSize / 2, iconSize, iconSize).toRect());
            tr.setLeft(tr.left() + iconSize + 6);
        }
        QFont tabFont = font;
        tabFont.setBold(true);
        tabFont.setCapitalization(QFont::AllUppercase);
        tabFont.setLetterSpacing(QFont::AbsoluteSpacing, 1.5);
        p->setFont(tabFont);
        QFontMetricsF tfm(tabFont);
        p->setPen(st.active ? pal.appTabText : pal.textInactive);
        p->drawText(tr, Qt::AlignVCenter | Qt::AlignLeft, tfm.elidedText(st.appName.isEmpty() ? QStringLiteral("APP") : st.appName, Qt::ElideRight, tr.width()));

        // PIN tab: keep-above toggle, magenta when on
        if (g.showPin) {
            QColor pin = st.keepAbove ? pal.pin : QColor(0, 0, 0, 0);
            if (st.keepAbove) {
                pin.setAlpha(st.hovered == 2 ? 255 : 200);
            } else if (st.hovered == 2) {
                pin = alpha(edge, 60);
            }
            p->fillPath(polyPath(g.pinTab), pin);
            stroke(p, polyPath(g.pinTab), st.keepAbove ? pal.pin : edge, 1.2);
            p->setPen(st.keepAbove ? QColor(255, 255, 255) : (st.active ? pal.text : pal.textInactive));
            p->drawText(g.pinTabText, Qt::AlignCenter, tfm.elidedText(QStringLiteral("PIN"), Qt::ElideRight, g.pinTabText.width()));
        }

        // status strip along the main bottom border: a faint trace with a magenta light at its start
        const qreal sy = g.mainBottom - m.bottom / 2;
        const qreal sx0 = f.left() + m.bottomChamfer + 10, sx1 = g.tabX - 14;
        if (sx1 - sx0 > 60) {
            p->setPen(QPen(alpha(edge, st.active ? 90 : 50), 1.0));
            p->drawLine(QPointF(sx0 + 44, sy), QPointF(sx1, sy));
            QPainterPath led;
            led.addPolygon(QPolygonF{QPointF(sx0, sy - 1.5), QPointF(sx0 + 34, sy - 1.5), QPointF(sx0 + 36, sy + 1.5), QPointF(sx0 + 2, sy + 1.5)});
            led.closeSubpath();
            glowPath(p, led, accent, 5, strength);
            p->fillPath(led, accent);
        }
    }

    // separator under the title
    p->setPen(QPen(alpha(edge, st.active ? 90 : 50), 1));
    p->drawLine(QPointF(f.left() + m.side, f.top() + m.titleHeight - 0.5), QPointF(f.right() - m.side, f.top() + m.titleHeight - 0.5));

    if (!st.maximized) {
        // crisp outline on top of the glow
        stroke(p, g.outline, edge, 1.6);

        // side light plates
        for (const QPolygonF &pl : g.plates) {
            glowPath(p, polyPath(pl), edge, 7, strength);
            p->fillPath(polyPath(pl), alpha(edge, st.active ? 235 : 140));
        }

        // detached outer brackets, and a magenta hatch where the top-right bracket starts
        for (const QPolygonF &br : g.brackets) {
            const QPainterPath bp = polyPath(br, false);
            glowPath(p, bp, edge, 4, strength * 0.8);
            p->setBrush(Qt::NoBrush);
            p->setPen(QPen(alpha(edge, st.active ? 220 : 130), 1.4, Qt::SolidLine, Qt::FlatCap, Qt::MiterJoin));
            p->drawPath(bp);
        }
        if (!g.brackets.isEmpty()) {
            const QPointF a = g.brackets.first().first();
            QPainterPath hatch;
            for (int i = 0; i < 4; ++i) {
                const qreal x = a.x() - 8 - i * 9;
                hatch.addPolygon(QPolygonF{QPointF(x, a.y() - 2.5), QPointF(x + 4, a.y() - 2.5), QPointF(x + 1, a.y() + 2.5), QPointF(x - 3, a.y() + 2.5)});
                hatch.closeSubpath();
            }
            glowPath(p, hatch, accent, 4, strength);
            p->fillPath(hatch, accent);
        }

        // light bar sitting on the top edge, above the caption plate
        const qreal lw = std::clamp(f.width() * 0.14, 50.0, 180.0), cx = f.center().x(), ty = f.top();
        QPainterPath bar;
        bar.addPolygon(QPolygonF{QPointF(cx - lw / 2, ty), QPointF(cx - lw / 2 + 4, ty - 4), QPointF(cx + lw / 2 - 4, ty - 4), QPointF(cx + lw / 2, ty)});
        bar.closeSubpath();
        glowPath(p, bar, edge, 6, strength);
        p->fillPath(bar, edge);
    }

    paintBanner(p, g, m, pal, st, font, buttonsWidth);
    p->restore();
}

}
