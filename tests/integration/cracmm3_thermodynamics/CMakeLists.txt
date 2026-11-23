cmake_minimum_required(VERSION 3.24)
project(cracmm3_thermodynamics_check LANGUAGES CXX)

find_package(Kokkos REQUIRED)
set(MKPP_ISORROPIA_INCLUDE_DIR
    ""
    CACHE PATH "Pinned ISORROPIA-Lite include directory")
set(MKPP_ISORROPIA_LIBRARY
    ""
    CACHE FILEPATH "Pinned ISORROPIA-Lite library")
if(NOT EXISTS "${MKPP_ISORROPIA_INCLUDE_DIR}/Isorropia/Isorropia.h" OR NOT EXISTS
                                                                       "${MKPP_ISORROPIA_LIBRARY}")
  message(FATAL_ERROR "Set MKPP_ISORROPIA_INCLUDE_DIR and MKPP_ISORROPIA_LIBRARY")
endif()
add_executable(cracmm3_thermodynamics_smoke smoke.cpp)
target_compile_features(cracmm3_thermodynamics_smoke PRIVATE cxx_std_17)
target_include_directories(
  cracmm3_thermodynamics_smoke PRIVATE "${CMAKE_CURRENT_LIST_DIR}/../../../src/mkpp_host/include"
                                       "${MKPP_ISORROPIA_INCLUDE_DIR}")
target_link_libraries(cracmm3_thermodynamics_smoke PRIVATE "${MKPP_ISORROPIA_LIBRARY}"
                                                           Kokkos::kokkos)
enable_testing()
add_test(NAME cracmm3_thermodynamics_smoke COMMAND cracmm3_thermodynamics_smoke)
