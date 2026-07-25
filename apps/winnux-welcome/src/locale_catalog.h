#pragma once

#include <QList>
#include <QLocale>
#include <QString>

namespace Winnux
{

struct LocaleDescriptor
{
    QString id;
    QString nativeName;
};

class LocaleCatalog
{
public:
    [[nodiscard]] static QList<LocaleDescriptor> supportedLocales()
    {
        return {
            {QStringLiteral("en_US"), QStringLiteral("English")},
            {QStringLiteral("sv_SE"), QStringLiteral("Svenska")},
        };
    }

    [[nodiscard]] static QString resolve(const QString &requestedLocale)
    {
        const QString supportedLocale = normalizeSupported(requestedLocale);
        return supportedLocale.isEmpty() ? QStringLiteral("en_US") : supportedLocale;
    }

    [[nodiscard]] static QString normalizeSupported(const QString &requestedLocale)
    {
        const QLocale locale(requestedLocale.trimmed());
        if (locale.language() == QLocale::Swedish) {
            return QStringLiteral("sv_SE");
        }
        if (locale.language() == QLocale::English) {
            return QStringLiteral("en_US");
        }

        return {};
    }
};

}
