import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page
    property int cfg_Nodes
    property int cfg_Speed
    property int cfg_Fps
    QQC2.SpinBox { Kirigami.FormData.label: "Points:"; from: 60; to: 500; stepSize: 20; value: page.cfg_Nodes; onValueModified: page.cfg_Nodes = value }
    QQC2.SpinBox { Kirigami.FormData.label: "Drift speed (%):"; from: 10; to: 400; stepSize: 10; value: page.cfg_Speed; onValueModified: page.cfg_Speed = value }
    QQC2.SpinBox { Kirigami.FormData.label: "Keyframes per second (crossfaded):"; from: 1; to: 10; value: page.cfg_Fps; onValueModified: page.cfg_Fps = value }
}
