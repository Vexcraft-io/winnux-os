#include "language_controller.h"
#include "region_controller.h"

#include <KLocalizedQmlContext>
#include <KLocalizedString>
#include <QAccessible>
#include <QColor>
#include <QCoreApplication>
#include <QImage>

#include <QQmlComponent>
#include <QQmlContext>
#include <QQmlEngine>
#include <QQuickWindow>
#include <QScopedPointer>
#include <QTemporaryDir>
#include <QTest>

#include <clocale>

class WelcomeUiTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void initTestCase();
    void selectsBrandLogoForLightAndDarkBackgrounds();
    void retranslatesExistingPageWhenLanguageChanges();
};

void WelcomeUiTest::initTestCase()
{
    QTest::failOnWarning();
}

void WelcomeUiTest::selectsBrandLogoForLightAndDarkBackgrounds()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());

    QQmlEngine engine;
    KLocalizedQmlContext *localizedContext = KLocalization::setupLocalizedContext(&engine);
    localizedContext->setTranslationDomain(QStringLiteral("winnux-welcome"));

    Winnux::LanguageController controller(
        directory.filePath(QStringLiteral("winnux-welcome.conf")),
        QStringLiteral("en_US"),
        [&engine] { engine.retranslate(); });
    engine.rootContext()->setContextProperty(QStringLiteral("languageController"), &controller);

    Winnux::RegionController regionController(
        directory.filePath(QStringLiteral("winnux-welcome.conf")),
        QStringLiteral("US"),
        QStringLiteral("us"));
    engine.rootContext()->setContextProperty(QStringLiteral("regionController"), &regionController);

    QQmlComponent component(&engine, QUrl::fromLocalFile(QStringLiteral(WINNUX_WELCOME_QML)));
    QScopedPointer<QObject> page(component.create());
    QVERIFY2(page, qPrintable(component.errorString()));

    QVariant lightBackgroundLogo;
    QVERIFY(QMetaObject::invokeMethod(
        page.data(),
        "logoSourceForBackground",
        Q_RETURN_ARG(QVariant, lightBackgroundLogo),
        Q_ARG(QVariant, QColor(Qt::white))));
    QCOMPARE(
        lightBackgroundLogo.toString(),
        QStringLiteral("qrc:/winnux/brand/winnux-logo-primary-transparent.png"));

    QVariant darkBackgroundLogo;
    QVERIFY(QMetaObject::invokeMethod(
        page.data(),
        "logoSourceForBackground",
        Q_RETURN_ARG(QVariant, darkBackgroundLogo),
        Q_ARG(QVariant, QColor(Qt::black))));
    QCOMPARE(
        darkBackgroundLogo.toString(),
        QStringLiteral("qrc:/winnux/brand/winnux-logo-primary-light-transparent.png"));
}

