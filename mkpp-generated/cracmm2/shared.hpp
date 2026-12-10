#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::cracmm2::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp) {
  (void)thermal;  // shapes index the thermal table directly
  shared[0] = Kokkos::log(1.25028755275006e-08*state[217]*thermal[99]);
  shared[1] = Kokkos::log(1.49446562503952e-07*state[217]*thermal[64]);
  shared[2] = Kokkos::log(1.57616623488768e-17*state[217]*thermal[55]);
  shared[3] = Kokkos::log(1.73571428571429e-12*state[217]*thermal[61]);
  shared[4] = Kokkos::log(2.26866044625845e-12*state[217]*thermal[62]);
  shared[5] = Kokkos::log(3.07439018343476e-14*state[217]*thermal[59]);
  shared[6] = Kokkos::log(4.34231012873129e-17*state[217]*thermal[54]);
  shared[7] = Kokkos::log(5.96385542168675e-13*state[217]*thermal[57]);
  shared[8] = Kokkos::log(7.16419088292142e-11*state[217]*thermal[62]);
  shared[9] = Kokkos::log(7.64839786896329e-09*state[217]*thermal[65]);
  shared[10] = Kokkos::pow(1.25028755275006e-08*state[217]*thermal[99] + 1.0, 2);
  shared[11] = Kokkos::pow(1.49446562503952e-07*state[217]*thermal[64] + 1.0, 2);
  shared[12] = Kokkos::pow(1.57616623488768e-17*state[217]*thermal[55] + 1.0, 2);
  shared[13] = Kokkos::pow(1.73571428571429e-12*state[217]*thermal[61] + 1.0, 2);
  shared[14] = Kokkos::pow(2.26866044625845e-12*state[217]*thermal[62] + 1.0, 2);
  shared[15] = Kokkos::pow(2.40740740740741e-17*state[217]*thermal[89] + 1.0, 2);
  shared[16] = Kokkos::pow(3.07439018343476e-14*state[217]*thermal[59] + 1.0, 2);
  shared[17] = Kokkos::pow(4.34231012873129e-17*state[217]*thermal[54] + 1.0, 2);
  shared[18] = Kokkos::pow(5.96385542168675e-13*state[217]*thermal[57] + 1.0, 2);
  shared[19] = Kokkos::pow(7.16419088292142e-11*state[217]*thermal[62] + 1.0, 2);
  shared[20] = Kokkos::pow(7.64839786896329e-09*state[217]*thermal[65] + 1.0, 2);
}
}  // namespace mkpp::generated::cracmm2::detail
