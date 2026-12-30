cmake_minimum_required(VERSION 3.20)
project(neoncore-decoration LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(ECM REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
find_package(Qt6 REQUIRED COMPONENTS Core Gui)
find_package(KF6 REQUIRED COMPONENTS CoreAddons)
find_package(KDecoration3 REQUIRED)

# shared frame geometry/painting, also used by the offline test renderer
add_library(neoncoreframe STATIC src/frame.cpp)
set_target_properties(neoncoreframe PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_link_libraries(neoncoreframe PUBLIC Qt6::Gui)

add_library(org.neoncore.decoration MODULE src/plugin.cpp src/decoration.cpp src/button.cpp)
target_link_libraries(org.neoncore.decoration PRIVATE neoncoreframe KDecoration3::KDecoration KF6::CoreAddons Qt6::Gui)
set_target_properties(org.neoncore.decoration PROPERTIES PREFIX "")

add_executable(neoncore-testrender src/testrender.cpp)
target_link_libraries(neoncore-testrender PRIVATE neoncoreframe Qt6::Gui)
