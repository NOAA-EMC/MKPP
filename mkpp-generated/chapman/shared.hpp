#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::chapman::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_shared_table(const double* __restrict__ state, const double* __restrict__ thermal, double* __restrict__ shared, const double Temp) {
  (void)thermal;  // shapes index the thermal table directly
}
}  // namespace mkpp::generated::chapman::detail
