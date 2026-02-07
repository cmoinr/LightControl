cmake_minimum_required(VERSION 3.15)
project(LightControlCore VERSION 1.0.0 LANGUAGES CXX)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Supress MSVC warnings about deprecated functions
if(MSVC)
    add_definitions(-D_CRT_SECURE_NO_WARNINGS)
endif()

# Source files
set(SOURCES
    src/dimmer_core.cpp
    src/overlay_manager.cpp
    src/gamma_manager.cpp
    src/monitor_utils.cpp
)

# Header files
set(HEADERS
    include/dimmer_core.h
    include/overlay_manager.h
    include/gamma_manager.h
    include/monitor_utils.h
)

# Create shared library (DLL)
add_library(LightControlCore SHARED ${SOURCES} ${HEADERS})

# Include directories
target_include_directories(LightControlCore PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/include
)

# Link Windows libraries
target_link_libraries(LightControlCore PRIVATE
    gdi32        # Graphics Device Interface - for gamma ramp
    user32       # User interface - for window management
    dwmapi       # Desktop Window Manager - for composition
)

# Define export macro
target_compile_definitions(LightControlCore PRIVATE
    DIMMER_CORE_EXPORTS
    UNICODE
    _UNICODE
)

# Compiler-specific settings
if(MSVC)
    # Enable warnings
    target_compile_options(LightControlCore PRIVATE
        /W4          # Warning level 4
        /WX-         # Don't treat warnings as errors
        /permissive- # Standards conformance
    )

    # Set runtime library
    set_property(TARGET LightControlCore PROPERTY
        MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>DLL"
    )
else()
    # GCC/Clang options
    target_compile_options(LightControlCore PRIVATE
        -Wall
        -Wextra
        -Wpedantic
    )
endif()

# Output directory configuration
set_target_properties(LightControlCore PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/Release"
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/Release"
    ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/Release"
)

# Set output name
set_target_properties(LightControlCore PROPERTIES
    OUTPUT_NAME "LightControlCore"
    DEBUG_POSTFIX "d"
)

# Installation rules (optional)
install(TARGETS LightControlCore
    RUNTIME DESTINATION bin
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
)

install(FILES ${HEADERS}
    DESTINATION include/lightcontrol
)

# Print configuration summary
message(STATUS "LightControl C++ Core Configuration:")
message(STATUS "  CMake version: ${CMAKE_VERSION}")
message(STATUS "  C++ standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "  Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "  Compiler: ${CMAKE_CXX_COMPILER_ID}")
message(STATUS "  Output directory: ${CMAKE_BINARY_DIR}/Release")
