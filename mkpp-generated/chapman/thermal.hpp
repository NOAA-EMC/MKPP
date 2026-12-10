#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::chapman::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_thermal_table(const double Temp, double* __restrict__ thermal) {
}
}  // namespace mkpp::generated::chapman::detail
