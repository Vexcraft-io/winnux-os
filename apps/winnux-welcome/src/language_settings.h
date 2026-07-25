#pragma once

#include <QString>

namespace Winnux
{

class LanguageSettings
{
public:
    LanguageSettings(QString configPath, QString detectedLocale);

    [[nodiscard]] QString currentLocale() const;
    [[nodiscard]] bool setCurrentLocale(const QString &requestedLocale);

private:
    QString m_configPath;
    QString m_detectedLocale;
};

}
