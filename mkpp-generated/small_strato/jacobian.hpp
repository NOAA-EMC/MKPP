#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::small_strato::detail {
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
  jacobian[0] = -1.069e-11*state[4] - 8.018e-17*state[6] - 1.576e-15*state[2];
  jacobian[1] = 7.11e-11*state[5];
  jacobian[2] = -1.576e-15*state[0] + 1.0*jvals[1];
  jacobian[3] = -1.069e-11*state[0] + 1.0*jvals[3];
  jacobian[4] = 7.11e-11*state[1];
  jacobian[5] = -8.018e-17*state[0] + 2.0*jvals[0];
  jacobian[6] = -7.11e-11*state[5] - 1.2e-10*state[2];
  jacobian[7] = -1.2e-10*state[1] + 1.0*jvals[2];
  jacobian[8] = -7.11e-11*state[1];
  jacobian[9] = 8.018e-17*state[6] - 1.576e-15*state[2];
  jacobian[10] = -1.2e-10*state[2];
  jacobian[11] = -6.062e-15*state[3] - 1.576e-15*state[0] - 1.2e-10*state[1] - 1.0*jvals[1] - 1.0*jvals[2];
  jacobian[12] = -6.062e-15*state[2];
  jacobian[13] = 8.018e-17*state[0];
  jacobian[14] = 1.069e-11*state[4];
  jacobian[15] = -6.062e-15*state[3];
  jacobian[16] = -6.062e-15*state[2];
  jacobian[17] = 1.069e-11*state[0] + 1.0*jvals[3];
  jacobian[18] = -1.069e-11*state[4];
  jacobian[19] = 6.062e-15*state[3];
  jacobian[20] = 6.062e-15*state[2];
  jacobian[21] = -1.069e-11*state[0] - 1.0*jvals[3];
  jacobian[22] = 1.069e-11*state[4] - 8.018e-17*state[6] + 3.152e-15*state[2];
  jacobian[23] = 2.4e-10*state[2];
  jacobian[24] = 6.062e-15*state[3] + 3.152e-15*state[0] + 2.4e-10*state[1] + 1.0*jvals[1] + 1.0*jvals[2];
  jacobian[25] = 6.062e-15*state[2];
  jacobian[26] = 1.069e-11*state[0];
  jacobian[27] = -8.018e-17*state[0] - 1.0*jvals[0];
}
}  // namespace mkpp::generated::small_strato::detail
