#include "language_settings.h"

#include "locale_catalog.h"

#include <KConfig>
#include <KConfigGroup>

#include <utility>

namespace Winnux
{

LanguageSettings::LanguageSettings(QString configPath, QString detectedLocale)
    : m_configPath(std::move(configPath))
    , m_detectedLocale(LocaleCatalog::resolve(detectedLocale))
{
}

QString LanguageSettings::currentLocale() const
{
    KConfig config(m_configPath, KConfig::SimpleConfig);
    const KConfigGroup localeGroup(&config, QStringLiteral("Locale"));
    const QString persistedLocale = LocaleCatalog::normalizeSupported(
        localeGroup.readEntry("Language", m_detectedLocale));
    return persistedLocale.isEmpty() ? m_detectedLocale : persistedLocale;
}

bool LanguageSettings::setCurrentLocale(const QString &requestedLocale)
{
    const QString locale = LocaleCatalog::normalizeSupported(requestedLocale);
    if (locale.isEmpty()) {
        return false;
    }

    KConfig config(m_configPath, KConfig::SimpleConfig);
    KConfigGroup localeGroup(&config, QStringLiteral("Locale"));
    localeGroup.writeEntry("Language", locale);
    return config.sync();
}

}
