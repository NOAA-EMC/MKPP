cmake_minimum_required(VERSION 3.24)
project(cracmm3_smoke LANGUAGES CXX)

find_package(Kokkos 5.1.1 REQUIRED)
set(MKPP_CRACMM3_GENERATED_DIR
    ""
    CACHE PATH "MKPP CLI output with CRACMM3 diagnostic subset host artifacts")
if(NOT EXISTS "${MKPP_CRACMM3_GENERATED_DIR}/mkpp_c_api.cpp")
  message(
    FATAL_ERROR
      "Generate the CRACMM3 diagnostic subset with --host-api and set MKPP_CRACMM3_GENERATED_DIR")
endif()

set(MKPP_CRACMM3_MECHANISM
    "cracmm3_gas_subset"
    CACHE STRING "Generated diagnostic subset mechanism ID")

set(mkpp_root "${CMAKE_CURRENT_LIST_DIR}/../../..")
include("${mkpp_root}/src/mkpp_host/cmake/MKPPCompiledMechanism.cmake")
mkpp_add_compiled_mechanism(cracmm3 "${MKPP_CRACMM3_GENERATED_DIR}" "${MKPP_CRACMM3_MECHANISM}")
add_executable(cracmm3_native_smoke smoke.cpp "${MKPP_CRACMM3_GENERATED_DIR}/mkpp_c_api.cpp")
target_include_directories(cracmm3_native_smoke PRIVATE "${MKPP_CRACMM3_GENERATED_DIR}"
                                                        "${mkpp_root}/src/mkpp_host/include")
target_link_libraries(cracmm3_native_smoke PRIVATE cracmm3)
if(MKPP_CRACMM3_MECHANISM MATCHES "^cracmm3_multiphase")
  target_compile_definitions(cracmm3_native_smoke PRIVATE MKPP_EXPECT_CRACMM3_AEROSOL)
endif()

enable_testing()
add_test(NAME cracmm3_native_smoke COMMAND cracmm3_native_smoke)

set(MKPP_CRACMM3_PACKED_RATES
    ""
    CACHE FILEPATH "Optional packed one-cell CRACMM3 provider fixture")
if(MKPP_CRACMM3_PACKED_RATES)
  if(NOT MKPP_CRACMM3_MECHANISM STREQUAL "cracmm3_multiphase")
    message(FATAL_ERROR "Packed provider validation requires cracmm3_multiphase")
  endif()
  add_test(NAME cracmm3_native_packed_rates COMMAND cracmm3_native_smoke
                                                    "${MKPP_CRACMM3_PACKED_RATES}")
endif()

set(MKPP_CRACMM3_TRAJECTORY
    ""
    CACHE FILEPATH "Optional standalone CMAQ reference trajectory")
if(MKPP_CRACMM3_TRAJECTORY)
  if(NOT MKPP_CRACMM3_MECHANISM STREQUAL "cracmm3_multiphase")
    message(FATAL_ERROR "Trajectory validation requires cracmm3_multiphase")
  endif()
  add_executable(cracmm3_native_trajectory trajectory.cpp
                                           "${MKPP_CRACMM3_GENERATED_DIR}/mkpp_c_api.cpp")
  target_include_directories(cracmm3_native_trajectory PRIVATE "${MKPP_CRACMM3_GENERATED_DIR}"
                                                               "${mkpp_root}/src/mkpp_host/include")
  target_link_libraries(cracmm3_native_trajectory PRIVATE cracmm3)
  add_test(NAME cracmm3_native_trajectory COMMAND cracmm3_native_trajectory
                                                  "${MKPP_CRACMM3_TRAJECTORY}")
endif()
