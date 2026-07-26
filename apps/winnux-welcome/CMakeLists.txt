find_package(Qt6 6.8 REQUIRED COMPONENTS Core Gui Qml Quick)
find_package(KF6Config 6.8 REQUIRED)
find_package(KF6I18n 6.8 REQUIRED)
find_package(Gettext REQUIRED)

qt_policy(SET QTP0001 NEW)
qt_policy(SET QTP0004 NEW)

set(WINNUX_WELCOME_LOCALE_DIR ${CMAKE_CURRENT_BINARY_DIR}/locale)
set(WINNUX_WELCOME_SV_CATALOG
    ${WINNUX_WELCOME_LOCALE_DIR}/sv/LC_MESSAGES/winnux-welcome.mo
)

add_custom_command(
    OUTPUT ${WINNUX_WELCOME_SV_CATALOG}
    COMMAND ${CMAKE_COMMAND} -E make_directory
        ${WINNUX_WELCOME_LOCALE_DIR}/sv/LC_MESSAGES
    COMMAND ${GETTEXT_MSGFMT_EXECUTABLE}
        --check
        --check-format
        --output-file=${WINNUX_WELCOME_SV_CATALOG}
        ${CMAKE_CURRENT_SOURCE_DIR}/po/sv/winnux-welcome.po
    DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/po/sv/winnux-welcome.po
    VERBATIM
)

add_custom_target(winnux-welcome-translations ALL
    DEPENDS ${WINNUX_WELCOME_SV_CATALOG}
)

qt_add_executable(winnux-welcome
    src/main.cpp
    src/language_controller.cpp
    src/language_settings.cpp
    src/region_controller.cpp
    src/regional_settings.cpp
)

target_include_directories(winnux-welcome PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/src
)

set_source_files_properties(qml/Main.qml PROPERTIES
    QT_RESOURCE_ALIAS Main.qml
)
qt_add_qml_module(winnux-welcome
    URI org.winnux.welcome
    VERSION 1.0
    NO_IMPORT_SCAN
    QML_FILES qml/Main.qml
)

set(WINNUX_WELCOME_LOGO_DARK
    ${PROJECT_SOURCE_DIR}/assets/brand/transparent/logo/winnux-logo-primary-transparent.png
)
set(WINNUX_WELCOME_LOGO_LIGHT
    ${PROJECT_SOURCE_DIR}/assets/brand/transparent/logo/winnux-logo-primary-light-transparent.png
)
set_source_files_properties(${WINNUX_WELCOME_LOGO_DARK} PROPERTIES
    QT_RESOURCE_ALIAS winnux-logo-primary-transparent.png
)
set_source_files_properties(${WINNUX_WELCOME_LOGO_LIGHT} PROPERTIES
    QT_RESOURCE_ALIAS winnux-logo-primary-light-transparent.png
)
qt_add_resources(winnux-welcome winnux-welcome-brand
    PREFIX /winnux/brand
    FILES
        ${WINNUX_WELCOME_LOGO_DARK}
        ${WINNUX_WELCOME_LOGO_LIGHT}
)

target_link_libraries(winnux-welcome PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Qml
    Qt6::Quick
    KF6::ConfigCore
    KF6::I18n
    KF6::I18nQml
)

add_dependencies(winnux-welcome winnux-welcome-translations)

include(GNUInstallDirs)
install(TARGETS winnux-welcome
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)
install(FILES ${WINNUX_WELCOME_SV_CATALOG}
    DESTINATION ${CMAKE_INSTALL_DATADIR}/locale/sv/LC_MESSAGES
)
install(FILES org.winnux.welcome.desktop
    DESTINATION ${CMAKE_INSTALL_DATADIR}/applications
)
foreach(WINNUX_ICON_SIZE IN ITEMS 64 128 256 512)
    install(
        FILES
            ${PROJECT_SOURCE_DIR}/assets/brand/transparent/icons/winnux-os-app-icon-transparent-${WINNUX_ICON_SIZE}x${WINNUX_ICON_SIZE}.png
        DESTINATION
            ${CMAKE_INSTALL_DATADIR}/icons/hicolor/${WINNUX_ICON_SIZE}x${WINNUX_ICON_SIZE}/apps
        RENAME org.winnux.welcome.png
    )
endforeach()

if(BUILD_TESTING)
    add_subdirectory(tests)
endif()