void WelcomeUiTest::retranslatesExistingPageWhenLanguageChanges()
{
    QVERIFY(std::setlocale(LC_ALL, "en_US.UTF-8") != nullptr);
    QTemporaryDir directory;
    QVERIFY(directory.isValid());

    KLocalizedString::setApplicationDomain("winnux-welcome");
    KLocalizedString::addDomainLocaleDir("winnux-welcome", QStringLiteral(WINNUX_TEST_LOCALE_DIR));
    KLocalizedString::setLanguages({QStringLiteral("en_US"), QStringLiteral("en")});

    QQmlEngine engine;
    KLocalizedQmlContext *localizedContext = KLocalization::setupLocalizedContext(&engine);
    localizedContext->setTranslationDomain(QStringLiteral("winnux-welcome"));

    Winnux::LanguageController controller(
        directory.filePath(QStringLiteral("winnux-welcome.conf")),
        QStringLiteral("en_US"),
        [&engine] { engine.retranslate(); });
    engine.rootContext()->setContextProperty(QStringLiteral("languageController"), &controller);

    Winnux::RegionController regionController(
        directory.filePath(QStringLiteral("winnux-welcome.conf")),
        QStringLiteral("US"),
        QStringLiteral("us"));
    engine.rootContext()->setContextProperty(QStringLiteral("regionController"), &regionController);

    QQmlComponent component(&engine, QUrl::fromLocalFile(QStringLiteral(WINNUX_WELCOME_QML)));
    QScopedPointer<QObject> page(component.create());
    QVERIFY2(page, qPrintable(component.errorString()));

    QObject *heading = page->findChild<QObject *>(QStringLiteral("welcomeHeading"));
    QVERIFY(heading != nullptr);
    QCOMPARE(heading->property("text").toString(), QStringLiteral("Welcome to Winnux"));

    QObject *brandLogo = page->findChild<QObject *>(QStringLiteral("brandLogo"));
    QVERIFY(brandLogo != nullptr);
    QCOMPARE(brandLogo->property("source").toUrl().scheme(), QStringLiteral("qrc"));
    QTRY_COMPARE(brandLogo->property("status").toInt(), 1);

    QVERIFY(page->findChild<QObject *>(QStringLiteral("languageSelector")) != nullptr);
    QVERIFY(page->findChild<QObject *>(QStringLiteral("regionSelector")) != nullptr);
    QVERIFY(page->findChild<QObject *>(QStringLiteral("keyboardSelector")) != nullptr);
    QVERIFY(page->findChild<QObject *>(QStringLiteral("formatPreview")) != nullptr);
    QObject *finishButton = page->findChild<QObject *>(QStringLiteral("finishButton"));
    QVERIFY(finishButton != nullptr);
    QCOMPARE(finishButton->property("text").toString(), QStringLiteral("Close"));
    QAccessibleInterface *finishAccessibility = QAccessible::queryAccessibleInterface(finishButton);
    QVERIFY(finishAccessibility != nullptr);
    QCOMPARE(
        finishAccessibility->text(QAccessible::Description),
        QStringLiteral("Close Winnux Welcome"));

    QVERIFY(controller.selectLanguage(QStringLiteral("sv_SE")));

    QCOMPARE(QString::fromUtf8(KLocalizedString::applicationDomain()), QStringLiteral("winnux-welcome"));
    QCOMPARE(KLocalizedString::languages().constFirst(), QStringLiteral("sv_SE"));
    QVERIFY(KLocalizedString::availableApplicationTranslations().contains(QStringLiteral("sv")));
    QVERIFY(QString::fromLatin1(std::setlocale(LC_MESSAGES, nullptr)) != QStringLiteral("C"));
    QCOMPARE(i18nd("winnux-welcome", "Welcome to Winnux"), QStringLiteral("Välkommen till Winnux"));
    QCOMPARE(i18n("Welcome to Winnux"), QStringLiteral("Välkommen till Winnux"));

    QQmlComponent translatedComponent(&engine, QUrl::fromLocalFile(QStringLiteral(WINNUX_WELCOME_QML)));
    QScopedPointer<QObject> translatedPage(translatedComponent.create());
    QVERIFY2(translatedPage, qPrintable(translatedComponent.errorString()));
    QObject *translatedHeading = translatedPage->findChild<QObject *>(QStringLiteral("welcomeHeading"));
    QVERIFY(translatedHeading != nullptr);
    QCOMPARE(translatedHeading->property("text").toString(), QStringLiteral("Välkommen till Winnux"));

    QTRY_COMPARE(heading->property("text").toString(), QStringLiteral("Välkommen till Winnux"));

    const QString screenshotPath = qEnvironmentVariable("WINNUX_WELCOME_SCREENSHOT");
    if (!screenshotPath.isEmpty()) {
        QVERIFY(regionController.selectRegion(QStringLiteral("SE")));
        auto *window = qobject_cast<QQuickWindow *>(page.data());
        QVERIFY(window != nullptr);
        QTRY_VERIFY(window->isExposed());
        const QImage screenshot = window->grabWindow();
        QVERIFY(!screenshot.isNull());
        QVERIFY(screenshot.save(screenshotPath));
    }
}

QTEST_MAIN(WelcomeUiTest)
#include "tst_welcome_ui.moc"
