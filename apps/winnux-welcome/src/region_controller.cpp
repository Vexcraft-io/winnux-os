#include "region_controller.h"

#include <QDate>
#include <QLocale>

#include <utility>

namespace Winnux
{

RegionController::RegionController(
    QString configPath,
    QString detectedRegion,
    QString detectedKeyboard,
    QObject *parent)
    : QObject(parent)
    , m_settings(std::move(configPath), std::move(detectedRegion), std::move(detectedKeyboard))
    , m_currentRegion(m_settings.region())
    , m_currentKeyboard(m_settings.keyboard())
{
}

QString RegionController::currentRegion() const
{
    return m_currentRegion;
}

QString RegionController::currentKeyboard() const
{
    return m_currentKeyboard;
}

QString RegionController::datePreview() const
{
    return previewLocale().toString(QDate(2000, 12, 31), QLocale::ShortFormat);
}

QString RegionController::numberPreview() const
{
    return previewLocale().toString(1234567.89, 'f', 2);
}

bool RegionController::selectRegion(const QString &region)
{
    if (!m_settings.setRegion(region)) {
        return false;
    }
    const QString selectedRegion = m_settings.region();
    if (selectedRegion == m_currentRegion) {
        return true;
    }

    m_currentRegion = selectedRegion;
    Q_EMIT currentRegionChanged();
    return true;
}

bool RegionController::selectKeyboard(const QString &keyboard)
{
    if (!m_settings.setKeyboard(keyboard)) {
        return false;
    }
    const QString selectedKeyboard = m_settings.keyboard();
    if (selectedKeyboard == m_currentKeyboard) {
        return true;
    }

    m_currentKeyboard = selectedKeyboard;
    Q_EMIT currentKeyboardChanged();
    return true;
}

QLocale RegionController::previewLocale() const
{
    if (m_currentRegion == QStringLiteral("SE")) {
        return QLocale(QLocale::Swedish, QLocale::Sweden);
    }
    return QLocale(QLocale::English, QLocale::UnitedStates);
}

}
