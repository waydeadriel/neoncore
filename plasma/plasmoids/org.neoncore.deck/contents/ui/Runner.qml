import QtQuick
import org.kde.plasma.plasma5support as P5Support

// runs one-shot shell commands (launch apps, open places, KRunner, the launcher menu)
P5Support.DataSource {
    id: r
    engine: "executable"
    connectedSources: []
    onNewData: (source, data) => disconnectSource(source)
    function run(cmd) { connectSource(cmd) }
    function q(s) { return "'" + String(s).replace(/'/g, "'\\''") + "'" }
}
