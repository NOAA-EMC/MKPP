#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::gocart::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp, const double CLW) {
  (void)thermal;  // shapes index the thermal table directly
  shared[0] = Kokkos::pow(100000000.0*CLW - 100.0, 2);
  shared[1] = Kokkos::pow(state[4] + state[5] + 1e-30, 2);
  shared[2] = Kokkos::pow((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 20.0, 2);
  shared[3] = Kokkos::pow((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0, 2);
  shared[4] = Kokkos::pow(-state[20] + state[21] + state[22] - state[23] - state[24] - state[25] - 2*state[4] - 2*state[5], 2);
}
}  // namespace mkpp::generated::gocart::detail
