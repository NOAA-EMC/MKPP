#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::small_strato::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_forward_chunk_0(const double* __restrict__ lu, double* __restrict__ work, const double* __restrict__ rhs) {
  work[0] = rhs[0];
  work[1] = (rhs[1] - lu[1] * work[0]);
  work[2] = ((rhs[2] - lu[4] * work[0]) - lu[5] * work[1]);
  work[3] = ((rhs[3] - lu[10] * work[1]) - lu[11] * work[2]);
  work[4] = (((rhs[4] - lu[16] * work[1]) - lu[17] * work[2]) - lu[18] * work[3]);
  work[5] = (((rhs[5] - lu[22] * work[2]) - lu[23] * work[3]) - lu[24] * work[4]);
  work[6] = ((((rhs[6] - lu[27] * work[2]) - lu[28] * work[3]) - lu[29] * work[4]) - lu[30] * work[5]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[6] = (work[6] / lu[31]);
  solution[5] = ((work[5] - lu[26] * solution[6]) / lu[25]);
  solution[4] = (((work[4] - lu[20] * solution[5]) - lu[21] * solution[6]) / lu[19]);
  solution[3] = ((((work[3] - lu[13] * solution[4]) - lu[14] * solution[5]) - lu[15] * solution[6]) / lu[12]);
  solution[2] = ((((work[2] - lu[7] * solution[3]) - lu[8] * solution[4]) - lu[9] * solution[6]) / lu[6]);
  solution[1] = ((work[1] - lu[3] * solution[4]) / lu[2]);
  solution[0] = (work[0] / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 7;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::small_strato::detail
