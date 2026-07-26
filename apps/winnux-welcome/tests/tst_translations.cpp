#include <KLocalizedString>
#include <QTest>

#include <clocale>

class TranslationsTest : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void translatesWelcomeHeadingToSwedish();
};

void TranslationsTest::translatesWelcomeHeadingToSwedish()
{
    QVERIFY(std::setlocale(LC_ALL, "en_US.UTF-8") != nullptr);
    KLocalizedString::setApplicationDomain("winnux-welcome");
    KLocalizedString::addDomainLocaleDir("winnux-welcome", QStringLiteral(WINNUX_TEST_LOCALE_DIR));
    KLocalizedString::setLanguages({QStringLiteral("sv_SE"), QStringLiteral("sv")});

    const auto availableTranslations = KLocalizedString::availableApplicationTranslations();
    QVERIFY2(
        availableTranslations.contains(QStringLiteral("sv")),
        qPrintable(QStringLiteral("Available translations: %1").arg(
            QStringList(availableTranslations.begin(), availableTranslations.end()).join(QStringLiteral(", ")))));
    QCOMPARE(i18n("Welcome to Winnux"), QStringLiteral("Välkommen till Winnux"));
}

QTEST_MAIN(TranslationsTest)
#include "tst_translations.moc"
