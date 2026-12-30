// Renders the frame at a few window widths to PNGs, so the design can be checked without KWin.
#include "frame.h"

#include <QFont>
#include <QGuiApplication>
#include <QImage>
#include <QPainter>

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    const QString out = argc > 1 ? QString::fromLocal8Bit(argv[1]) : QStringLiteral(".");
    NeonCore::Metrics m;
    NeonCore::Palette pal;
    QFont font(QStringLiteral("Orbitron"), 10);
    font.setWeight(QFont::DemiBold);
    const qreal buttonsWidth = 3 * 22 + 2 * 8;  // matches the plugin's button group

    struct Case { int w, h; bool active, maximized, pinned; int hovered; const char *name; };
    for (const Case c : {Case{940, 540, true, false, false, 0, "wide"}, Case{560, 400, true, false, true, 0, "narrow"},
                         Case{940, 540, false, false, false, 0, "inactive"}, Case{940, 300, true, true, false, 0, "maximized"}}) {
        QImage img(c.w + 60, c.h + 60, QImage::Format_ARGB32_Premultiplied);
        img.fill(QColor(30, 34, 46));
        QPainter p(&img);
        p.translate(30, 30);
        const QSizeF size(c.w, c.h);
        const auto g = NeonCore::geometry(size, m, c.maximized, buttonsWidth);
        // fake window content
        p.fillRect(g.content, QColor(16, 22, 40));
        NeonCore::FrameState st;
        st.active = c.active;
        st.maximized = c.maximized;
        st.keepAbove = c.pinned;
        st.caption = QStringLiteral("Projects : zsh");
        st.appName = QStringLiteral("Dolphin");
        NeonCore::paintFrame(&p, size, m, pal, st, font, buttonsWidth);
        // placeholder buttons
        p.setRenderHint(QPainter::Antialiasing);
        for (int i = 0; i < 3; ++i) {
            p.setPen(QPen(i == 2 ? QColor(255, 43, 214) : pal.edge, 1.2));
            p.setBrush(Qt::NoBrush);
            p.drawEllipse(QRectF(g.buttons.right() - buttonsWidth + i * 30, g.buttons.center().y() - 11, 22, 22));
        }
        p.end();
        img.save(out + QStringLiteral("/frame-%1.png").arg(QString::fromLatin1(c.name)));
    }
    return 0;
}
