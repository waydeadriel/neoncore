#pragma once

#include "frame.h"

#include <KDecoration3/Decoration>
#include <KDecoration3/DecorationButtonGroup>

#include <QList>
#include <QPair>
#include <QVariant>

class QTimer;

namespace NeonCore
{

class Decoration : public KDecoration3::Decoration
{
    Q_OBJECT
public:
    explicit Decoration(QObject *parent = nullptr, const QVariantList &args = QVariantList());
    ~Decoration() override;

    bool init() override;
    void paint(QPainter *painter, const QRectF &repaintArea) override;

    const Metrics &metrics() const { return m_metrics; }
    const Palette &palette() const { return m_palette; }

protected:
    void hoverEnterEvent(QHoverEvent *event) override;
    void hoverMoveEvent(QHoverEvent *event) override;
    void hoverLeaveEvent(QHoverEvent *event) override;
    void mousePressEvent(QMouseEvent *event) override;

private:
    void updateLayout();
    QRectF topTitleBar() const;
    void routeTitleBar(const QPointF &pos);  // point the title bar at the foot while the mouse is over it
    bool isMaximized() const;
    Geometry currentGeometry() const;
    int tabAt(const QPointF &pos) const;  // 0 none, 1 app tab, 2 pin tab

    // neon flicker of the outline glow on the active window: idle for a random while, then a
    // short burst of dips, like a tube catching
    void scheduleFlicker();
    void flickerStep();

    Metrics m_metrics;
    Palette m_palette;
    KDecoration3::DecorationButtonGroup *m_buttons = nullptr;
    int m_hovered = 0;
    QTimer *m_flickerTimer = nullptr;
    QList<QPair<qreal, int>> m_flickerSteps;  // (glow level, duration ms)
    qreal m_glowLevel = 1.0;
};

}
