#pragma once

#include <QString>

namespace Winnux
{

class RegionalSettings
{
public:
    RegionalSettings(QString configPath, QString detectedRegion, QString detectedKeyboard);

    [[nodiscard]] QString region() const;
    [[nodiscard]] QString keyboard() const;
    [[nodiscard]] bool setRegion(const QString &region);
    [[nodiscard]] bool setKeyboard(const QString &keyboard);

private:
    [[nodiscard]] static QString resolveRegion(const QString &region, const QString &fallback);
    [[nodiscard]] static QString resolveKeyboard(const QString &keyboard, const QString &fallback);
    [[nodiscard]] static QString normalizeRegion(const QString &region);
    [[nodiscard]] static QString normalizeKeyboard(const QString &keyboard);

    QString m_configPath;
    QString m_detectedRegion;
    QString m_detectedKeyboard;
};

}
