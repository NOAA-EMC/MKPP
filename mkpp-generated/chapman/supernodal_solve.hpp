#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::chapman::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_forward_chunk_0(const double* __restrict__ lu, double* __restrict__ work, const double* __restrict__ rhs) {
  work[0] = rhs[0];
  work[1] = (rhs[1] - lu[1] * work[0]);
  work[2] = ((rhs[2] - lu[5] * work[0]) - lu[6] * work[1]);
  work[3] = (((rhs[3] - lu[9] * work[0]) - lu[10] * work[1]) - lu[11] * work[2]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[3] = (work[3] / lu[12]);
  solution[2] = ((work[2] - lu[8] * solution[3]) / lu[7]);
  solution[1] = (((work[1] - lu[3] * solution[2]) - lu[4] * solution[3]) / lu[2]);
  solution[0] = (work[0] / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 4;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::chapman::detail
