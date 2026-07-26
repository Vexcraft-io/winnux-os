#include "region_controller.h"

#include <QFile>
#include <QSignalSpy>
#include <QTemporaryDir>
#include <QTest>

class RegionControllerTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void changesRegionAndKeyboardIndependently();
    void rejectsUnsupportedSelectionsWithoutChangingState();
    void persistenceFailuresDoNotChangeState();
};

void RegionControllerTest::changesRegionAndKeyboardIndependently()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());

    Winnux::RegionController controller(
        directory.filePath(QStringLiteral("winnux-welcome.conf")),
        QStringLiteral("US"),
        QStringLiteral("us"));
    QSignalSpy regionSpy(&controller, &Winnux::RegionController::currentRegionChanged);
    QSignalSpy keyboardSpy(&controller, &Winnux::RegionController::currentKeyboardChanged);

    QVERIFY(controller.selectRegion(QStringLiteral("SE")));

    QCOMPARE(controller.currentRegion(), QStringLiteral("SE"));
    QCOMPARE(controller.currentKeyboard(), QStringLiteral("us"));
    QCOMPARE(regionSpy.count(), 1);
    QCOMPARE(keyboardSpy.count(), 0);
    QVERIFY(controller.numberPreview().contains(QLatin1Char(',')));

    QVERIFY(controller.selectKeyboard(QStringLiteral("se")));

    QCOMPARE(controller.currentKeyboard(), QStringLiteral("se"));
    QCOMPARE(keyboardSpy.count(), 1);
}

void RegionControllerTest::rejectsUnsupportedSelectionsWithoutChangingState()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    const QString configPath = directory.filePath(QStringLiteral("winnux-welcome.conf"));
    Winnux::RegionController controller(configPath, QStringLiteral("US"), QStringLiteral("us"));
    QSignalSpy regionSpy(&controller, &Winnux::RegionController::currentRegionChanged);
    QSignalSpy keyboardSpy(&controller, &Winnux::RegionController::currentKeyboardChanged);

    QVERIFY(!controller.selectRegion(QStringLiteral("XX")));
    QVERIFY(!controller.selectKeyboard(QStringLiteral("unknown-layout")));
    QCOMPARE(controller.currentRegion(), QStringLiteral("US"));
    QCOMPARE(controller.currentKeyboard(), QStringLiteral("us"));
    QCOMPARE(regionSpy.count(), 0);
    QCOMPARE(keyboardSpy.count(), 0);
    QVERIFY(!QFile::exists(configPath));
}

void RegionControllerTest::persistenceFailuresDoNotChangeState()
{
    QTemporaryDir directory;
    QVERIFY(directory.isValid());
    QFile blocker(directory.filePath(QStringLiteral("not-a-directory")));
    QVERIFY(blocker.open(QIODevice::WriteOnly));
    blocker.close();
    Winnux::RegionController controller(
        directory.filePath(QStringLiteral("not-a-directory/winnux-welcome.conf")),
        QStringLiteral("US"),
        QStringLiteral("us"));
    QSignalSpy regionSpy(&controller, &Winnux::RegionController::currentRegionChanged);
    QSignalSpy keyboardSpy(&controller, &Winnux::RegionController::currentKeyboardChanged);

    QVERIFY(!controller.selectRegion(QStringLiteral("SE")));
    QVERIFY(!controller.selectKeyboard(QStringLiteral("se")));
    QCOMPARE(controller.currentRegion(), QStringLiteral("US"));
    QCOMPARE(controller.currentKeyboard(), QStringLiteral("us"));
    QCOMPARE(regionSpy.count(), 0);
    QCOMPARE(keyboardSpy.count(), 0);
}

QTEST_GUILESS_MAIN(RegionControllerTest)
#include "tst_region_controller.moc"
