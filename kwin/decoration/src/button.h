#pragma once

#include <KDecoration3/DecorationButton>

namespace NeonCore
{

// Title-bar button: a small flat hexagon (device-icon style) with the action glyph inside.
class Button : public KDecoration3::DecorationButton
{
    Q_OBJECT
public:
    static constexpr qreal Size = 22;

    Button(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent = nullptr);
    static KDecoration3::DecorationButton *create(KDecoration3::DecorationButtonType type, KDecoration3::Decoration *decoration, QObject *parent);

    void paint(QPainter *painter, const QRectF &repaintArea) override;
};

}
