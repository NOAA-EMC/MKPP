#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::chapman::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_jacobian_chunk_0(
  const double* __restrict__ state, double* __restrict__ jacobian,
    const double* __restrict__ jvals, const double* __restrict__ thermal, const double* __restrict__ shared, double temp, double rh, double air_density) {
  (void)thermal;
  (void)shared;
  (void)temp;
  (void)rh;
  (void)air_density;
  jacobian[0] = -6e-34*state[3]*state[1] - 8e-12*state[2];
  jacobian[1] = -6e-34*state[3]*state[0] + 2.0*jvals[0];
  jacobian[2] = -8e-12*state[0] + 1.0*jvals[1];
  jacobian[3] = -6e-34*state[0]*state[1];
  jacobian[4] = -6e-34*state[3]*state[1] + 1.6e-11*state[2];
  jacobian[5] = -6e-34*state[3]*state[0] - 1.0*jvals[0];
  jacobian[6] = 1.6e-11*state[0] + 1.0*jvals[1];
  jacobian[7] = -6e-34*state[0]*state[1];
  jacobian[8] = 6e-34*state[3]*state[1] - 8e-12*state[2];
  jacobian[9] = 6e-34*state[3]*state[0];
  jacobian[10] = -8e-12*state[0] - 1.0*jvals[1];
  jacobian[11] = 6e-34*state[0]*state[1];
}
}  // namespace mkpp::generated::chapman::detail
