#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::gocart::detail {
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_forward_chunk_0(const double* __restrict__ lu, double* __restrict__ work, const double* __restrict__ rhs) {
  work[0] = rhs[0];
  work[1] = (rhs[1] - lu[1] * work[0]);
  work[2] = rhs[2];
  work[3] = (rhs[3] - lu[4] * work[2]);
  work[4] = rhs[4];
  work[5] = (rhs[5] - lu[20] * work[4]);
  work[6] = ((rhs[6] - lu[40] * work[4]) - lu[41] * work[5]);
  work[7] = (((rhs[7] - lu[60] * work[4]) - lu[61] * work[5]) - lu[62] * work[6]);
  work[8] = ((((rhs[8] - lu[80] * work[4]) - lu[81] * work[5]) - lu[82] * work[6]) - lu[83] * work[7]);
  work[9] = (((((rhs[9] - lu[100] * work[4]) - lu[101] * work[5]) - lu[102] * work[6]) - lu[103] * work[7]) - lu[104] * work[8]);
  work[10] = ((((((rhs[10] - lu[120] * work[4]) - lu[121] * work[5]) - lu[122] * work[6]) - lu[123] * work[7]) - lu[124] * work[8]) - lu[125] * work[9]);
  work[11] = rhs[11];
  work[12] = rhs[12];
  work[13] = rhs[13];
  work[14] = rhs[14];
  work[15] = rhs[15];
  work[16] = rhs[16];
  work[17] = rhs[17];
  work[18] = rhs[18];
  work[19] = rhs[19];
  work[20] = rhs[20];
  work[21] = rhs[21];
  work[22] = (rhs[22] - lu[152] * work[21]);
  work[23] = ((((((((((((rhs[23] - lu[156] * work[11]) - lu[157] * work[12]) - lu[158] * work[13]) - lu[159] * work[14]) - lu[160] * work[15]) - lu[161] * work[16]) - lu[162] * work[17]) - lu[163] * work[18]) - lu[164] * work[19]) - lu[165] * work[20]) - lu[166] * work[21]) - lu[167] * work[22]);
  work[24] = ((rhs[24] - lu[171] * work[22]) - lu[172] * work[23]);
  work[25] = (rhs[25] - lu[175] * work[24]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[25] = (work[25] / lu[176]);
  solution[24] = ((work[24] - lu[174] * solution[25]) / lu[173]);
  solution[23] = (((work[23] - lu[169] * solution[24]) - lu[170] * solution[25]) / lu[168]);
  solution[22] = (((work[22] - lu[154] * solution[23]) - lu[155] * solution[24]) / lu[153]);
  solution[21] = ((work[21] - lu[151] * solution[23]) / lu[150]);
  solution[20] = (work[20] / lu[149]);
  solution[19] = (work[19] / lu[148]);
  solution[18] = (work[18] / lu[147]);
  solution[17] = (work[17] / lu[146]);
  solution[16] = (work[16] / lu[145]);
  solution[15] = (work[15] / lu[144]);
  solution[14] = (work[14] / lu[143]);
  solution[13] = (work[13] / lu[142]);
  solution[12] = (work[12] / lu[141]);
  solution[11] = (work[11] / lu[140]);
  solution[10] = ((((((((((((((work[10] - lu[127] * solution[11]) - lu[128] * solution[12]) - lu[129] * solution[13]) - lu[130] * solution[14]) - lu[131] * solution[15]) - lu[132] * solution[16]) - lu[133] * solution[17]) - lu[134] * solution[18]) - lu[135] * solution[19]) - lu[136] * solution[20]) - lu[137] * solution[21]) - lu[138] * solution[22]) - lu[139] * solution[23]) / lu[126]);
  solution[9] = (((((((((((((((work[9] - lu[106] * solution[10]) - lu[107] * solution[11]) - lu[108] * solution[12]) - lu[109] * solution[13]) - lu[110] * solution[14]) - lu[111] * solution[15]) - lu[112] * solution[16]) - lu[113] * solution[17]) - lu[114] * solution[18]) - lu[115] * solution[19]) - lu[116] * solution[20]) - lu[117] * solution[21]) - lu[118] * solution[22]) - lu[119] * solution[23]) / lu[105]);
  solution[8] = ((((((((((((((((work[8] - lu[85] * solution[9]) - lu[86] * solution[10]) - lu[87] * solution[11]) - lu[88] * solution[12]) - lu[89] * solution[13]) - lu[90] * solution[14]) - lu[91] * solution[15]) - lu[92] * solution[16]) - lu[93] * solution[17]) - lu[94] * solution[18]) - lu[95] * solution[19]) - lu[96] * solution[20]) - lu[97] * solution[21]) - lu[98] * solution[22]) - lu[99] * solution[23]) / lu[84]);
  solution[7] = (((((((((((((((((work[7] - lu[64] * solution[8]) - lu[65] * solution[9]) - lu[66] * solution[10]) - lu[67] * solution[11]) - lu[68] * solution[12]) - lu[69] * solution[13]) - lu[70] * solution[14]) - lu[71] * solution[15]) - lu[72] * solution[16]) - lu[73] * solution[17]) - lu[74] * solution[18]) - lu[75] * solution[19]) - lu[76] * solution[20]) - lu[77] * solution[21]) - lu[78] * solution[22]) - lu[79] * solution[23]) / lu[63]);
  solution[6] = ((((((((((((((((((work[6] - lu[43] * solution[7]) - lu[44] * solution[8]) - lu[45] * solution[9]) - lu[46] * solution[10]) - lu[47] * solution[11]) - lu[48] * solution[12]) - lu[49] * solution[13]) - lu[50] * solution[14]) - lu[51] * solution[15]) - lu[52] * solution[16]) - lu[53] * solution[17]) - lu[54] * solution[18]) - lu[55] * solution[19]) - lu[56] * solution[20]) - lu[57] * solution[21]) - lu[58] * solution[22]) - lu[59] * solution[23]) / lu[42]);
  solution[5] = (((((((((((((((((((work[5] - lu[22] * solution[6]) - lu[23] * solution[7]) - lu[24] * solution[8]) - lu[25] * solution[9]) - lu[26] * solution[10]) - lu[27] * solution[11]) - lu[28] * solution[12]) - lu[29] * solution[13]) - lu[30] * solution[14]) - lu[31] * solution[15]) - lu[32] * solution[16]) - lu[33] * solution[17]) - lu[34] * solution[18]) - lu[35] * solution[19]) - lu[36] * solution[20]) - lu[37] * solution[21]) - lu[38] * solution[22]) - lu[39] * solution[23]) / lu[21]);
  solution[4] = ((((((((((((((work[4] - lu[7] * solution[11]) - lu[8] * solution[12]) - lu[9] * solution[13]) - lu[10] * solution[14]) - lu[11] * solution[15]) - lu[12] * solution[16]) - lu[13] * solution[17]) - lu[14] * solution[18]) - lu[15] * solution[19]) - lu[16] * solution[20]) - lu[17] * solution[21]) - lu[18] * solution[22]) - lu[19] * solution[23]) / lu[6]);
  solution[3] = (work[3] / lu[5]);
  solution[2] = (work[2] / lu[3]);
  solution[1] = (work[1] / lu[2]);
  solution[0] = (work[0] / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 26;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::gocart::detail
