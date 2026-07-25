#include "language_settings.h"

#include <KConfig>
#include <KConfigGroup>
#include <QFile>
#include <QTemporaryDir>
#include <QTest>

class LanguageSettingsTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void persistsSelectedLanguage();
    void fallsBackForMissingAndCorruptPersistedLanguage();
    void rejectsUnsupportedLanguage();
    void reportsPersistenceFailure();
};

void LanguageSettingsTest::persistsSelectedLanguage()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));

    Winnux::LanguageSettings first(configPath, QStringLiteral("en_US"));
    QVERIFY(first.setCurrentLocale(QStringLiteral("sv-SE")));

    const Winnux::LanguageSettings reopened(configPath, QStringLiteral("en_US"));
    QCOMPARE(reopened.currentLocale(), QStringLiteral("sv_SE"));
}

void LanguageSettingsTest::fallsBackForMissingAndCorruptPersistedLanguage()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));

    const Winnux::LanguageSettings missing(configPath, QStringLiteral("sv-SE"));
    QCOMPARE(missing.currentLocale(), QStringLiteral("sv_SE"));

    KConfig config(configPath, KConfig::SimpleConfig);
    KConfigGroup group(&config, QStringLiteral("Locale"));
    group.writeEntry("Language", QStringLiteral("not-a-locale"));
    QVERIFY(config.sync());

    const Winnux::LanguageSettings corrupt(configPath, QStringLiteral("sv-SE"));
    QCOMPARE(corrupt.currentLocale(), QStringLiteral("sv_SE"));
}

void LanguageSettingsTest::rejectsUnsupportedLanguage()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    Winnux::LanguageSettings settings(configPath, QStringLiteral("en_US"));
    QVERIFY(settings.setCurrentLocale(QStringLiteral("sv_SE")));

    QVERIFY(!settings.setCurrentLocale(QStringLiteral("fr_FR")));
    QCOMPARE(settings.currentLocale(), QStringLiteral("sv_SE"));
}

void LanguageSettingsTest::reportsPersistenceFailure()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    QFile blocker(directory.filePath(QStringLiteral("not-a-directory")));
    QVERIFY(blocker.open(QIODevice::WriteOnly));
    blocker.close();

    Winnux::LanguageSettings settings(
        directory.filePath(QStringLiteral("not-a-directory/winnux-welcome.conf")),
        QStringLiteral("en_US"));
    QVERIFY(!settings.setCurrentLocale(QStringLiteral("sv_SE")));
}

QTEST_MAIN(LanguageSettingsTest)
#include "tst_language_settings.moc"
