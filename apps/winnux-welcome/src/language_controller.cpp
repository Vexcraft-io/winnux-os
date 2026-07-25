#include "language_controller.h"

#include "locale_catalog.h"

#include <KLocalizedString>
#include <QLocale>
#include <QVariantMap>

#include <utility>

namespace Winnux
{

LanguageController::LanguageController(
    QString configPath,
    QString detectedLocale,
    RetranslateCallback retranslate,
    QObject *parent)
    : QObject(parent)
    , m_settings(std::move(configPath), std::move(detectedLocale))
    , m_currentLocale(m_settings.currentLocale())
    , m_retranslate(std::move(retranslate))
{
    applyActiveLanguage();
}

QString LanguageController::currentLocale() const
{
    return m_currentLocale;
}

QVariantList LanguageController::availableLanguages() const
{
    QVariantList languages;
    const QList<LocaleDescriptor> supportedLocales = LocaleCatalog::supportedLocales();
    languages.reserve(supportedLocales.size());
    for (const LocaleDescriptor &locale : supportedLocales) {
        languages.append(QVariantMap{
            {QStringLiteral("id"), locale.id},
            {QStringLiteral("name"), locale.nativeName},
        });
    }
    return languages;
}

bool LanguageController::selectLanguage(const QString &requestedLocale)
{
    const QString resolvedLocale = LocaleCatalog::normalizeSupported(requestedLocale);
    if (resolvedLocale.isEmpty()) {
        return false;
    }
    if (!m_settings.setCurrentLocale(resolvedLocale)) {
        return false;
    }
    if (resolvedLocale == m_currentLocale) {
        return true;
    }
    m_currentLocale = resolvedLocale;
    applyActiveLanguage();
    Q_EMIT currentLocaleChanged();

    if (m_retranslate) {
        m_retranslate();
    }
    return true;
}

void LanguageController::applyActiveLanguage() const
{
    QStringList languages{m_currentLocale};
    const QString languageCode = QLocale(m_currentLocale).bcp47Name().section(QLatin1Char('-'), 0, 0);
    if (!languageCode.isEmpty()) {
        languages.append(languageCode);
    }
    languages.append({QStringLiteral("en_US"), QStringLiteral("en")});
    languages.removeDuplicates();

    KLocalizedString::setLanguages(languages);
    QLocale::setDefault(QLocale(m_currentLocale));
}

}
