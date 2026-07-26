#include "config_path.h"
#include "language_controller.h"
#include "region_controller.h"

#include <KLocalizedQmlContext>
#include <KLocalizedString>

#include <QDir>
#include <QGuiApplication>
#include <QLocale>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QStandardPaths>
#include <QTextStream>
#include <QTimer>

namespace
{
constexpr auto TranslationDomain = "winnux-welcome";
}

int main(int argc, char *argv[])
{
    QGuiApplication application(argc, argv);
    QGuiApplication::setApplicationName(QStringLiteral("winnux-welcome"));
    QGuiApplication::setApplicationDisplayName(QStringLiteral("Winnux Welcome"));
    QGuiApplication::setOrganizationDomain(QStringLiteral("winnux.org"));
    QGuiApplication::setOrganizationName(QStringLiteral("Winnux"));

    KLocalizedString::setApplicationDomain(TranslationDomain);
    const QString configBaseDirectory = QStandardPaths::writableLocation(QStandardPaths::ConfigLocation);
    const QString configDirectory = Winnux::configDirectoryForBase(configBaseDirectory);
    if (configDirectory.isEmpty()) {
        qCritical("Could not determine the Winnux configuration directory");
        return 1;
    }
    if (!QDir().mkpath(configDirectory)) {
        qCritical("Could not create the Winnux configuration directory");
        return 1;
    }
    const QString configPath = configDirectory + QStringLiteral("/winnux-welcome.conf");

    const QLocale detectedLocale = QLocale::system();
    const QString detectedRegion = QLocale::territoryToCode(detectedLocale.territory());
    const QString detectedKeyboard = detectedRegion == QStringLiteral("SE")
        ? QStringLiteral("se")
        : QStringLiteral("us");

    QQmlApplicationEngine engine;
    Winnux::LanguageController languageController(
        configPath,
        detectedLocale.name(),
        [&engine] { engine.retranslate(); },
        &engine);
    Winnux::RegionController regionController(
        configPath,
        detectedRegion,
        detectedKeyboard,
        &engine);

    auto *localizedContext = KLocalization::setupLocalizedContext(&engine);
    localizedContext->setTranslationDomain(TranslationDomain);
    engine.rootContext()->setContextProperty(
        QStringLiteral("languageController"),
        &languageController);
    engine.rootContext()->setContextProperty(
        QStringLiteral("regionController"),
        &regionController);

    engine.loadFromModule(QStringLiteral("org.winnux.welcome"), QStringLiteral("Main"));
    if (engine.rootObjects().isEmpty()) {
        qCritical("Could not load the Winnux Welcome interface");
        return 1;
    }

    if (application.arguments().contains(QStringLiteral("--smoke-test"))) {
        QTextStream(stdout) << QStringLiteral("WINNUX_WELCOME_SMOKE_TRANSLATION=%1\n")
                                   .arg(i18n("Welcome to Winnux"));
        QTimer::singleShot(0, &application, &QCoreApplication::quit);
    }

    return application.exec();
}
