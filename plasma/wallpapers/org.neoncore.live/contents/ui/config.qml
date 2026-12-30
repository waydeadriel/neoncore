import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page

    property string cfg_Folder
    property int cfg_IntervalSeconds
    property bool cfg_RainEnabled
    property int cfg_RainOpacity
    property bool cfg_RainLowCpu
    property bool cfg_ScanEnabled
    property bool cfg_KenBurns

    QQC2.TextField {
        Kirigami.FormData.label: "Image folder:"
        text: page.cfg_Folder
        onTextEdited: page.cfg_Folder = text
        Layout.minimumWidth: Kirigami.Units.gridUnit * 20
    }
    QQC2.SpinBox {
        Kirigami.FormData.label: "Change every (seconds):"
        from: 10; to: 7200; stepSize: 10
        value: page.cfg_IntervalSeconds
        onValueModified: page.cfg_IntervalSeconds = value
    }
    QQC2.CheckBox {
        Kirigami.FormData.label: "Effects:"
        text: "Digital rain"
        checked: page.cfg_RainEnabled
        onToggled: page.cfg_RainEnabled = checked
    }
    QQC2.Slider {
        Kirigami.FormData.label: "Rain intensity:"
        from: 5; to: 100; stepSize: 5
        value: page.cfg_RainOpacity
        onMoved: page.cfg_RainOpacity = value
        enabled: page.cfg_RainEnabled
    }
    QQC2.CheckBox {
        text: "Low-CPU rain (pre-rendered glyph strips)"
        checked: page.cfg_RainLowCpu
        onToggled: page.cfg_RainLowCpu = checked
        enabled: page.cfg_RainEnabled
    }
    QQC2.CheckBox {
        text: "Scan beam and CRT scanlines"
        checked: page.cfg_ScanEnabled
        onToggled: page.cfg_ScanEnabled = checked
    }
    QQC2.CheckBox {
        text: "Slow zoom (Ken Burns)"
        checked: page.cfg_KenBurns
        onToggled: page.cfg_KenBurns = checked
    }
}
