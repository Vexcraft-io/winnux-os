#pragma once

#include <QDir>
#include <QString>

namespace Winnux
{

[[nodiscard]] inline QString configDirectoryForBase(const QString &baseDirectory)
{
    if (baseDirectory.isEmpty()) {
        return {};
    }
    return QDir(baseDirectory).filePath(QStringLiteral("winnux"));
}

}