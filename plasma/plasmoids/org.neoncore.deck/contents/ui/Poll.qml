import QtQuick
import org.kde.plasma.plasma5support as P5Support

// a shell command polled on an interval; `out` holds its latest stdout
P5Support.DataSource {
    id: p
    property string command
    property string out: ""
    engine: "executable"
    connectedSources: command ? [command] : []
    onNewData: (source, data) => p.out = (data["stdout"] || "").trim()
}
