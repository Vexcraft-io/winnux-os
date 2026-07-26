#pragma once

#include "regional_settings.h"

#include <QLocale>
#include <QObject>
#include <QString>

namespace Winnux
{

class RegionController : public QObject
{
    Q_OBJECT
    Q_PROPERTY(QString currentRegion READ currentRegion NOTIFY currentRegionChanged)
    Q_PROPERTY(QString currentKeyboard READ currentKeyboard NOTIFY currentKeyboardChanged)
    Q_PROPERTY(QString datePreview READ datePreview NOTIFY currentRegionChanged)
    Q_PROPERTY(QString numberPreview READ numberPreview NOTIFY currentRegionChanged)

public:
    RegionController(
        QString configPath,
        QString detectedRegion,
        QString detectedKeyboard,
        QObject *parent = nullptr);

    [[nodiscard]] QString currentRegion() const;
    [[nodiscard]] QString currentKeyboard() const;
    [[nodiscard]] QString datePreview() const;
    [[nodiscard]] QString numberPreview() const;

    Q_INVOKABLE bool selectRegion(const QString &region);
    Q_INVOKABLE bool selectKeyboard(const QString &keyboard);

Q_SIGNALS:
    void currentRegionChanged();
    void currentKeyboardChanged();

private:
    [[nodiscard]] QLocale previewLocale() const;

    RegionalSettings m_settings;
    QString m_currentRegion;
    QString m_currentKeyboard;
};

}
