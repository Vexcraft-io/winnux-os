cmake_minimum_required(VERSION 3.28)

project(WinnuxOS VERSION 0.1 LANGUAGES CXX)

set(CMAKE_AUTOMOC ON)

include(CTest)

add_subdirectory(apps/winnux-welcome)
