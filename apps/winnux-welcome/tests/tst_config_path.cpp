#include "config_path.h"

#include <QTest>

class ConfigPathTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void rejectsEmptyBasePath();
    void appendsWinnuxToValidBasePath();
};

void ConfigPathTest::rejectsEmptyBasePath()
{
    QVERIFY(Winnux::configDirectoryForBase({}).isEmpty());
}

void ConfigPathTest::appendsWinnuxToValidBasePath()
{
    QCOMPARE(
        Winnux::configDirectoryForBase(QStringLiteral("/tmp/config")),
        QStringLiteral("/tmp/config/winnux"));
}

QTEST_GUILESS_MAIN(ConfigPathTest)
#include "tst_config_path.moc"
