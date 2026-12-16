// TOH Battery Chonk level in the status bar (patch "Chonk in status bar", toh-chonk package): a small pack outline
// with its fill, and the percentage. Shown only while toh-chonkd runs (= chonk attached) and has a reading.
import QtQuick 2.6
import Sailfish.Silica 1.0
import Nemo.DBus 2.0

Row {
    id: chonkIndicator

    property color color: Theme.primaryColor
    property int percent: -1

    visible: chonkReader.status === DBusInterface.Available && percent >= 0
    spacing: Theme.paddingSmall / 2
    height: Theme.iconSizeExtraSmall

    function apply(j) {
        var st = JSON.parse(j)
        percent = st.ok ? Math.max(0, Math.min(100, st.percent)) : -1
    }

    DBusInterface {
        id: chonkReader
        bus: DBus.SessionBus
        service: "io.github.lorenz_graf.TohChonk"
        path: "/io/github/lorenz_graf/TohChonk"
        iface: "io.github.lorenz_graf.TohChonk"
        watchServiceStatus: true
        signalsEnabled: true
        onStatusChanged: {
            if (status === DBusInterface.Available)
                call("State", [], function(j) { chonkIndicator.apply(j) })
            else
                chonkIndicator.percent = -1
        }
        function reading(j) { chonkIndicator.apply(j) }
    }

    Item {   // pack outline, lying, with its terminal on the right
        anchors.verticalCenter: parent.verticalCenter
        width: Math.round(Theme.iconSizeExtraSmall * 0.95)
        height: Math.round(Theme.iconSizeExtraSmall * 0.5)

        Rectangle {
            id: packOutline
            width: parent.width - packTerminal.width
            height: parent.height
            radius: 2
            color: "transparent"
            border.width: Math.max(1, Math.round(height / 9))
            border.color: chonkIndicator.color

            Rectangle {
                x: packOutline.border.width * 2
                y: x
                height: packOutline.height - 2 * y
                width: Math.max(0, (packOutline.width - 2 * x) * chonkIndicator.percent / 100)
                color: chonkIndicator.color
            }
        }
        Rectangle {
            id: packTerminal
            anchors { left: packOutline.right; verticalCenter: packOutline.verticalCenter }
            width: Math.max(2, Math.round(parent.height / 5))
            height: parent.height * 0.45
            color: chonkIndicator.color
        }
    }

    Label {
        anchors.verticalCenter: parent.verticalCenter
        text: chonkIndicator.percent + "%"
        color: chonkIndicator.color
        font.pixelSize: Theme.fontSizeExtraSmall
    }
}
