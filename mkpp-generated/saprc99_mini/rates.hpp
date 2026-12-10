#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::saprc99_mini::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_rates_chunk_0(
  const double* __restrict__ state, double* __restrict__ rates,
    const double* __restrict__ jvals, const double* __restrict__ thermal, const double* __restrict__ shared, double temp, double rh, double air_density) {
  const double Temp = temp;
  const double RH = rh;
  const double AirDensity = air_density;
  (void)RH;
  rates[0] = 4.9010355073085e-27*state[12]*state[13]*state[9]*thermal[13] - 1.8e-12*state[2]*state[0]*thermal[16] - 1.4e-13*state[3]*state[0]*thermal[18] - 8e-12*state[0]*state[9]*thermal[17];
  rates[1] = -1.0*state[1]*jvals[3] + 1.0*state[11]*(1.7e-33*state[12]*thermal[15] + 2.3e-13*thermal[10]);
  rates[2] = 1.0*state[6]*jvals[1] - 1.8e-11*state[2]*state[4]*thermal[9] - 1.8e-12*state[2]*state[0]*thermal[16] + 1.0*state[3]*jvals[0];
  rates[3] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) + 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0) + 1.0*state[7]*jvals[2] + 3.6e-11*state[2]*state[4]*thermal[9] + 1.8e-12*state[2]*state[0]*thermal[16] - 1.4e-13*state[3]*state[0]*thermal[18] - 1.0*state[3]*jvals[0];
  rates[4] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) + 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0) + 1.0*state[7]*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]) - 1.8e-11*state[2]*state[4]*thermal[9] + 1.4e-13*state[3]*state[0]*thermal[18];
  rates[5] = 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) - 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0);
  rates[6] = -1.0*state[6]*jvals[1];
  rates[7] = -1.0*state[7]*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]) - 1.0*state[7]*jvals[2];
  rates[8] = 0.0;
  rates[9] = -4.9010355073085e-27*state[12]*state[13]*state[9]*thermal[13] + 1.0*state[3]*jvals[0] - 8e-12*state[0]*state[9]*thermal[17];
  rates[10] = 2.0*state[1]*jvals[3] - 1.0*state[7]*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]) + 1.0*state[7]*jvals[2] + 1.0*state[6]*jvals[1];
  rates[11] = -1.0*state[11]*(1.7e-33*state[12]*thermal[15] + 2.3e-13*thermal[10]);
  rates[12] = 0.0;
  rates[13] = -4.9010355073085e-27*state[12]*state[13]*state[9]*thermal[13] + 1.0*state[11]*(1.7e-33*state[12]*thermal[15] + 2.3e-13*thermal[10]) + 1.6e-11*state[0]*state[9]*thermal[17];
  rates[14] = 0.0;
  rates[15] = 0.0;
  rates[16] = 0.0;
}
}  // namespace mkpp::generated::saprc99_mini::detail
