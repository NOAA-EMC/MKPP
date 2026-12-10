#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::carbon::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_thermal_table(const double Temp, double* __restrict__ thermal) {
  thermal[0] = Kokkos::exp(-1360.0/Temp);
  thermal[1] = Kokkos::exp(-1775.0/Temp);
}
}  // namespace mkpp::generated::carbon::detail
