#include "button.h"
#include "decoration.h"

#include <KDecoration3/DecoratedWindow>

#include <QPainter>
#include <QPainterPath>

#include <cmath>

namespace NeonCore
{

using Type = KDecoration3::DecorationButtonType;

Button::Button(Type type, KDecoration3::Decoration *decoration, QObject *parent)
    : KDecoration3::DecorationButton(type, decoration, parent)
{
    setGeometry(QRectF(0, 0, Size, Size));
    connect(this, &DecorationButton::hoveredChanged, this, [this] { update(); });
    connect(this, &DecorationButton::pressedChanged, this, [this] { update(); });
    connect(this, &DecorationButton::checkedChanged, this, [this] { update(); });
}

KDecoration3::DecorationButton *Button::create(Type type, KDecoration3::Decoration *decoration, QObject *parent)
{
    switch (type) {
    case Type::Close:
    case Type::Maximize:
    case Type::Minimize:
    case Type::OnAllDesktops:
    case Type::KeepAbove:
    case Type::KeepBelow:
    case Type::Shade:
    case Type::Menu:
    case Type::ContextHelp:
        return new Button(type, decoration, parent);
    default:
        return nullptr;
    }
}

static QPainterPath hexagon(const QRectF &r)
{
    const QPointF c = r.center();
    const qreal rad = r.width() / 2;
    QPainterPath path;
    for (int i = 0; i < 6; ++i) {
        const qreal a = M_PI / 3 * i;
        const QPointF pt(c.x() + rad * std::cos(a), c.y() + rad * std::sin(a));
        i == 0 ? path.moveTo(pt) : path.lineTo(pt);
    }
    path.closeSubpath();
    return path;
}

void Button::paint(QPainter *painter, const QRectF &repaintArea)
{
    Q_UNUSED(repaintArea)
    if (!isVisible()) {
        return;
    }
    auto *deco = qobject_cast<Decoration *>(decoration());
    if (!deco) {
        return;
    }
    const Palette &pal = deco->palette();
    const bool active = deco->window()->isActive();
    const QRectF r = geometry();

    painter->save();
    painter->setRenderHint(QPainter::Antialiasing, true);

    if (type() == Type::Menu) {
        deco->window()->icon().paint(painter, r.adjusted(1, 1, -1, -1).toRect());
        painter->restore();
        return;
    }

    const bool danger = type() == Type::Close;
    QColor accent = danger ? QColor(255, 43, 214) : pal.edge;
    QColor line = active ? pal.edge : pal.edgeInactive;
    if (!isEnabled()) {
        line.setAlpha(80);
    }

    const QPainterPath hex = hexagon(r.adjusted(0.5, 0.5, -0.5, -0.5));
    if (isPressed() || isHovered() || isChecked()) {
        QColor fill = accent;
        fill.setAlpha(isPressed() ? 230 : isHovered() ? 170 : 70);
        painter->fillPath(hex, fill);
    }
    painter->setPen(QPen(isHovered() ? accent : line, 1.2));
    painter->setBrush(Qt::NoBrush);
    painter->drawPath(hex);

    // glyph
    const QColor glyph = (isHovered() || isPressed()) ? QColor(4, 10, 20) : (danger && active ? accent : line);
    painter->setPen(QPen(glyph, 1.5, Qt::SolidLine, Qt::SquareCap, Qt::MiterJoin));
    const QPointF c = r.center();
    const qreal g = Size * 0.2;
    switch (type()) {
    case Type::Close:
        painter->drawLine(c + QPointF(-g, -g), c + QPointF(g, g));
        painter->drawLine(c + QPointF(g, -g), c + QPointF(-g, g));
        break;
    case Type::Maximize:
        if (isChecked()) {
            painter->drawRect(QRectF(c.x() - g, c.y() - g + 2, 2 * g - 2, 2 * g - 2));
            painter->drawPolyline(QPolygonF{c + QPointF(-g + 2, -g), c + QPointF(g, -g), c + QPointF(g, g - 2)});
        } else {
            painter->drawRect(QRectF(c.x() - g, c.y() - g, 2 * g, 2 * g));
        }
        break;
    case Type::Minimize:
        painter->drawLine(c + QPointF(-g, g * 0.6), c + QPointF(g, g * 0.6));
        break;
    case Type::OnAllDesktops:
        painter->setBrush(glyph);
        painter->drawEllipse(c, g * 0.55, g * 0.55);
        break;
    case Type::KeepAbove:
        painter->drawPolyline(QPolygonF{c + QPointF(-g, g * 0.4), c + QPointF(0, -g * 0.6), c + QPointF(g, g * 0.4)});
        break;
    case Type::KeepBelow:
        painter->drawPolyline(QPolygonF{c + QPointF(-g, -g * 0.4), c + QPointF(0, g * 0.6), c + QPointF(g, -g * 0.4)});
        break;
    case Type::Shade:
        painter->drawLine(c + QPointF(-g, -g * 0.6), c + QPointF(g, -g * 0.6));
        painter->drawPolyline(QPolygonF{c + QPointF(-g * 0.6, g * 0.5), c + QPointF(0, 0), c + QPointF(g * 0.6, g * 0.5)});
        break;
    case Type::ContextHelp:
        painter->drawText(r, Qt::AlignCenter, QStringLiteral("?"));
        break;
    default:
        break;
    }
    painter->restore();
}

}
