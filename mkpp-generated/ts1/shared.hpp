#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::ts1::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp) {
  (void)thermal;  // shapes index the thermal table directly
  shared[0] = Kokkos::log(7.96153846153846e-18*state[209]*1.0/Temp);
  shared[1] = Kokkos::log(1.1978498742871e-11*state[209]*thermal[64]);
  shared[2] = Kokkos::log(0.000802681794841603*state[209]*thermal[79]);
  shared[3] = Kokkos::log(1.24707658144959e-07*state[209]*thermal[71]);
  shared[4] = Kokkos::log(1.49446562503952e-07*state[209]*thermal[74]);
  shared[5] = Kokkos::log(1.55884572681199e-17*state[209]*thermal[57]);
  shared[6] = Kokkos::log(1.57115497414917e-16*state[209]*thermal[61]);
  shared[7] = Kokkos::log(1.73571428571429e-12*state[209]*thermal[66]);
  shared[8] = Kokkos::log(2.26866044625845e-12*state[209]*thermal[67]);
  shared[9] = Kokkos::log(2.57120778687185e-14*state[209]*thermal[62]);
  shared[10] = Kokkos::log(3.84314522425592e-16*state[209]*thermal[58]);
  shared[11] = Kokkos::log(4.17148445293623e-19*state[209]*thermal[55]);
  shared[12] = Kokkos::log(4.62162162162162e-16*state[209]*thermal[60]);
  shared[13] = Kokkos::log(5.96385542168675e-13*state[209]*thermal[60]);
  shared[14] = Kokkos::log(6.03046370616282e-18*state[209]*thermal[56]);
  shared[15] = Kokkos::log(6.23538290724796e-17*state[209]*thermal[57]);
  shared[16] = Kokkos::log(7.16419088292142e-11*state[209]*thermal[67]);
  shared[17] = Kokkos::log(7.16419088292143e-11*state[209]*thermal[67]);
  shared[18] = Kokkos::log(7.64839786896329e-09*state[209]*thermal[75]);
  shared[19] = Kokkos::log(2.40740740740741e-17*state[209]*thermal[113]);
  shared[20] = Kokkos::log(3.57914064724753e-12*state[209]*thermal[123]);
  shared[21] = Kokkos::pow(7.96153846153846e-18*state[209]*1.0/Temp + 1.0, 2);
  shared[22] = Kokkos::pow(1.1978498742871e-11*state[209]*thermal[64] + 1.0, 2);
  shared[23] = Kokkos::pow(0.000802681794841603*state[209]*thermal[79] + 1.0, 2);
  shared[24] = Kokkos::pow(1.24707658144959e-07*state[209]*thermal[71] + 1.0, 2);
  shared[25] = Kokkos::pow(1.49446562503952e-07*state[209]*thermal[74] + 1.0, 2);
  shared[26] = Kokkos::pow(1.55884572681199e-17*state[209]*thermal[57] + 1.0, 2);
  shared[27] = Kokkos::pow(1.57115497414917e-16*state[209]*thermal[61] + 1.0, 2);
  shared[28] = Kokkos::pow(1.73571428571429e-12*state[209]*thermal[66] + 1.0, 2);
  shared[29] = Kokkos::pow(2.26866044625845e-12*state[209]*thermal[67] + 1.0, 2);
  shared[30] = Kokkos::pow(4.17148445293623e-19*state[209]*thermal[55] + 1.0, 2);
  shared[31] = Kokkos::pow(4.62162162162162e-16*state[209]*thermal[60] + 1.0, 2);
  shared[32] = Kokkos::pow(5.96385542168675e-13*state[209]*thermal[60] + 1.0, 2);
  shared[33] = Kokkos::pow(6.03046370616282e-18*state[209]*thermal[56] + 1.0, 2);
  shared[34] = Kokkos::pow(6.23538290724796e-17*state[209]*thermal[57] + 1.0, 2);
  shared[35] = Kokkos::pow(7.16419088292142e-11*state[209]*thermal[67] + 1.0, 2);
  shared[36] = Kokkos::pow(7.16419088292143e-11*state[209]*thermal[67] + 1.0, 2);
  shared[37] = Kokkos::pow(7.64839786896329e-09*state[209]*thermal[75] + 1.0, 2);
  shared[38] = Kokkos::pow(2.40740740740741e-17*state[209]*thermal[113] + 1.0, 2);
  shared[39] = Kokkos::pow(3.57914064724753e-12*state[209]*thermal[123] + 1.0, 2);
}
}  // namespace mkpp::generated::ts1::detail
