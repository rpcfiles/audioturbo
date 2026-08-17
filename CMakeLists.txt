cmake_minimum_required(VERSION 3.5)
project(audioturbo LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Include Windows resource file for native executable and file association icon embedding
if(WIN32)
    set(RC_FILE "app.rc")
endif()

add_executable(audioturbo WIN32 main.cpp ${RC_FILE})

set_target_properties(audioturbo PROPERTIES
    WIN32_EXECUTABLE TRUE
)