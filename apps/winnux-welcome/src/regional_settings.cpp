#include "regional_settings.h"

#include <KConfig>
#include <KConfigGroup>

#include <utility>

namespace Winnux
{

RegionalSettings::RegionalSettings(QString configPath, QString detectedRegion, QString detectedKeyboard)
    : m_configPath(std::move(configPath))
    , m_detectedRegion(resolveRegion(detectedRegion, QStringLiteral("US")))
    , m_detectedKeyboard(resolveKeyboard(detectedKeyboard, QStringLiteral("us")))
{
}

QString RegionalSettings::region() const
{
    KConfig config(m_configPath, KConfig::SimpleConfig);
    const KConfigGroup group(&config, QStringLiteral("Regional"));
    return resolveRegion(group.readEntry("Region", m_detectedRegion), m_detectedRegion);
}

QString RegionalSettings::keyboard() const
{
    KConfig config(m_configPath, KConfig::SimpleConfig);
    const KConfigGroup group(&config, QStringLiteral("Regional"));
    return resolveKeyboard(group.readEntry("Keyboard", m_detectedKeyboard), m_detectedKeyboard);
}

bool RegionalSettings::setRegion(const QString &region)
{
    const QString normalized = normalizeRegion(region);
    if (normalized.isEmpty()) {
        return false;
    }
    KConfig config(m_configPath, KConfig::SimpleConfig);
    KConfigGroup group(&config, QStringLiteral("Regional"));
    group.writeEntry("Region", normalized);
    return config.sync();
}

bool RegionalSettings::setKeyboard(const QString &keyboard)
{
    const QString normalized = normalizeKeyboard(keyboard);
    if (normalized.isEmpty()) {
        return false;
    }
    KConfig config(m_configPath, KConfig::SimpleConfig);
    KConfigGroup group(&config, QStringLiteral("Regional"));
    group.writeEntry("Keyboard", normalized);
    return config.sync();
}

QString RegionalSettings::resolveRegion(const QString &region, const QString &fallback)
{
    const QString normalized = normalizeRegion(region);
    if (!normalized.isEmpty()) {
        return normalized;
    }

    const QString normalizedFallback = fallback.trimmed().toUpper();
    return normalizedFallback == QStringLiteral("SE")
        ? normalizedFallback
        : QStringLiteral("US");
}

QString RegionalSettings::resolveKeyboard(const QString &keyboard, const QString &fallback)
{
    const QString normalized = normalizeKeyboard(keyboard);
    if (!normalized.isEmpty()) {
        return normalized;
    }

    const QString normalizedFallback = fallback.trimmed().toLower();
    return normalizedFallback == QStringLiteral("se")
        ? normalizedFallback
        : QStringLiteral("us");
}

QString RegionalSettings::normalizeRegion(const QString &region)
{
    const QString normalized = region.trimmed().toUpper();
    return normalized == QStringLiteral("US") || normalized == QStringLiteral("SE")
        ? normalized
        : QString{};
}

QString RegionalSettings::normalizeKeyboard(const QString &keyboard)
{
    const QString normalized = keyboard.trimmed().toLower();
    return normalized == QStringLiteral("us") || normalized == QStringLiteral("se")
        ? normalized
        : QString{};
}

}
