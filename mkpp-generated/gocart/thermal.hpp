#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::gocart::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_thermal_table(const double Temp, double* __restrict__ thermal) {
  thermal[0] = Kokkos::exp(-260.0/Temp);
  thermal[1] = Kokkos::exp(-520.0/Temp);
  thermal[2] = Kokkos::exp(8989.05460668752/Temp);
}
}  // namespace mkpp::generated::gocart::detail
