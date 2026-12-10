#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprc99_mini::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan_chunk_0(const double* __restrict__ w, double* __restrict__ lu) {
  lu[0] = w[0];
  lu[1] = w[1];
  lu[2] = w[2];
  lu[3] = w[3];
  lu[4] = w[4];
  lu[15] = (w[15] / lu[4]);
  lu[30] = (w[29] / lu[4]);
  lu[5] = w[5];
  lu[6] = w[6];
  lu[7] = w[7];
  lu[8] = w[8];
  lu[9] = w[9];
  lu[20] = (w[20] / lu[5]);
  lu[37] = (w[34] / lu[5]);
  lu[10] = w[10];
  lu[11] = w[11];
  lu[12] = (w[12] / lu[10]);
  lu[21] = ((0.0 - lu[20] * lu[6]) / lu[10]);
  lu[38] = ((0.0 - lu[37] * lu[6]) / lu[10]);
  lu[13] = w[13];
  lu[14] = (w[14] - lu[12] * lu[11]);
  lu[16] = (w[16] / lu[13]);
  lu[17] = w[17];
  lu[18] = w[18];
  lu[19] = (w[19] - lu[16] * lu[14]);
  lu[27] = (w[26] / lu[17]);
  lu[46] = (w[40] / lu[17]);
  lu[22] = (w[21] - lu[20] * lu[7]);
  lu[23] = w[22];
  lu[24] = (w[23] - lu[20] * lu[8]);
  lu[25] = ((w[24] - lu[20] * lu[9]) - lu[21] * lu[11]);
  lu[26] = w[25];
  lu[31] = (w[30] / lu[22]);
  lu[39] = ((w[35] - lu[37] * lu[7]) / lu[22]);
  lu[47] = (w[41] / lu[22]);
  lu[55] = (w[48] / lu[22]);
  lu[28] = (w[27] - lu[27] * lu[18]);
  lu[29] = (w[28] - lu[27] * lu[19]);
  lu[48] = ((w[42] - lu[46] * lu[18]) / lu[28]);
  lu[56] = (w[49] / lu[28]);
  lu[32] = (w[31] - lu[31] * lu[23]);
  lu[33] = (0.0 - lu[31] * lu[24]);
  lu[34] = (0.0 - lu[31] * lu[25]);
  lu[35] = w[32];
  lu[36] = (w[33] - lu[31] * lu[26]);
  lu[40] = ((0.0 - lu[39] * lu[23]) / lu[32]);
  lu[49] = ((w[43] - lu[47] * lu[23]) / lu[32]);
  lu[57] = ((w[50] - lu[55] * lu[23]) / lu[32]);
  lu[41] = (((w[36] - lu[37] * lu[8]) - lu[39] * lu[24]) - lu[40] * lu[33]);
  lu[42] = ((((w[37] - lu[37] * lu[9]) - lu[38] * lu[11]) - lu[39] * lu[25]) - lu[40] * lu[34]);
  lu[43] = (0.0 - lu[40] * lu[35]);
  lu[44] = ((w[38] - lu[39] * lu[26]) - lu[40] * lu[36]);
  lu[50] = (((0.0 - lu[47] * lu[24]) - lu[49] * lu[33]) / lu[41]);
  lu[58] = (((0.0 - lu[55] * lu[24]) - lu[57] * lu[33]) / lu[41]);
  lu[45] = w[39];
  lu[51] = ((((((w[44] - lu[46] * lu[19]) - lu[47] * lu[25]) - lu[48] * lu[29]) - lu[49] * lu[34]) - lu[50] * lu[42]) / lu[45]);
  lu[59] = (((((w[51] - lu[55] * lu[25]) - lu[56] * lu[29]) - lu[57] * lu[34]) - lu[58] * lu[42]) / lu[45]);
  lu[63] = (w[55] / lu[45]);
  lu[52] = ((w[45] - lu[49] * lu[35]) - lu[50] * lu[43]);
  lu[53] = (((w[46] - lu[47] * lu[26]) - lu[49] * lu[36]) - lu[50] * lu[44]);
  lu[54] = w[47];
  lu[60] = (((w[52] - lu[57] * lu[35]) - lu[58] * lu[43]) / lu[52]);
  lu[64] = (w[56] / lu[52]);
  lu[61] = ((((w[53] - lu[55] * lu[26]) - lu[57] * lu[36]) - lu[58] * lu[44]) - lu[60] * lu[53]);
  lu[62] = (w[54] - lu[60] * lu[54]);
  lu[65] = ((w[57] - lu[64] * lu[53]) / lu[61]);
  lu[66] = ((w[58] - lu[64] * lu[54]) - lu[65] * lu[62]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
factorize_plan(const double* __restrict__ w, double* __restrict__ lu) {
  factorize_plan_chunk_0(w, lu);
}
}  // namespace mkpp::generated::saprc99_mini::detail
