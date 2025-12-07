cmake_minimum_required(VERSION 3.20)
project(DataQualityScanner VERSION 1.0.0 LANGUAGES CXX)

# Set C++ standard
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Compiler flags for optimization
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -Wextra -O3 -march=native")

# Find required packages
find_package(Threads REQUIRED)
find_package(Boost REQUIRED COMPONENTS system thread)

# Include directories
include_directories(
    ${CMAKE_SOURCE_DIR}/include
    ${Boost_INCLUDE_DIRS}
)

# Source files
set(SOURCES
    src/main.cpp
    src/scanner.cpp
    src/validator.cpp
    src/schema_checker.cpp
    src/http_server.cpp
)

# Header files
set(HEADERS
    include/scanner.hpp
    include/validator.hpp
    include/schema_checker.hpp
    include/http_server.hpp
)

# Create executable
add_executable(scanner-service ${SOURCES})

# Link libraries
target_link_libraries(scanner-service
    ${CMAKE_THREAD_LIBS_INIT}
    ${Boost_LIBRARIES}
)

# Installation
install(TARGETS scanner-service DESTINATION bin)
