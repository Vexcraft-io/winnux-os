find_package(Python3 REQUIRED COMPONENTS Interpreter)
find_package(Qt6 6.8 REQUIRED COMPONENTS Test)

qt_add_executable(tst_config_path
    tst_config_path.cpp
)

target_include_directories(tst_config_path PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_config_path PRIVATE
    Qt6::Core
    Qt6::Test
)

add_test(NAME winnux-welcome.config-path COMMAND tst_config_path)

qt_add_executable(tst_locale_catalog
    tst_locale_catalog.cpp
)

target_include_directories(tst_locale_catalog PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_locale_catalog PRIVATE
    Qt6::Core
    Qt6::Test
)

add_test(NAME winnux-welcome.locale-catalog COMMAND tst_locale_catalog)

qt_add_executable(tst_language_settings
    tst_language_settings.cpp
    ../src/language_settings.cpp
)

target_include_directories(tst_language_settings PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_language_settings PRIVATE
    Qt6::Core
    Qt6::Test
    KF6::ConfigCore
)

add_test(NAME winnux-welcome.language-settings COMMAND tst_language_settings)

qt_add_executable(tst_regional_settings
    tst_regional_settings.cpp
    ../src/regional_settings.cpp
)

target_include_directories(tst_regional_settings PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_regional_settings PRIVATE
    Qt6::Core
    Qt6::Test
    KF6::ConfigCore
)

add_test(NAME winnux-welcome.regional-settings COMMAND tst_regional_settings)

qt_add_executable(tst_region_controller
    tst_region_controller.cpp
    ../src/region_controller.cpp
    ../src/regional_settings.cpp
)

target_include_directories(tst_region_controller PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_region_controller PRIVATE
    Qt6::Core
    Qt6::Test
    KF6::ConfigCore
)

add_test(NAME winnux-welcome.region-controller COMMAND tst_region_controller)

qt_add_executable(tst_language_controller
    tst_language_controller.cpp
    ../src/language_controller.cpp
    ../src/language_settings.cpp
)

target_include_directories(tst_language_controller PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_link_libraries(tst_language_controller PRIVATE
    Qt6::Core
    Qt6::Test
    KF6::ConfigCore
    KF6::I18n
)

add_test(NAME winnux-welcome.language-controller COMMAND tst_language_controller)

qt_add_executable(tst_translations
    tst_translations.cpp
)

add_dependencies(tst_translations winnux-welcome-translations)

target_compile_definitions(tst_translations PRIVATE
    WINNUX_TEST_LOCALE_DIR="${WINNUX_WELCOME_LOCALE_DIR}"
)

target_link_libraries(tst_translations PRIVATE
    Qt6::Core
    Qt6::Test
    KF6::I18n
)

add_test(NAME winnux-welcome.translations COMMAND tst_translations)

add_test(
    NAME winnux-welcome.translation-coverage
    COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/check_translation_coverage.py
        ${CMAKE_CURRENT_SOURCE_DIR}/../qml/Main.qml
        ${CMAKE_CURRENT_SOURCE_DIR}/../po/sv/winnux-welcome.po
)

add_test(
    NAME winnux-welcome.translation-coverage-rejects-fuzzy
    COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/test_translation_coverage.py
        ${CMAKE_CURRENT_SOURCE_DIR}/check_translation_coverage.py
)

qt_add_executable(tst_welcome_ui
    tst_welcome_ui.cpp
    ../src/language_controller.cpp
    ../src/language_settings.cpp
    ../src/region_controller.cpp
    ../src/regional_settings.cpp
)

target_include_directories(tst_welcome_ui PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/../src
)

target_compile_definitions(tst_welcome_ui PRIVATE
    WINNUX_TEST_LOCALE_DIR="${WINNUX_WELCOME_LOCALE_DIR}"
    WINNUX_WELCOME_QML="${CMAKE_CURRENT_SOURCE_DIR}/../qml/Main.qml"
)

set_source_files_properties(${WINNUX_WELCOME_LOGO_DARK} PROPERTIES
    QT_RESOURCE_ALIAS winnux-logo-primary-transparent.png
)
set_source_files_properties(${WINNUX_WELCOME_LOGO_LIGHT} PROPERTIES
    QT_RESOURCE_ALIAS winnux-logo-primary-light-transparent.png
)
qt_add_resources(tst_welcome_ui winnux-welcome-test-brand
    PREFIX /winnux/brand
    FILES
        ${WINNUX_WELCOME_LOGO_DARK}
        ${WINNUX_WELCOME_LOGO_LIGHT}
)

target_link_libraries(tst_welcome_ui PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Qml
    Qt6::Quick
    Qt6::Test
    KF6::ConfigCore
    KF6::I18n
    KF6::I18nQml
)

add_dependencies(tst_welcome_ui winnux-welcome-translations)

add_test(NAME winnux-welcome.ui COMMAND tst_welcome_ui)
set_tests_properties(winnux-welcome.ui PROPERTIES
    ENVIRONMENT "QT_QPA_PLATFORM=offscreen"
)

add_test(
    NAME winnux-welcome.executable-smoke
    COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/run_executable_smoke.py
        $<TARGET_FILE:winnux-welcome>
)
set_tests_properties(winnux-welcome.executable-smoke PROPERTIES
    ENVIRONMENT "QT_QPA_PLATFORM=offscreen"
)

add_test(
    NAME winnux-welcome.install-tree
    COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/check_install_tree.py
        ${CMAKE_BINARY_DIR}
        ${CMAKE_CURRENT_BINARY_DIR}/install-root
)
set_tests_properties(winnux-welcome.install-tree PROPERTIES RUN_SERIAL TRUE)

add_test(
    NAME winnux-welcome.production-configure
    COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/check_production_configure.py
        ${PROJECT_SOURCE_DIR}
        ${CMAKE_BINARY_DIR}
)
