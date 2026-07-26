#include "regional_settings.h"

#include <KConfig>
#include <KConfigGroup>
#include <QFile>
#include <QTemporaryDir>
#include <QTest>

class RegionalSettingsTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void persistsRegionAndKeyboardSeparately();
    void fallsBackToValidatedDetectionForCorruptValues();
    void rejectsUnsupportedSelections();
    void reportsPersistenceFailures();
};

void RegionalSettingsTest::persistsRegionAndKeyboardSeparately()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));

    {
        Winnux::RegionalSettings settings(configPath, QStringLiteral("US"), QStringLiteral("us"));
        QVERIFY(settings.setRegion(QStringLiteral("SE")));
        QVERIFY(settings.setKeyboard(QStringLiteral("se")));
    }

    Winnux::RegionalSettings restored(configPath, QStringLiteral("US"), QStringLiteral("us"));
    QCOMPARE(restored.region(), QStringLiteral("SE"));
    QCOMPARE(restored.keyboard(), QStringLiteral("se"));
}

void RegionalSettingsTest::fallsBackToValidatedDetectionForCorruptValues()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));

    KConfig config(configPath, KConfig::SimpleConfig);
    KConfigGroup group(&config, QStringLiteral("Regional"));
    group.writeEntry("Region", QStringLiteral("XX"));
    group.writeEntry("Keyboard", QStringLiteral("unknown-layout"));
    QVERIFY(config.sync());

    const Winnux::RegionalSettings settings(
        configPath,
        QStringLiteral("SE"),
        QStringLiteral("se"));
    QCOMPARE(settings.region(), QStringLiteral("SE"));
    QCOMPARE(settings.keyboard(), QStringLiteral("se"));
}

void RegionalSettingsTest::rejectsUnsupportedSelections()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    Winnux::RegionalSettings settings(configPath, QStringLiteral("US"), QStringLiteral("us"));
    QVERIFY(settings.setRegion(QStringLiteral("SE")));
    QVERIFY(settings.setKeyboard(QStringLiteral("se")));

    QVERIFY(!settings.setRegion(QStringLiteral("XX")));
    QVERIFY(!settings.setKeyboard(QStringLiteral("unknown-layout")));
    QCOMPARE(settings.region(), QStringLiteral("SE"));
    QCOMPARE(settings.keyboard(), QStringLiteral("se"));
}

void RegionalSettingsTest::reportsPersistenceFailures()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    QFile blocker(directory.filePath(QStringLiteral("not-a-directory")));
    QVERIFY(blocker.open(QIODevice::WriteOnly));
    blocker.close();
    Winnux::RegionalSettings settings(
        directory.filePath(QStringLiteral("not-a-directory/winnux-welcome.conf")),
        QStringLiteral("US"),
        QStringLiteral("us"));

    QVERIFY(!settings.setRegion(QStringLiteral("SE")));
    QVERIFY(!settings.setKeyboard(QStringLiteral("se")));
}

QTEST_GUILESS_MAIN(RegionalSettingsTest)
#include "tst_regional_settings.moc"
