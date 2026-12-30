import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page
    property string cfg_module

    QQC2.ComboBox {
        Kirigami.FormData.label: "Module:"
        model: [
            { value: "status", text: "System status" },
            { value: "scanner", text: "Scanner (radar + gyro)" },
            { value: "telemetry", text: "Telemetry (cores, history, readouts)" }
        ]
        textRole: "text"
        valueRole: "value"
        Component.onCompleted: currentIndex = indexOfValue(page.cfg_module)
        onActivated: page.cfg_module = currentValue
    }
}
