#pragma once

#include "language_settings.h"

#include <QObject>
#include <QString>
#include <QVariantList>

#include <functional>

namespace Winnux
{

class LanguageController : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString currentLocale READ currentLocale NOTIFY currentLocaleChanged)
    Q_PROPERTY(QVariantList availableLanguages READ availableLanguages CONSTANT)

public:
    using RetranslateCallback = std::function<void()>;

    LanguageController(
        QString configPath,
        QString detectedLocale,
        RetranslateCallback retranslate,
        QObject *parent = nullptr);

    [[nodiscard]] QString currentLocale() const;
    [[nodiscard]] QVariantList availableLanguages() const;
    Q_INVOKABLE bool selectLanguage(const QString &requestedLocale);

Q_SIGNALS:
    void currentLocaleChanged();

private:
    void applyActiveLanguage() const;

    LanguageSettings m_settings;
    QString m_currentLocale;
    RetranslateCallback m_retranslate;
};

}
