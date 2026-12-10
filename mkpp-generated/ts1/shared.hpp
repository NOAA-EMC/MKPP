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
  shared[0] = Kokkos::log(4.79455052815385*state[209]*1.0/Temp);
  shared[1] = Kokkos::log(4605972855.5381*state[209]*thermal[75]);
  shared[2] = Kokkos::log(1045271.57477143*state[209]*thermal[66]);
  shared[3] = Kokkos::log(1366219.25440128*state[209]*thermal[67]);
  shared[4] = Kokkos::log(15484.1752157504*state[209]*thermal[62]);
  shared[5] = Kokkos::log(231.439615015909*state[209]*thermal[58]);
  shared[6] = Kokkos::log(278.320559448649*state[209]*thermal[60]);
  shared[7] = Kokkos::log(3.63163012865838*state[209]*thermal[56]);
  shared[8] = Kokkos::log(359151.768216867*state[209]*thermal[60]);
  shared[9] = Kokkos::log(37.5503535599452*state[209]*thermal[57]);
  shared[10] = Kokkos::log(43143765.9284615*state[209]*thermal[67]);
  shared[11] = Kokkos::log(7213620.55230525*state[209]*thermal[64]);
  shared[12] = Kokkos::log(75100707119.8905*state[209]*thermal[71]);
  shared[13] = Kokkos::log(89998823549.6937*state[209]*thermal[74]);
  shared[14] = Kokkos::log(9.38758838998631*state[209]*thermal[57]);
  shared[15] = Kokkos::log(94.6171641010049*state[209]*thermal[61]);
  shared[16] = Kokkos::log(0.251212665537336*state[209]*thermal[55]);
  shared[17] = Kokkos::log(14.4977462740741*state[209]*thermal[113]);
  shared[18] = Kokkos::log(2155408.87775621*state[209]*thermal[123]);
  shared[19] = Kokkos::log(483386275402558.0*state[209]*thermal[79]);
  shared[20] = Kokkos::pow(4.79455052815385*state[209]*1.0/Temp + 1.0, 2);
  shared[21] = Kokkos::pow(4605972855.5381*state[209]*thermal[75] + 1.0, 2);
  shared[22] = Kokkos::pow(1045271.57477143*state[209]*thermal[66] + 1.0, 2);
  shared[23] = Kokkos::pow(1366219.25440128*state[209]*thermal[67] + 1.0, 2);
  shared[24] = Kokkos::pow(278.320559448649*state[209]*thermal[60] + 1.0, 2);
  shared[25] = Kokkos::pow(3.63163012865838*state[209]*thermal[56] + 1.0, 2);
  shared[26] = Kokkos::pow(359151.768216867*state[209]*thermal[60] + 1.0, 2);
  shared[27] = Kokkos::pow(37.5503535599452*state[209]*thermal[57] + 1.0, 2);
  shared[28] = Kokkos::pow(43143765.9284615*state[209]*thermal[67] + 1.0, 2);
  shared[29] = Kokkos::pow(7213620.55230525*state[209]*thermal[64] + 1.0, 2);
  shared[30] = Kokkos::pow(75100707119.8905*state[209]*thermal[71] + 1.0, 2);
  shared[31] = Kokkos::pow(89998823549.6937*state[209]*thermal[74] + 1.0, 2);
  shared[32] = Kokkos::pow(9.38758838998631*state[209]*thermal[57] + 1.0, 2);
  shared[33] = Kokkos::pow(94.6171641010049*state[209]*thermal[61] + 1.0, 2);
  shared[34] = Kokkos::pow(0.251212665537336*state[209]*thermal[55] + 1.0, 2);
  shared[35] = Kokkos::pow(14.4977462740741*state[209]*thermal[113] + 1.0, 2);
  shared[36] = Kokkos::pow(2155408.87775621*state[209]*thermal[123] + 1.0, 2);
  shared[37] = Kokkos::pow(483386275402558.0*state[209]*thermal[79] + 1.0, 2);
}
}  // namespace mkpp::generated::ts1::detail
