cmake_minimum_required(VERSION 3.28)

project(WinnuxOS VERSION 0.1 LANGUAGES CXX)

set(CMAKE_AUTOMOC ON)

include(CTest)

if(BUILD_TESTING)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    add_test(
        NAME winnux-image.definition
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/image/test_image_definition.py
    )
    add_test(
        NAME winnux-boot.foundation-contract
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/boot/test_qemu_boot_definition.py
    )
    add_test(
        NAME winnux-image.desktop-definition
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/image/test_desktop_definition.py
    )
    add_test(
        NAME winnux-boot.graphical-smoke-contract
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/boot/test_graphical_smoke_definition.py
    )
    add_test(
        NAME winnux-image.tryable-desktop-definition
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/image/test_tryable_desktop_definition.py
    )
    add_test(
        NAME winnux-boot.plasma-session-smoke-contract
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_SOURCE_DIR}/tests/boot/test_plasma_session_smoke_definition.py
    )
endif()

add_subdirectory(apps/winnux-welcome)

if(BUILD_TESTING)
    find_package(Python3 REQUIRED COMPONENTS Interpreter)

    add_test(
        NAME winnux-repository.documentation-language
        COMMAND ${Python3_EXECUTABLE}
                ${CMAKE_CURRENT_SOURCE_DIR}/tests/repository/test_documentation_language.py
    )

    add_test(
        NAME winnux-repository.transparent-brand-assets
        COMMAND ${Python3_EXECUTABLE}
                ${CMAKE_CURRENT_SOURCE_DIR}/tests/repository/test_transparent_brand_assets.py
    )

    add_test(
        NAME winnux-repository.licensing-contract
        COMMAND ${Python3_EXECUTABLE}
                ${CMAKE_CURRENT_SOURCE_DIR}/tests/repository/test_licensing_contract.py
    )

    add_test(
        NAME winnux-repository.community-health
        COMMAND ${Python3_EXECUTABLE}
                ${CMAKE_CURRENT_SOURCE_DIR}/tests/repository/test_community_health.py
    )
endif()
