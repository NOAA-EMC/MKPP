#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::carbon::detail {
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
  work[4] = ((rhs[4] - lu[6] * work[2]) - lu[7] * work[3]);
  work[5] = (rhs[5] - lu[10] * work[4]);
  work[6] = (rhs[6] - lu[13] * work[4]);
  work[7] = (rhs[7] - lu[16] * work[6]);
  work[8] = (rhs[8] - lu[19] * work[6]);
  work[9] = (rhs[9] - lu[22] * work[8]);
  work[10] = (rhs[10] - lu[25] * work[8]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[10] = (work[10] / lu[26]);
  solution[9] = ((work[9] - lu[24] * solution[10]) / lu[23]);
  solution[8] = ((work[8] - lu[21] * solution[10]) / lu[20]);
  solution[7] = ((work[7] - lu[18] * solution[8]) / lu[17]);
  solution[6] = ((work[6] - lu[15] * solution[8]) / lu[14]);
  solution[5] = ((work[5] - lu[12] * solution[6]) / lu[11]);
  solution[4] = ((work[4] - lu[9] * solution[6]) / lu[8]);
  solution[3] = (work[3] / lu[5]);
  solution[2] = (work[2] / lu[4]);
  solution[1] = ((work[1] - lu[3] * solution[3]) / lu[2]);
  solution[0] = ((work[0] - lu[1] * solution[2]) / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 11;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::carbon::detail
