import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.ki18n
import org.kde.kirigami as Kirigami

Kirigami.ApplicationWindow {
    id: root

    width: 960
    height: 720
    minimumWidth: 640
    minimumHeight: 560
    visible: true
    title: KI18n.i18n("Winnux Welcome")
    LayoutMirroring.enabled: Qt.locale().textDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true

    readonly property var regionOptions: [
        {
            "id": "US",
            "name": KI18n.i18n("United States")
        },
        {
            "id": "SE",
            "name": KI18n.i18n("Sweden")
        }
    ]
    readonly property var keyboardOptions: [
        {
            "id": "us",
            "name": KI18n.i18n("English (US)")
        },
        {
            "id": "se",
            "name": KI18n.i18n("Swedish")
        }
    ]

    function logoSourceForBackground(backgroundColor) {
        const luminance = 0.2126 * backgroundColor.r
            + 0.7152 * backgroundColor.g
            + 0.0722 * backgroundColor.b;
        return luminance < 0.5
            ? "qrc:/winnux/brand/winnux-logo-primary-light-transparent.png"
            : "qrc:/winnux/brand/winnux-logo-primary-transparent.png";
    }

    function optionIndex(options, role, value) {
        for (let index = 0; index < options.length; ++index) {
            if (options[index][role] === value) {
                return index;
            }
        }
        return 0;
    }

    pageStack.initialPage: Kirigami.ScrollablePage {
        title: KI18n.i18n("Language and region")

        ColumnLayout {
            spacing: Kirigami.Units.largeSpacing

            Image {
                objectName: "brandLogo"
                source: root.logoSourceForBackground(Kirigami.Theme.backgroundColor)
                sourceSize.width: 280
                sourceSize.height: 112
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredWidth: 280
                Layout.preferredHeight: 112
                fillMode: Image.PreserveAspectFit
                Accessible.name: KI18n.i18n("Winnux logo")
            }

            Kirigami.Heading {
                objectName: "welcomeHeading"
                text: KI18n.i18n("Welcome to Winnux")
                level: 1
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Controls.Label {
                text: KI18n.i18n("Choose the language, region, and keyboard layout that feel right for you. These choices are saved for Winnux Welcome only and do not change system settings.")
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Kirigami.InlineMessage {
                text: KI18n.i18n("Developer Preview: this early version is for controlled testing in QEMU/KVM. It is not ready to replace Windows or modify a real disk.")
                type: Kirigami.MessageType.Warning
                visible: true
                Layout.fillWidth: true
            }

            Kirigami.FormLayout {
                Layout.fillWidth: true

                Controls.ComboBox {
                    id: languageSelector
                    objectName: "languageSelector"
                    Kirigami.FormData.label: KI18n.i18n("Language:")
                    model: languageController.availableLanguages
                    textRole: "name"
                    valueRole: "id"
                    currentIndex: root.optionIndex(model, "id", languageController.currentLocale)
                    Accessible.name: KI18n.i18n("Language")
                    onActivated: languageController.selectLanguage(currentValue)
                }

                Controls.ComboBox {
                    id: regionSelector
                    objectName: "regionSelector"
                    Kirigami.FormData.label: KI18n.i18n("Country or region:")
                    model: root.regionOptions
                    textRole: "name"
                    valueRole: "id"
                    currentIndex: root.optionIndex(model, "id", regionController.currentRegion)
                    Accessible.name: KI18n.i18n("Country or region")
                    onActivated: regionController.selectRegion(currentValue)
                }

                Controls.ComboBox {
                    id: keyboardSelector
                    objectName: "keyboardSelector"
                    Kirigami.FormData.label: KI18n.i18n("Keyboard layout:")
                    model: root.keyboardOptions
                    textRole: "name"
                    valueRole: "id"
                    currentIndex: root.optionIndex(model, "id", regionController.currentKeyboard)
                    Accessible.name: KI18n.i18n("Keyboard layout")
                    onActivated: regionController.selectKeyboard(currentValue)
                }
            }

            Kirigami.AbstractCard {
                Layout.fillWidth: true

                contentItem: ColumnLayout {
                    Controls.Label {
                        text: KI18n.i18n("Format preview")
                        font.bold: true
                    }

                    Controls.Label {
                        objectName: "formatPreview"
                        text: KI18n.i18n("Date: %1    Number: %2", regionController.datePreview, regionController.numberPreview)
                        wrapMode: Text.WordWrap
                        Layout.fillWidth: true
                    }
                }
            }

            Controls.Button {
                objectName: "finishButton"
                text: KI18n.i18n("Close")
                icon.name: "window-close-symbolic"
                Layout.alignment: Qt.AlignHCenter
                Accessible.description: KI18n.i18n("Close Winnux Welcome")
                onClicked: root.close()
            }
        }
    }
}
