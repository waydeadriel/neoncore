#include "decoration.h"
#include "button.h"

#include <KDecoration3/DecoratedWindow>
#include <KDecoration3/DecorationSettings>

#include <QHoverEvent>
#include <QMouseEvent>
#include <QPainter>
#include <QRandomGenerator>
#include <QTimer>

namespace NeonCore
{

static constexpr qreal ButtonSpacing = 8;

Decoration::Decoration(QObject *parent, const QVariantList &args)
    : KDecoration3::Decoration(parent, args)
{
}

Decoration::~Decoration() = default;

bool Decoration::isMaximized() const
{
    return window()->isMaximized();
}

bool Decoration::init()
{
    auto *w = window();
    m_flickerTimer = new QTimer(this);
    m_flickerTimer->setSingleShot(true);
    connect(m_flickerTimer, &QTimer::timeout, this, &Decoration::flickerStep);
    connect(w, &KDecoration3::DecoratedWindow::activeChanged, this, [this](bool active) {
        if (active) {
            scheduleFlicker();
        } else {
            m_flickerTimer->stop();
            m_flickerSteps.clear();
            m_glowLevel = 1.0;
        }
        update();
    });
    if (w->isActive()) {
        scheduleFlicker();
    }
    connect(w, &KDecoration3::DecoratedWindow::captionChanged, this, [this] { update(); });
    connect(w, &KDecoration3::DecoratedWindow::iconChanged, this, [this] { update(); });
    connect(w, &KDecoration3::DecoratedWindow::keepAboveChanged, this, [this] { update(); });
    connect(w, &KDecoration3::DecoratedWindow::widthChanged, this, &Decoration::updateLayout);
    connect(w, &KDecoration3::DecoratedWindow::heightChanged, this, &Decoration::updateLayout);
    connect(w, &KDecoration3::DecoratedWindow::maximizedChanged, this, &Decoration::updateLayout);
    connect(settings().get(), &KDecoration3::DecorationSettings::fontChanged, this, [this] { update(); });

    // window buttons live at the foot's right end (title bar right when maximized), in a fixed order
    m_buttons = new KDecoration3::DecorationButtonGroup(this);
    m_buttons->setSpacing(ButtonSpacing);
    for (auto type : {KDecoration3::DecorationButtonType::Minimize, KDecoration3::DecorationButtonType::Maximize,
                      KDecoration3::DecorationButtonType::Close}) {
        if (auto *b = Button::create(type, this, m_buttons)) {
            m_buttons->addButton(b);
        }
    }

    updateLayout();
    return true;
}

Geometry Decoration::currentGeometry() const
{
    return geometry(size(), m_metrics, isMaximized(), m_buttons->geometry().width());
}

void Decoration::updateLayout()
{
    const bool max = isMaximized();
    const qreal gm = m_metrics.margin(max);
    const qreal side = max ? 0 : m_metrics.side;
    const qreal bottom = max ? 0 : m_metrics.bottom + m_metrics.foot;
    setBorders(QMarginsF(gm + side, gm + m_metrics.titleHeight, gm + side, gm + bottom));
    setResizeOnlyBorders(QMarginsF());
    setTitleBar(topTitleBar());
    setOpaque(false);

    const Geometry g = currentGeometry();
    const qreal bw = m_buttons->geometry().width();
    m_buttons->setPos(QPointF(g.buttons.right() - bw, g.buttons.center().y() - Button::Size / 2));
    update();
}

QRectF Decoration::topTitleBar() const
{
    const qreal gm = m_metrics.margin(isMaximized());
    const qreal side = isMaximized() ? 0 : m_metrics.side;
    return QRectF(gm, gm, window()->width() + 2 * side, m_metrics.titleHeight);
}

// KDecoration decides the section under the mouse (and so the cursor and what a drag does) from
// the borders and a single title-bar rect: everything in the borders that is not the title bar
// counts as a resize edge, which made the whole foot show the resize cursor. While the mouse is
// inside the foot, the title bar rect is moved onto the foot so it behaves like the title bar
// (arrow cursor, drag moves the window); the outer glow margin stays the resize edge.
void Decoration::routeTitleBar(const QPointF &pos)
{
    QRectF bar = topTitleBar();
    if (!isMaximized()) {
        const Geometry g = currentGeometry();
        if (g.foot.containsPoint(pos, Qt::OddEvenFill)) {
            bar = g.foot.boundingRect();
        }
    }
    if (bar != titleBar()) {
        setTitleBar(bar);
    }
}

void Decoration::hoverEnterEvent(QHoverEvent *event)
{
    routeTitleBar(event->position());
    KDecoration3::Decoration::hoverEnterEvent(event);
}

int Decoration::tabAt(const QPointF &pos) const
{
    if (isMaximized()) {
        return 0;
    }
    const Geometry g = currentGeometry();
    if (g.appTab.containsPoint(pos, Qt::OddEvenFill)) {
        return 1;
    }
    if (g.showPin && g.pinTab.containsPoint(pos, Qt::OddEvenFill)) {
        return 2;
    }
    return 0;
}

void Decoration::hoverMoveEvent(QHoverEvent *event)
{
    routeTitleBar(event->position());
    const int t = tabAt(event->position());
    if (t != m_hovered) {
        m_hovered = t;
        update();
    }
    KDecoration3::Decoration::hoverMoveEvent(event);
}

void Decoration::hoverLeaveEvent(QHoverEvent *event)
{
    if (titleBar() != topTitleBar()) {
        setTitleBar(topTitleBar());
    }
    if (m_hovered) {
        m_hovered = 0;
        update();
    }
    KDecoration3::Decoration::hoverLeaveEvent(event);
}

void Decoration::mousePressEvent(QMouseEvent *event)
{
    routeTitleBar(event->position());
    if (event->button() == Qt::LeftButton || event->button() == Qt::RightButton) {
        switch (tabAt(event->position())) {
        case 1:  // application tab: window menu, opened from the tab
            requestShowWindowMenu(currentGeometry().appTab.boundingRect().toRect());
            event->accept();
            return;
        case 2:  // PIN tab: keep above
            if (event->button() == Qt::LeftButton) {
                requestToggleKeepAbove();
                event->accept();
                return;
            }
            break;
        default:
            break;
        }
    }
    KDecoration3::Decoration::mousePressEvent(event);
}

void Decoration::scheduleFlicker()
{
    auto *rng = QRandomGenerator::global();
    m_flickerSteps.clear();
    const int dips = 1 + rng->bounded(3);
    for (int i = 0; i < dips; ++i) {
        m_flickerSteps.append({0.1 + rng->bounded(0.35), 50 + rng->bounded(40)});  // dip
        m_flickerSteps.append({1.0, 60 + rng->bounded(120)});                     // recover
    }
    m_glowLevel = 1.0;
    m_flickerTimer->start(7000 + rng->bounded(18000));  // idle before the burst
}

void Decoration::flickerStep()
{
    if (m_flickerSteps.isEmpty() || !window()->isActive()) {
        m_glowLevel = 1.0;
        update();
        if (window()->isActive()) {
            scheduleFlicker();
        }
        return;
    }
    const auto [level, ms] = m_flickerSteps.takeFirst();
    m_glowLevel = level;
    update();
    m_flickerTimer->start(ms);
}

void Decoration::paint(QPainter *painter, const QRectF &repaintArea)
{
    auto *w = window();
    const auto [doc, app] = splitCaption(w->caption());
    FrameState st;
    st.active = w->isActive();
    st.maximized = isMaximized();
    st.keepAbove = w->isKeepAbove();
    st.hovered = m_hovered;
    st.caption = app.isEmpty() ? w->caption() : doc;
    st.appName = app.isEmpty() ? w->caption() : app;
    st.icon = w->icon();
    st.glowLevel = m_glowLevel;

    paintFrame(painter, size(), m_metrics, m_palette, st, settings()->font(), m_buttons->geometry().width());
    m_buttons->paint(painter, repaintArea);
}

}
