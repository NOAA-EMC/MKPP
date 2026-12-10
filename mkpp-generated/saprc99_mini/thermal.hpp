#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprc99_mini::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_thermal_table(const double Temp, double* __restrict__ thermal) {
  thermal[0] = Kokkos::log(10.0);
  thermal[1] = Kokkos::exp(3.5/Temp);
  thermal[2] = Kokkos::exp(3.7/Temp);
  thermal[3] = Kokkos::exp(7.2/Temp);
  thermal[4] = Kokkos::exp(10.0/Temp);
  thermal[5] = Kokkos::pow(Temp, 3.5);
  thermal[6] = Kokkos::pow(Temp, 3.6);
  thermal[7] = Kokkos::pow(Temp, 7.1);
  thermal[8] = Kokkos::exp(-80.0/Temp);
  thermal[9] = Kokkos::exp(110.0/Temp);
  thermal[10] = Kokkos::exp(600.0/Temp);
  thermal[11] = Kokkos::exp(725.0/Temp);
  thermal[12] = Kokkos::exp(785.0/Temp);
  thermal[13] = Kokkos::pow(Temp, -2.8);
  thermal[14] = Kokkos::exp(-715.0/Temp);
  thermal[15] = Kokkos::exp(1000.0/Temp);
  thermal[16] = Kokkos::exp(-1370.0/Temp);
  thermal[17] = Kokkos::exp(-2060.0/Temp);
  thermal[18] = Kokkos::exp(-2470.0/Temp);
  thermal[19] = Kokkos::exp(10920.0/Temp);
  thermal[20] = Kokkos::exp(11000.0/Temp);
}
}  // namespace mkpp::generated::saprc99_mini::detail
