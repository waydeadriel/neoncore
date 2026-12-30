import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    readonly property string module: Plasmoid.configuration.module || "status"

    fullRepresentation: Item {
        Layout.minimumWidth: loader.item ? loader.item.implicitWidth : 300
        Layout.minimumHeight: loader.item ? loader.item.implicitHeight : 200
        Layout.preferredWidth: Layout.minimumWidth
        Layout.preferredHeight: Layout.minimumHeight

        Loader {
            id: loader
            anchors.fill: parent
            source: root.module === "scanner" ? "ScannerModule.qml"
                  : root.module === "telemetry" ? "TelemetryModule.qml"
                  : "StatusModule.qml"
        }
    }
}
