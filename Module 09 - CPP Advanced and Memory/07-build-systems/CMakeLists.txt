cmake_minimum_required(VERSION 3.16)

# Project declaration
project(BuildSystemsDemo
    VERSION 1.0.0
    DESCRIPTION "Module 09 - Build Systems lesson"
    LANGUAGES CXX
)

# Require C++17
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)   # Use -std=c++17, not -std=gnu++17

# Enable compile commands (useful for IDE/clang tools)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# ===========================================================================
# COMPILER FLAGS
# ===========================================================================

# Common warning flags — applied to all targets
add_compile_options(
    -Wall
    -Wextra
    -Wpedantic
    -Wshadow
    -Wno-unused-parameter   # suppress "unused parameter" warnings for demos
)

# Debug vs Release configuration
# Build type is set at configure time: cmake -DCMAKE_BUILD_TYPE=Debug ..
if(CMAKE_BUILD_TYPE STREQUAL "Debug")
    add_compile_options(-g -O0)          # debug info, no optimization
    add_compile_definitions(DEBUG_BUILD) # define DEBUG_BUILD macro
elseif(CMAKE_BUILD_TYPE STREQUAL "Release")
    add_compile_options(-O3 -DNDEBUG)    # maximum optimization
endif()

message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ standard: ${CMAKE_CXX_STANDARD}")

# ===========================================================================
# BUILDING A STATIC LIBRARY
#
# A library packages reusable code that can be linked into multiple executables.
# STATIC: code is copied directly into each executable (no .so/.dll at runtime)
# SHARED: code is in a .so/.dll, loaded at runtime (smaller executables)
# ===========================================================================

# Create a static library from math_utils.cpp
# (We create the source file programmatically via CMake for demo purposes)

# Write a simple math_utils.cpp at configure time for demonstration
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/math_utils.cpp"
"#include \"math_utils.h\"
#include <stdexcept>

namespace mathutils {

double safe_divide(double a, double b) {
    if (b == 0.0) throw std::invalid_argument(\"Division by zero\");
    return a / b;
}

long long factorial(int n) {
    if (n < 0) throw std::invalid_argument(\"Factorial of negative number\");
    if (n > 20) throw std::overflow_error(\"Factorial too large for long long\");
    long long result = 1;
    for (int i = 2; i <= n; i++) result *= i;
    return result;
}

bool is_prime(int n) {
    if (n < 2) return false;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) return false;
    }
    return true;
}

} // namespace mathutils
")

file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/math_utils.h"
"#pragma once
#include <stdexcept>

namespace mathutils {
    double    safe_divide(double a, double b);
    long long factorial(int n);
    bool      is_prime(int n);
} // namespace mathutils
")

# Declare the library target
add_library(math_utils STATIC
    "${CMAKE_CURRENT_BINARY_DIR}/math_utils.cpp"
)

# Tell consumers where to find the headers
target_include_directories(math_utils PUBLIC
    "${CMAKE_CURRENT_BINARY_DIR}"
)

# ===========================================================================
# BUILDING AN EXECUTABLE
# ===========================================================================

add_executable(build_demo main.cpp)

# Link the executable against our library
# PUBLIC/PRIVATE/INTERFACE propagation:
#   PRIVATE:   only build_demo links math_utils
#   PUBLIC:    build_demo AND anyone linking build_demo links math_utils
#   INTERFACE: only consumers of build_demo link math_utils (not build_demo itself)
target_link_libraries(build_demo PRIVATE math_utils)

# ===========================================================================
# FINDING EXTERNAL PACKAGES
#
# CMake has built-in finders for many libraries.
# find_package(Threads) finds the platform's threading library.
# ===========================================================================
find_package(Threads REQUIRED)
target_link_libraries(build_demo PRIVATE Threads::Threads)

# ===========================================================================
# INSTALL RULES (what happens when you run: cmake --install .)
# ===========================================================================
install(TARGETS build_demo DESTINATION bin)
install(TARGETS math_utils DESTINATION lib)
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/math_utils.h" DESTINATION include)

# ===========================================================================
# OPTIONAL: Enable testing with CTest
# ===========================================================================
# enable_testing()
# add_executable(test_math test_math.cpp)
# target_link_libraries(test_math PRIVATE math_utils)
# add_test(NAME MathTest COMMAND test_math)

# ===========================================================================
# PRINT SUMMARY
# ===========================================================================
message(STATUS "")
message(STATUS "=== Build Configuration ===")
message(STATUS "Project:   ${PROJECT_NAME} v${PROJECT_VERSION}")
message(STATUS "Compiler:  ${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}")
message(STATUS "System:    ${CMAKE_SYSTEM_NAME}")
message(STATUS "===========================")
message(STATUS "")
