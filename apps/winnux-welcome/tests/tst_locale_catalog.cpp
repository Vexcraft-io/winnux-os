#include "locale_catalog.h"

#include <QTest>

class LocaleCatalogTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void offersInitialLanguagesUsingNativeNames();
    void fallsBackToEnglishForUnsupportedLocale();
    void resolvesSupportedLocaleForms_data();
    void resolvesSupportedLocaleForms();
};

void LocaleCatalogTest::offersInitialLanguagesUsingNativeNames()
{
    const auto locales = Winnux::LocaleCatalog::supportedLocales();

    QCOMPARE(locales.size(), 2);
    QCOMPARE(locales.at(0).id, QStringLiteral("en_US"));
    QCOMPARE(locales.at(0).nativeName, QStringLiteral("English"));
    QCOMPARE(locales.at(1).id, QStringLiteral("sv_SE"));
    QCOMPARE(locales.at(1).nativeName, QStringLiteral("Svenska"));
}

void LocaleCatalogTest::fallsBackToEnglishForUnsupportedLocale()
{
    QCOMPARE(Winnux::LocaleCatalog::resolve(QStringLiteral("de_DE")), QStringLiteral("en_US"));
}

void LocaleCatalogTest::resolvesSupportedLocaleForms_data()
{
    QTest::addColumn<QString>("requestedLocale");

    QTest::newRow("language only") << QStringLiteral("sv");
    QTest::newRow("BCP 47") << QStringLiteral("sv-SE");
    QTest::newRow("POSIX locale") << QStringLiteral("sv_SE");
}

void LocaleCatalogTest::resolvesSupportedLocaleForms()
{
    QFETCH(QString, requestedLocale);

    QCOMPARE(Winnux::LocaleCatalog::resolve(requestedLocale), QStringLiteral("sv_SE"));
}

QTEST_MAIN(LocaleCatalogTest)
#include "tst_locale_catalog.moc"
