#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::small_strato::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan_chunk_0(const double* __restrict__ w, double* __restrict__ lu) {
  lu[0] = w[0];
  lu[1] = (w[1] / lu[0]);
  lu[4] = (w[4] / lu[0]);
  lu[2] = w[2];
  lu[3] = w[3];
  lu[5] = (w[5] / lu[2]);
  lu[10] = (w[10] / lu[2]);
  lu[16] = (w[16] / lu[2]);
  lu[6] = w[6];
  lu[7] = w[7];
  lu[8] = (w[8] - lu[5] * lu[3]);
  lu[9] = w[9];
  lu[11] = (w[11] / lu[6]);
  lu[17] = (w[17] / lu[6]);
  lu[22] = (w[21] / lu[6]);
  lu[27] = (w[25] / lu[6]);
  lu[12] = (w[12] - lu[11] * lu[7]);
  lu[13] = ((w[13] - lu[10] * lu[3]) - lu[11] * lu[8]);
  lu[14] = w[14];
  lu[15] = (w[15] - lu[11] * lu[9]);
  lu[18] = ((w[18] - lu[17] * lu[7]) / lu[12]);
  lu[23] = ((0.0 - lu[22] * lu[7]) / lu[12]);
  lu[28] = ((0.0 - lu[27] * lu[7]) / lu[12]);
  lu[19] = (((w[19] - lu[16] * lu[3]) - lu[17] * lu[8]) - lu[18] * lu[13]);
  lu[20] = (w[20] - lu[18] * lu[14]);
  lu[21] = ((0.0 - lu[17] * lu[9]) - lu[18] * lu[15]);
  lu[24] = (((w[22] - lu[22] * lu[8]) - lu[23] * lu[13]) / lu[19]);
  lu[29] = (((w[26] - lu[27] * lu[8]) - lu[28] * lu[13]) / lu[19]);
  lu[25] = ((w[23] - lu[23] * lu[14]) - lu[24] * lu[20]);
  lu[26] = (((w[24] - lu[22] * lu[9]) - lu[23] * lu[15]) - lu[24] * lu[21]);
  lu[30] = (((w[27] - lu[28] * lu[14]) - lu[29] * lu[20]) / lu[25]);
  lu[31] = ((((w[28] - lu[27] * lu[9]) - lu[28] * lu[15]) - lu[29] * lu[21]) - lu[30] * lu[26]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan(const double* __restrict__ w, double* __restrict__ lu) {
  factorize_plan_chunk_0(w, lu);
}
}  // namespace mkpp::generated::small_strato::detail
