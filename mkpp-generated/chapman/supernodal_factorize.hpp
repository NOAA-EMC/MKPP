#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::chapman::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan_chunk_0(const double* __restrict__ w, double* __restrict__ lu) {
  lu[0] = w[0];
  lu[1] = (w[1] / lu[0]);
  lu[5] = (w[5] / lu[0]);
  lu[9] = (w[9] / lu[0]);
  lu[2] = w[2];
  lu[3] = w[3];
  lu[4] = w[4];
  lu[6] = (w[6] / lu[2]);
  lu[10] = (w[10] / lu[2]);
  lu[7] = (w[7] - lu[6] * lu[3]);
  lu[8] = (w[8] - lu[6] * lu[4]);
  lu[11] = ((w[11] - lu[10] * lu[3]) / lu[7]);
  lu[12] = ((w[12] - lu[10] * lu[4]) - lu[11] * lu[8]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan(const double* __restrict__ w, double* __restrict__ lu) {
  factorize_plan_chunk_0(w, lu);
}
}  // namespace mkpp::generated::chapman::detail
