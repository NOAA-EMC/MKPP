#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprc99_mini::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp) {
  (void)thermal;  // shapes index the thermal table directly
  shared[0] = Kokkos::log(1.4e-18*state[12]*thermal[2]);
  shared[1] = Kokkos::pow(1.4e-18*state[12]*thermal[2] + 1.0, 2);
  shared[2] = Kokkos::pow(4.63414634146341e-18*state[12]*thermal[14] + 1.0, 2);
  shared[3] = Kokkos::log(1.24621148321367e-27*state[12]*thermal[6]*thermal[8]);
  shared[4] = Kokkos::pow(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0, 2);
}
}  // namespace mkpp::generated::saprc99_mini::detail
