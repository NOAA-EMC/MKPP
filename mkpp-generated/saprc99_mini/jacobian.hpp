#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::saprc99_mini::detail {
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
  jacobian[0] = -1.8e-12*state[2]*thermal[16] - 1.4e-13*state[3]*thermal[18] - 8e-12*state[9]*thermal[17];
  jacobian[1] = -1.8e-12*state[0]*thermal[16];
  jacobian[2] = -1.4e-13*state[0]*thermal[18];
  jacobian[3] = 4.9010355073085e-27*state[12]*state[13]*thermal[13] - 8e-12*state[0]*thermal[17];
  jacobian[4] = 4.9010355073085e-27*state[13]*state[9]*thermal[13];
  jacobian[5] = 4.9010355073085e-27*state[12]*state[9]*thermal[13];
  jacobian[6] = -1.0*jvals[3];
  jacobian[7] = 1.7e-33*state[12]*thermal[15] + 2.3e-13*thermal[10];
  jacobian[8] = 1.7e-33*state[11]*thermal[15];
  jacobian[9] = -1.8e-12*state[2]*thermal[16];
  jacobian[10] = -1.8e-11*state[4]*thermal[9] - 1.8e-12*state[0]*thermal[16];
  jacobian[11] = 1.0*jvals[0];
  jacobian[12] = -1.8e-11*state[2]*thermal[9];
  jacobian[13] = 1.0*jvals[1];
  jacobian[14] = 1.8e-12*state[2]*thermal[16] - 1.4e-13*state[3]*thermal[18];
  jacobian[15] = 3.6e-11*state[4]*thermal[9] + 1.8e-12*state[0]*thermal[16];
  jacobian[16] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) - 1.4e-13*state[0]*thermal[18] - 1.0*jvals[0];
  jacobian[17] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) + 3.6e-11*state[2]*thermal[9];
  jacobian[18] = 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0);
  jacobian[19] = 1.0*jvals[2];
  jacobian[20] = 3.92e-48*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[3]/shared[1] - 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) - 4.47164309881952e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]*shared[0]/((1.4e-18*state[12]*thermal[2] + 1.0)*Kokkos::pow(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(thermal[0] * thermal[0])) - 2.66481679740968e-39*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[7]*thermal[19]/shared[4] + 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0) + 3.41495283971347e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]*shared[3]/(Kokkos::pow(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0)*(thermal[0] * thermal[0]));
  jacobian[21] = 1.4e-13*state[3]*thermal[18];
  jacobian[22] = -1.8e-11*state[4]*thermal[9];
  jacobian[23] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) + 1.4e-13*state[0]*thermal[18];
  jacobian[24] = -2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) - 1.8e-11*state[2]*thermal[9];
  jacobian[25] = 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0);
  jacobian[26] = 1.0*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]);
  jacobian[27] = 1.0*state[7]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]);
  jacobian[28] = 3.92e-48*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[3]/shared[1] - 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) - 4.47164309881952e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]*shared[0]/((1.4e-18*state[12]*thermal[2] + 1.0)*Kokkos::pow(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(thermal[0] * thermal[0])) - 2.66481679740968e-39*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[7]*thermal[19]/shared[4] + 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0) + 3.41495283971347e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]*shared[3]/(Kokkos::pow(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0)*(thermal[0] * thermal[0])) + 1.0*state[7]*state[10]*(-8.80487804878049e-51*state[12]*thermal[4]/shared[2] + 1.9e-33*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0));
  jacobian[29] = 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0);
  jacobian[30] = 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0);
  jacobian[31] = -2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0);
  jacobian[32] = -3.92e-48*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[3]*state[4]*thermal[3]/shared[1] + 2.8e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]/(1.4e-18*state[12]*thermal[2] + 1.0) + 4.47164309881952e-30*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0))*state[3]*state[4]*thermal[1]*shared[0]/((1.4e-18*state[12]*thermal[2] + 1.0)*Kokkos::pow(Kokkos::pow(shared[0], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(thermal[0] * thermal[0])) + 2.66481679740968e-39*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[12]*state[5]*thermal[7]*thermal[19]/shared[4] - 2.13833433033195e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]/(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0) - 3.41495283971347e-12*Kokkos::pow(0.45, 1.0/(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0))*state[5]*thermal[5]*thermal[20]*shared[3]/(Kokkos::pow(Kokkos::pow(shared[3], 2)/(thermal[0] * thermal[0]) + 1.0, 2)*(1.24621148321367e-27*state[12]*thermal[6]*thermal[8] + 1.0)*(thermal[0] * thermal[0]));
  jacobian[33] = -1.0*jvals[1];
  jacobian[34] = -1.0*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]) - 1.0*jvals[2];
  jacobian[35] = -1.0*state[7]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]);
  jacobian[36] = -1.0*state[7]*state[10]*(-8.80487804878049e-51*state[12]*thermal[4]/shared[2] + 1.9e-33*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0));
  jacobian[37] = -8e-12*state[9]*thermal[17];
  jacobian[38] = 1.0*jvals[0];
  jacobian[39] = -4.9010355073085e-27*state[12]*state[13]*thermal[13] - 8e-12*state[0]*thermal[17];
  jacobian[40] = -4.9010355073085e-27*state[13]*state[9]*thermal[13];
  jacobian[41] = -4.9010355073085e-27*state[12]*state[9]*thermal[13];
  jacobian[42] = 2.0*jvals[3];
  jacobian[43] = 1.0*jvals[1];
  jacobian[44] = -1.0*state[10]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]) + 1.0*jvals[2];
  jacobian[45] = -1.0*state[7]*(1.9e-33*state[12]*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0) + 7.2e-15*thermal[12]);
  jacobian[46] = -1.0*state[7]*state[10]*(-8.80487804878049e-51*state[12]*thermal[4]/shared[2] + 1.9e-33*thermal[11]/(4.63414634146341e-18*state[12]*thermal[14] + 1.0));
  jacobian[47] = -1.7e-33*state[12]*thermal[15] - 2.3e-13*thermal[10];
  jacobian[48] = -1.7e-33*state[11]*thermal[15];
  jacobian[49] = 1.6e-11*state[9]*thermal[17];
  jacobian[50] = -4.9010355073085e-27*state[12]*state[13]*thermal[13] + 1.6e-11*state[0]*thermal[17];
  jacobian[51] = 1.7e-33*state[12]*thermal[15] + 2.3e-13*thermal[10];
  jacobian[52] = 1.7e-33*state[11]*thermal[15] - 4.9010355073085e-27*state[13]*state[9]*thermal[13];
  jacobian[53] = -4.9010355073085e-27*state[12]*state[9]*thermal[13];
}
}  // namespace mkpp::generated::saprc99_mini::detail
