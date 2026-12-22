import QtQuick
import Quickshell
// Classic Games bar widget: click launches the terminal suite via scripts/launch.sh
Item { width: 28; height: 28; Text { anchors.centerIn: parent; text: "@" } MouseArea { anchors.fill: parent; onClicked: Quickshell.execDetached(["sh","-c","omarchy-classic-games || python3 -m omarchy_classic_games.launcher"]) } }
