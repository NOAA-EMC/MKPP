#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprc99_mini::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_forward_chunk_0(const double* __restrict__ lu, double* __restrict__ work, const double* __restrict__ rhs) {
  work[0] = rhs[0];
  work[1] = rhs[1];
  work[2] = rhs[2];
  work[3] = rhs[3];
  work[4] = rhs[4];
  work[5] = rhs[5];
  work[6] = rhs[6];
  work[7] = (rhs[7] - lu[12] * work[6]);
  work[8] = ((rhs[8] - lu[15] * work[4]) - lu[16] * work[7]);
  work[9] = ((rhs[9] - lu[20] * work[5]) - lu[21] * work[6]);
  work[10] = (rhs[10] - lu[27] * work[8]);
  work[11] = ((rhs[11] - lu[30] * work[4]) - lu[31] * work[9]);
  work[12] = ((((rhs[12] - lu[37] * work[5]) - lu[38] * work[6]) - lu[39] * work[9]) - lu[40] * work[11]);
  work[13] = rhs[13];
  work[14] = ((((((rhs[14] - lu[46] * work[8]) - lu[47] * work[9]) - lu[48] * work[10]) - lu[49] * work[11]) - lu[50] * work[12]) - lu[51] * work[13]);
  work[15] = ((((((rhs[15] - lu[55] * work[9]) - lu[56] * work[10]) - lu[57] * work[11]) - lu[58] * work[12]) - lu[59] * work[13]) - lu[60] * work[14]);
  work[16] = (((rhs[16] - lu[63] * work[13]) - lu[64] * work[14]) - lu[65] * work[15]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[16] = (work[16] / lu[66]);
  solution[15] = ((work[15] - lu[62] * solution[16]) / lu[61]);
  solution[14] = (((work[14] - lu[53] * solution[15]) - lu[54] * solution[16]) / lu[52]);
  solution[13] = (work[13] / lu[45]);
  solution[12] = ((((work[12] - lu[42] * solution[13]) - lu[43] * solution[14]) - lu[44] * solution[15]) / lu[41]);
  solution[11] = (((((work[11] - lu[33] * solution[12]) - lu[34] * solution[13]) - lu[35] * solution[14]) - lu[36] * solution[15]) / lu[32]);
  solution[10] = ((work[10] - lu[29] * solution[13]) / lu[28]);
  solution[9] = (((((work[9] - lu[23] * solution[11]) - lu[24] * solution[12]) - lu[25] * solution[13]) - lu[26] * solution[15]) / lu[22]);
  solution[8] = (((work[8] - lu[18] * solution[10]) - lu[19] * solution[13]) / lu[17]);
  solution[7] = ((work[7] - lu[14] * solution[13]) / lu[13]);
  solution[6] = ((work[6] - lu[11] * solution[13]) / lu[10]);
  solution[5] = (((((work[5] - lu[6] * solution[6]) - lu[7] * solution[9]) - lu[8] * solution[12]) - lu[9] * solution[13]) / lu[5]);
  solution[4] = (work[4] / lu[4]);
  solution[3] = (work[3] / lu[3]);
  solution[2] = (work[2] / lu[2]);
  solution[1] = (work[1] / lu[1]);
  solution[0] = (work[0] / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 17;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::saprc99_mini::detail
