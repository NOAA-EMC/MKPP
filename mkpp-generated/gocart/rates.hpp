#pragma once
#include <Kokkos_Core.hpp>
#include "accessor.hpp"
namespace mkpp::generated::gocart::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
compute_rates_chunk_0(
  const double* __restrict__ state, double* __restrict__ rates,
    const double* __restrict__ jvals, const double* __restrict__ thermal, const double* __restrict__ shared, double temp, double rh, double clw, double air_density) {
  const double Temp = temp;
  const double RH = rh;
  const double AirDensity = air_density;
  (void)RH;
  const double CLW = clw;
  (void)CLW;  // Referenced only by the gated reaction's chunk.
  const double cse_0 = Kokkos::sqrt(shared[0] + 1);
  const double cse_1 = Kokkos::sqrt(shared[2] + 1);
  const double cse_2 = Kokkos::sqrt(shared[3] + 1);
  const double cse_3 = Kokkos::sqrt(shared[4] + 1.41511078464367e-29*thermal[2]);
  const double cse_4 = Kokkos::pow((1.0/2.0)*state[20] + (1.0/2.0)*state[21] + (1.0/2.0)*state[22] + (1.0/2.0)*state[23] + (1.0/2.0)*state[24] + (1.0/2.0)*state[25] - state[4] - state[5] - 1.0/2.0*cse_3, 2);
  const double cse_5 = Kokkos::sqrt(cse_4 + 1e-20);
  const double cse_6 = Kokkos::pow(-1.0/4.0*state[20] + (3.0/4.0)*state[21] + (3.0/4.0)*state[22] - 1.0/4.0*state[23] - 1.0/4.0*state[24] - 1.0/4.0*state[25] - 3.0/2.0*state[4] - 3.0/2.0*state[5] + (1.0/4.0)*cse_3 - 1.0/2.0*cse_5, 2);
  const double cse_7 = Kokkos::sqrt(cse_6 + 1e-20);
  rates[0] = -1.2e-11*state[3]*state[0]*thermal[0] + 2.0*state[2]*jvals[0] - 3.3e-12*state[0]*state[4];
  rates[1] = -1.9e-13*state[3]*state[1]*thermal[1];
  rates[2] = -0.0025*state[2]*state[4]*((1.0/2.0)*(100000000.0*CLW - 100.0)/cse_0 + 1.0/2.0) - 1.0*state[2]*jvals[0];
  rates[3] = -1.9e-13*state[3]*state[1]*thermal[1] - 1.2e-11*state[3]*state[0]*thermal[0];
  rates[4] = 1.9e-13*state[3]*state[1]*thermal[1] + 1.2e-11*state[3]*state[0]*thermal[0] - 2.5e-05*state[10]*state[4] - 2.5e-05*state[11]*state[4] - 2.5e-05*state[12]*state[4] - 2.5e-05*state[13]*state[4] - 2.5e-05*state[14]*state[4] - 0.0025*state[2]*state[4]*((1.0/2.0)*(100000000.0*CLW - 100.0)/cse_0 + 1.0/2.0) - 3.3e-12*state[0]*state[4] - 0.00025*state[15]*state[4] - 0.00025*state[16]*state[4] - 0.00025*state[17]*state[4] - 0.00025*state[18]*state[4] - 0.00025*state[19]*state[4];
  rates[5] = 2.5e-05*state[10]*state[4] + 2.5e-05*state[11]*state[4] + 2.5e-05*state[12]*state[4] + 2.5e-05*state[13]*state[4] + 2.5e-05*state[14]*state[4] + 0.0025*state[2]*state[4]*((1.0/2.0)*(100000000.0*CLW - 100.0)/cse_0 + 1.0/2.0) + 3.3e-12*state[0]*state[4] + 0.00025*state[15]*state[4] + 0.00025*state[16]*state[4] + 0.00025*state[17]*state[4] + 0.00025*state[18]*state[4] + 0.00025*state[19]*state[4];
  rates[6] = -5e-06*state[6];
  rates[7] = 5e-06*state[6];
  rates[8] = -5e-06*state[8];
  rates[9] = 5e-06*state[8];
  rates[10] = 0.0;
  rates[11] = 0.0;
  rates[12] = 0.0;
  rates[13] = 0.0;
  rates[14] = 0.0;
  rates[15] = 0.0;
  rates[16] = 0.0;
  rates[17] = 0.0;
  rates[18] = 0.0;
  rates[19] = 0.0;
  rates[20] = -0.025*state[10]*state[20] - 0.025*state[11]*state[20] - 0.025*state[12]*state[20] - 0.025*state[13]*state[20] - 0.025*state[14]*state[20] - 0.025*state[20]*state[15] - 0.025*state[20]*state[16] - 0.025*state[20]*state[17] - 0.025*state[20]*state[18] - 0.025*state[20]*state[19] + 1000000.0*state[23] + 1000000.0*state[24] + 1000000.0*state[25] - (500000.0*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 500000.0)*((1.0/2.0)*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 20.0)/cse_1 + 1.0/2.0)*((1.0/4.0)*state[20] + (1.0/4.0)*state[21] + (1.0/4.0)*state[22] + (1.0/4.0)*state[23] + (1.0/4.0)*state[24] + (1.0/4.0)*state[25] - 1.0/2.0*state[4] - 1.0/2.0*state[5] - 1.0/4.0*cse_3 + (1.0/2.0)*cse_5);
  rates[21] = -1000000.0*state[21] + (500000.0*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 500000.0)*(-1.0/8.0*state[20] + (3.0/8.0)*state[21] + (3.0/8.0)*state[22] - 1.0/8.0*state[23] - 1.0/8.0*state[24] - 1.0/8.0*state[25] - 3.0/4.0*state[4] - 3.0/4.0*state[5] + (1.0/8.0)*cse_3 - 1.0/4.0*cse_5 + (1.0/2.0)*cse_7);
  rates[22] = 1000000.0*state[21] - (500000.0*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 500000.0)*(-1.0/8.0*state[20] + (3.0/8.0)*state[21] + (3.0/8.0)*state[22] - 1.0/8.0*state[23] - 1.0/8.0*state[24] - 1.0/8.0*state[25] - 3.0/4.0*state[4] - 3.0/4.0*state[5] + (1.0/8.0)*cse_3 - 1.0/4.0*cse_5 + (1.0/2.0)*cse_7);
  rates[23] = 0.025*state[10]*state[20] + 0.025*state[13]*state[20] + 0.025*state[20]*state[16] + 0.025*state[20]*state[19] - 1000000.0*state[23] + (166666.6666666665*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 166666.6666666665)*((1.0/2.0)*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 20.0)/cse_1 + 1.0/2.0)*((1.0/4.0)*state[20] + (1.0/4.0)*state[21] + (1.0/4.0)*state[22] + (1.0/4.0)*state[23] + (1.0/4.0)*state[24] + (1.0/4.0)*state[25] - 1.0/2.0*state[4] - 1.0/2.0*state[5] - 1.0/4.0*cse_3 + (1.0/2.0)*cse_5);
  rates[24] = 0.025*state[11]*state[20] + 0.025*state[14]*state[20] + 0.025*state[20]*state[17] - 1000000.0*state[24] + (166666.6666666665*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 166666.6666666665)*((1.0/2.0)*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 20.0)/cse_1 + 1.0/2.0)*((1.0/4.0)*state[20] + (1.0/4.0)*state[21] + (1.0/4.0)*state[22] + (1.0/4.0)*state[23] + (1.0/4.0)*state[24] + (1.0/4.0)*state[25] - 1.0/2.0*state[4] - 1.0/2.0*state[5] - 1.0/4.0*cse_3 + (1.0/2.0)*cse_5);
  rates[25] = 0.025*state[12]*state[20] + 0.025*state[20]*state[15] + 0.025*state[20]*state[18] - 1000000.0*state[25] + (166666.6666666665*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 40.0)/cse_2 + 166666.6666666665)*((1.0/2.0)*((20.0*state[21] + 20.0*state[22])/(state[4] + state[5] + 1e-30) - 20.0)/cse_1 + 1.0/2.0)*((1.0/4.0)*state[20] + (1.0/4.0)*state[21] + (1.0/4.0)*state[22] + (1.0/4.0)*state[23] + (1.0/4.0)*state[24] + (1.0/4.0)*state[25] - 1.0/2.0*state[4] - 1.0/2.0*state[5] - 1.0/4.0*cse_3 + (1.0/2.0)*cse_5);
}
}  // namespace mkpp::generated::gocart::detail
