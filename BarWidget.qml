// Classic Games bar widget: launches the terminal suite via scripts/launch.sh
import QtQuick
import Quickshell

Item {
    id: root
    implicitWidth: pill.implicitWidth
    implicitHeight: 28

    Rectangle {
        id: pill
        anchors.fill: parent
        implicitWidth: label.implicitWidth + 18
        radius: 6
        color: mouseArea.containsMouse ? "#313244" : "transparent"

        Text {
            id: label
            anchors.centerIn: parent
            text: "Games"
            color: "#a6e3a1"
            font.pixelSize: 13
            font.bold: mouseArea.containsMouse
        }

        MouseArea {
            id: mouseArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: Quickshell.execDetached([
                "bash", "-lc",
                "exec \"$HOME/.config/omarchy/plugins/io.github.sumoward.classic-games/scripts/launch.sh\""
            ])
        }
    }
}
