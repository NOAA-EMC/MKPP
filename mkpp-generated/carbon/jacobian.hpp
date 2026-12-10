#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::carbon::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_jacobian_chunk_0(
  const double* __restrict__ state, double* __restrict__ jacobian,
    const double* __restrict__ jvals, const double* __restrict__ thermal, const double* __restrict__ shared, double temp, double rh, double air_density) {
  const double Temp = temp;
  const double RH = rh;
  const double AirDensity = air_density;
  (void)RH;
  jacobian[0] = -2.45e-12*thermal[1] - 9.6e-12*thermal[0];
  jacobian[1] = -2.45e-12*state[0]*thermal[1];
  jacobian[2] = -9.6e-12*state[0]*thermal[0];
  jacobian[3] = -7.3679649e-14;
  jacobian[4] = -7.3679649e-14*state[1];
  jacobian[5] = 4.2566446e-15;
  jacobian[6] = 38199.012;
  jacobian[7] = 4.2566446e-15;
  jacobian[8] = 38199.012;
  jacobian[9] = 2.45e-12*thermal[1];
  jacobian[10] = 2.45e-12*state[0]*thermal[1];
  jacobian[11] = 9.6e-12*thermal[0];
  jacobian[12] = 9.6e-12*state[0]*thermal[0];
  jacobian[13] = 7.3679649e-14;
  jacobian[14] = 7.3679649e-14*state[1];
  jacobian[15] = -2.45e-12*thermal[1];
  jacobian[16] = -7.3679649e-14;
  jacobian[17] = -2.45e-12*state[0]*thermal[1] - 7.3679649e-14*state[1];
  jacobian[18] = -9.6e-12*thermal[0];
  jacobian[19] = -9.6e-12*state[0]*thermal[0];
  jacobian[20] = -4.2566446e-15;
  jacobian[21] = -38199.012;
}
}  // namespace mkpp::generated::carbon::detail
