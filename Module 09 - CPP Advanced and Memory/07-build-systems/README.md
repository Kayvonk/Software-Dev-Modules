# Build Systems

## What You'll Learn
- Why build systems exist and what problem they solve
- Make and Makefiles — the traditional approach
- CMake — the modern standard for C/C++ projects
- Out-of-source builds and build types (Debug vs Release)
- Libraries: static vs shared, and how to link them
- Finding external packages with `find_package`

## Explanation

A build system automates the process of turning source files into executable binaries. For a single `.cpp` file, you can run `g++ main.cpp -o main` manually. But real projects have dozens of source files, multiple libraries, platform-specific flags, debug and release configurations, tests, and installation steps. Doing this manually is error-prone and slow. A build system lets you describe *what* to build and *how*, and it handles the mechanics — including only recompiling files that have changed.

**Make** is the classic build tool. It reads a `Makefile` that lists rules: targets, their dependencies, and the commands to build them. When you run `make`, it checks timestamps — if a source file is newer than its compiled object, it recompiles; otherwise it skips. The `Makefile` format is powerful but fragile: the indentation must be tabs (not spaces), paths are manual, and cross-platform support is difficult.

**CMake** is the modern standard. Instead of writing the actual build commands, you write a `CMakeLists.txt` that describes your project at a higher level: "here are my source files, here's a library to link, here's the minimum C++ standard." CMake then *generates* the actual build files for your platform — a `Makefile` on Linux, a Visual Studio project on Windows, an Xcode project on macOS. This is called a *meta-build system*. CMake also handles out-of-source builds (keeping generated files separate from source), package finding, install rules, and testing via CTest.

## Key Concepts

```bash
# Basic Make workflow
make           # build everything (default target)
make clean     # remove built files
make -j4       # use 4 parallel jobs (faster)
make run       # custom target to build and run

# Simple Makefile
CC = gcc
CFLAGS = -Wall -Wextra -std=c17

all: main
main: main.c helper.c
	$(CC) $(CFLAGS) -o main main.c helper.c
clean:
	rm -f main
```

```bash
# CMake workflow (out-of-source build)
mkdir build && cd build
cmake ..                        # configure (generates Makefile or project files)
cmake --build .                 # compile
cmake --build . --target clean  # clean
cmake --install .               # install to system

# Different build types
cmake -DCMAKE_BUILD_TYPE=Debug   ..   # debug info, no optimization
cmake -DCMAKE_BUILD_TYPE=Release ..   # optimized, no debug info
```

```cmake
# Minimal CMakeLists.txt
cmake_minimum_required(VERSION 3.16)
project(MyApp LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(my_app main.cpp helper.cpp)
target_compile_options(my_app PRIVATE -Wall -Wextra)
```

```cmake
# Library and linking
add_library(my_lib STATIC src/lib.cpp)
target_include_directories(my_lib PUBLIC include/)

add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE my_lib)

# Finding external packages
find_package(OpenSSL REQUIRED)
target_link_libraries(my_app PRIVATE OpenSSL::SSL OpenSSL::Crypto)
```

```cmake
# Multiple targets, testing
add_executable(main_app main.cpp)
add_executable(tests test_math.cpp)

enable_testing()
add_test(NAME MathTests COMMAND tests)
```

## Common Mistakes

**Mistake 1: In-source builds — generating files in the source directory**
Running `cmake .` in the source directory mixes generated files with source files, making version control messy and difficult to clean. Always build out-of-source.

```bash
# WRONG: cmake in source directory — pollutes source tree
cd my_project
cmake .
make

# CORRECT: out-of-source build
cd my_project
mkdir build && cd build
cmake ..
make
```

**Mistake 2: Hardcoding paths in CMakeLists.txt**
Hardcoded absolute paths make the project non-portable. CMake variables like `CMAKE_CURRENT_SOURCE_DIR` and `CMAKE_CURRENT_BINARY_DIR` make paths relative and portable.

```cmake
# WRONG: hardcoded path
target_include_directories(myapp PRIVATE /home/user/project/include)

# CORRECT: CMake variables
target_include_directories(myapp PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
```

**Mistake 3: Using `include_directories` instead of `target_include_directories`**
Global `include_directories` applies to all targets in the directory and subdirectories — leaking into targets that don't need it. `target_include_directories` is scoped to one target.

```cmake
# WRONG: affects everything
include_directories(include/)

# CORRECT: scoped to one target
target_include_directories(my_lib PUBLIC include/)
```

## Try It

1. Create a project with three files: `main.cpp`, `math.h`, `math.cpp`. Write a Makefile that compiles them into separate object files (`math.o`) and links them. Verify that modifying only `math.cpp` triggers only its recompilation.

2. Convert the Makefile project to CMake. Create `CMakeLists.txt` with `add_executable`, `target_include_directories`, and `target_compile_options`. Build it out-of-source in a `build/` directory.

3. Add a `tests/test_math.cpp` to your CMake project. Use `enable_testing()`, `add_test()`, and `add_executable()` to create a test target. Run tests with `ctest` in the build directory.

## Summary

Build systems automate compilation, linking, and dependency tracking. Make uses `Makefile` rules with explicit commands. CMake is a meta-build system that generates native build files and supports multi-platform projects cleanly. Always use out-of-source builds with CMake. `add_library` creates reusable libraries; `target_link_libraries` connects targets. `target_include_directories` and `target_compile_options` scope configuration to specific targets. Use `find_package` for external dependencies. CMake's Debug and Release build types are configured at generate time with `-DCMAKE_BUILD_TYPE=`.
