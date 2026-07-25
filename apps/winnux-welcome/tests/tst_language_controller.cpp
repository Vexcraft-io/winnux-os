#include "language_controller.h"

#include <QFile>
#include <QSignalSpy>
#include <QTemporaryDir>
#include <QTest>

class LanguageControllerTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void appliesPersistsAndRetranslatesSelectedLanguage();
    void persistsAlreadyActiveLanguage();
    void rejectsUnsupportedLanguageWithoutChangingState();
    void persistenceFailureDoesNotChangeState();
    void persistenceFailureForAlreadyActiveLanguageIsReported();
};

void LanguageControllerTest::appliesPersistsAndRetranslatesSelectedLanguage()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    int retranslateRequests = 0;

    Winnux::LanguageController controller(
        configPath,
        QStringLiteral("en_US"),
        [&retranslateRequests] { ++retranslateRequests; });
    QSignalSpy localeChangedSpy(&controller, &Winnux::LanguageController::currentLocaleChanged);

    const QVariantList languages = controller.availableLanguages();
    QCOMPARE(languages.size(), 2);
    QCOMPARE(languages.at(0).toMap().value(QStringLiteral("id")).toString(), QStringLiteral("en_US"));
    QCOMPARE(languages.at(0).toMap().value(QStringLiteral("name")).toString(), QStringLiteral("English"));
    QCOMPARE(languages.at(1).toMap().value(QStringLiteral("id")).toString(), QStringLiteral("sv_SE"));
    QCOMPARE(languages.at(1).toMap().value(QStringLiteral("name")).toString(), QStringLiteral("Svenska"));

    QVERIFY(controller.selectLanguage(QStringLiteral("sv")));

    QCOMPARE(controller.currentLocale(), QStringLiteral("sv_SE"));
    QCOMPARE(localeChangedSpy.count(), 1);
    QCOMPARE(retranslateRequests, 1);

    const Winnux::LanguageSettings reopened(configPath, QStringLiteral("en_US"));
    QCOMPARE(reopened.currentLocale(), QStringLiteral("sv_SE"));
}

void LanguageControllerTest::persistsAlreadyActiveLanguage()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    Winnux::LanguageController controller(
        configPath,
        QStringLiteral("sv_SE"),
        [] {});

    QVERIFY(controller.selectLanguage(QStringLiteral("sv_SE")));
    QVERIFY(QFile::exists(configPath));
    const Winnux::LanguageSettings reopened(configPath, QStringLiteral("en_US"));
    QCOMPARE(reopened.currentLocale(), QStringLiteral("sv_SE"));
}

void LanguageControllerTest::rejectsUnsupportedLanguageWithoutChangingState()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    int retranslateRequests = 0;
    Winnux::LanguageController controller(
        configPath,
        QStringLiteral("sv_SE"),
        [&retranslateRequests] { ++retranslateRequests; });
    QSignalSpy localeChangedSpy(&controller, &Winnux::LanguageController::currentLocaleChanged);

    QVERIFY(!controller.selectLanguage(QStringLiteral("fr_FR")));
    QCOMPARE(controller.currentLocale(), QStringLiteral("sv_SE"));
    QCOMPARE(localeChangedSpy.count(), 0);
    QCOMPARE(retranslateRequests, 0);
    QVERIFY(!QFile::exists(configPath));
}

void LanguageControllerTest::persistenceFailureDoesNotChangeState()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    QFile blocker(directory.filePath(QStringLiteral("not-a-directory")));
    QVERIFY(blocker.open(QIODevice::WriteOnly));
    blocker.close();
    int retranslateRequests = 0;
    Winnux::LanguageController controller(
        directory.filePath(QStringLiteral("not-a-directory/winnux-welcome.conf")),
        QStringLiteral("en_US"),
        [&retranslateRequests] { ++retranslateRequests; });
    QSignalSpy localeChangedSpy(&controller, &Winnux::LanguageController::currentLocaleChanged);

    QVERIFY(!controller.selectLanguage(QStringLiteral("sv_SE")));
    QCOMPARE(controller.currentLocale(), QStringLiteral("en_US"));
    QCOMPARE(localeChangedSpy.count(), 0);
    QCOMPARE(retranslateRequests, 0);
}

void LanguageControllerTest::persistenceFailureForAlreadyActiveLanguageIsReported()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    QFile blocker(directory.filePath(QStringLiteral("not-a-directory")));
    QVERIFY(blocker.open(QIODevice::WriteOnly));
    blocker.close();
    Winnux::LanguageController controller(
        directory.filePath(QStringLiteral("not-a-directory/winnux-welcome.conf")),
        QStringLiteral("sv_SE"),
        [] {});

    QVERIFY(!controller.selectLanguage(QStringLiteral("sv_SE")));
    QCOMPARE(controller.currentLocale(), QStringLiteral("sv_SE"));
}

QTEST_MAIN(LanguageControllerTest)
#include "tst_language_controller.moc"
