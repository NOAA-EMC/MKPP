#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprcnov::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp) {
  (void)thermal;  // shapes index the thermal table directly
  shared[0] = Kokkos::log(2e-19*state[88]*thermal[7]);
  shared[1] = Kokkos::log(1.4e-18*state[88]*thermal[9]);
  shared[2] = Kokkos::log(2.25e-17*state[88]*thermal[13]);
  shared[3] = Kokkos::log(1.225e-19*state[88]*thermal[84]);
  shared[4] = Kokkos::pow(2e-19*state[88]*thermal[7] + 1.0, 2);
  shared[5] = Kokkos::pow(1.4e-18*state[88]*thermal[9] + 1.0, 2);
  shared[6] = Kokkos::pow(2.25e-17*state[88]*thermal[13] + 1.0, 2);
  shared[7] = Kokkos::pow(1.225e-19*state[88]*thermal[84] + 1.0, 2);
  shared[8] = Kokkos::log(1.45508982035928e-19*state[88]*thermal[1]);
  shared[9] = Kokkos::log(1.94444444444444e-20*state[88]*thermal[3]);
  shared[10] = Kokkos::log(3.82978723404255e-20*state[88]*thermal[6]);
  shared[11] = Kokkos::log(4.09090909090909e-21*state[88]*thermal[2]);
  shared[12] = Kokkos::log(7.19298245614035e-21*state[88]*thermal[71]);
  shared[13] = Kokkos::pow(1.45508982035928e-19*state[88]*thermal[1] + 1.0, 2);
  shared[14] = Kokkos::pow(1.94444444444444e-20*state[88]*thermal[3] + 1.0, 2);
  shared[15] = Kokkos::pow(3.82978723404255e-20*state[88]*thermal[6] + 1.0, 2);
  shared[16] = Kokkos::pow(4.09090909090909e-21*state[88]*thermal[2] + 1.0, 2);
  shared[17] = Kokkos::pow(4.63414634146341e-18*state[88]*thermal[74] + 1.0, 2);
  shared[18] = Kokkos::pow(7.19298245614035e-21*state[88]*thermal[71] + 1.0, 2);
  shared[19] = Kokkos::log(1.24621148321367e-27*state[88]*thermal[23]*thermal[27]);
  shared[20] = Kokkos::pow(1.24621148321367e-27*state[88]*thermal[23]*thermal[27] + 1.0, 2);
}
}  // namespace mkpp::generated::saprcnov::detail
