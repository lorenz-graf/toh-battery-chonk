// Chonk app: pack level of the TOH Battery Chonk. Shows what toh-chonkd (session D-Bus) last read; the service
// only runs while the chonk is attached (symbiosis starts and stops it).
// Pure QML (ES5 JavaScript: Qt 5.6), run by sailfish-qml.
import QtQuick 2.0
import Sailfish.Silica 1.0
import Nemo.DBus 2.0

ApplicationWindow {
    id: app

    property var st: null                 // last reading {ok, mv, percent, button, time, error}
    property bool present: chonk.status === DBusInterface.Available
    property bool valid: present && st !== null && st.ok
    property real now: Date.now()

    function levelColor(p) {              // same colours as the chonk's own LED
        if (p > 75) return "#b366ff"
        if (p >= 50) return "#4cd964"
        if (p >= 25) return "#ff9500"
        return "#ff3b30"
    }
    function volts(mv) { return (mv / 1000).toFixed(2) + " V" }
    function age(t) {
        var s = Math.max(0, Math.round(now / 1000 - t))
        if (s < 60) return "just now"
        var m = Math.round(s / 60)
        return m === 1 ? "1 min ago" : m + " min ago"
    }
    function load() {
        chonk.call("State", [], function(j) { app.st = JSON.parse(j) })
    }

    DBusInterface {
        id: chonk
        bus: DBus.SessionBus
        service: "io.github.lorenz_graf.TohChonk"
        path: "/io/github/lorenz_graf/TohChonk"
        iface: "io.github.lorenz_graf.TohChonk"
        watchServiceStatus: true
        signalsEnabled: true
        onStatusChanged: if (status === DBusInterface.Available) app.load(); else app.st = null
        function reading(j) { app.st = JSON.parse(j) }
    }

    Timer {   // keeps "x min ago" current while someone looks
        interval: 20000
        repeat: true
        running: true
        triggeredOnStart: true
        onTriggered: app.now = Date.now()
    }

    initialPage: Page {
        allowedOrientations: Orientation.All

        SilicaFlickable {
            anchors.fill: parent
            contentHeight: col.height

            PullDownMenu {
                enabled: app.present
                MenuItem { text: "Read now"; onClicked: chonk.call("Refresh", []) }
            }

            ViewPlaceholder {
                enabled: !app.present
                text: "Chonk not attached"
                hintText: "Put the chonk on the phone. Its level is read every minute while it's attached."
            }

            Column {
                id: col
                width: parent.width
                visible: app.present
                spacing: Theme.paddingLarge

                PageHeader { title: "Chonk" }

                // battery outline with the level fill
                Item {
                    width: parent.width
                    height: Theme.itemSizeHuge * 1.6

                    Rectangle {
                        id: shell
                        anchors.centerIn: parent
                        width: parent.width * 0.55
                        height: parent.height
                        radius: Theme.paddingMedium
                        color: "transparent"
                        border.width: Math.round(Theme.paddingSmall / 1.5)
                        border.color: Theme.primaryColor

                        Rectangle {
                            property real frac: app.valid ? Math.max(0, Math.min(100, app.st.percent)) / 100 : 0
                            anchors {
                                left: parent.left; right: parent.right; bottom: parent.bottom
                                margins: shell.border.width * 2
                            }
                            height: (shell.height - shell.border.width * 4) * frac
                            radius: shell.radius / 2
                            color: app.valid ? app.levelColor(app.st.percent) : "transparent"
                            opacity: 0.8
                        }
                        Label {
                            anchors.centerIn: parent
                            text: app.valid ? app.st.percent + " %" : "…"
                            font.pixelSize: Theme.fontSizeHuge * 1.4
                            color: Theme.primaryColor
                        }
                    }
                    Rectangle {   // terminal
                        anchors { horizontalCenter: shell.horizontalCenter; bottom: shell.top }
                        width: shell.width * 0.3
                        height: Theme.paddingMedium
                        radius: 2
                        color: Theme.primaryColor
                    }
                }

                DetailItem {
                    label: "Pack voltage"
                    value: app.valid ? app.volts(app.st.mv) : "–"
                }
                DetailItem {
                    label: "Read"
                    value: app.st ? Qt.formatTime(new Date(app.st.time * 1000), "hh:mm") + " (" + app.age(app.st.time) + ")" : "–"
                }
                Label {
                    x: Theme.horizontalPageMargin
                    width: parent.width - 2 * x
                    visible: app.st !== null && !app.st.ok
                    wrapMode: Text.Wrap
                    color: Theme.errorColor
                    font.pixelSize: Theme.fontSizeSmall
                    text: app.st && !app.st.ok ? "Reading failed: " + app.st.error : ""
                }
                Label {
                    x: Theme.horizontalPageMargin
                    width: parent.width - 2 * x
                    wrapMode: Text.Wrap
                    color: Theme.secondaryColor
                    font.pixelSize: Theme.fontSizeExtraSmall
                    text: "The level is estimated from the pack voltage, so it reads a little low while the chonk is "
                          + "charging something. For the level in the status bar, activate the patch "
                          + "“Chonk in status bar” in Patchmanager."
                }
            }
        }
    }

    cover: CoverBackground {
        Column {
            anchors.centerIn: parent
            width: parent.width
            spacing: Theme.paddingSmall

            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "Chonk"
                color: Theme.secondaryColor
            }
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                text: !app.present ? "–" : app.valid ? app.st.percent + " %" : "…"
                font.pixelSize: Theme.fontSizeHuge
                color: app.valid ? app.levelColor(app.st.percent) : Theme.primaryColor
            }
            Label {
                anchors.horizontalCenter: parent.horizontalCenter
                width: parent.width - 2 * Theme.paddingMedium
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.Wrap
                font.pixelSize: Theme.fontSizeSmall
                color: Theme.secondaryColor
                text: !app.present ? "not attached" : app.valid ? app.volts(app.st.mv) : ""
            }
        }
        CoverActionList {
            enabled: app.present
            CoverAction {
                iconSource: "image://theme/icon-cover-refresh"
                onTriggered: chonk.call("Refresh", [])
            }
        }
    }
}
