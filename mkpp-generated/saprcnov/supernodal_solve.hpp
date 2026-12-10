#pragma once
#include <Kokkos_Core.hpp>
namespace mkpp::generated::saprcnov::detail {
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
  work[4] = rhs[4];
  work[5] = rhs[5];
  work[6] = rhs[6];
  work[7] = rhs[7];
  work[8] = rhs[8];
  work[9] = rhs[9];
  work[10] = rhs[10];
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
  work[22] = rhs[22];
  work[23] = rhs[23];
  work[24] = rhs[24];
  work[25] = rhs[25];
  work[26] = (rhs[26] - lu[48] * work[23]);
  work[27] = rhs[27];
  work[28] = rhs[28];
  work[29] = rhs[29];
  work[30] = rhs[30];
  work[31] = rhs[31];
  work[32] = rhs[32];
  work[33] = rhs[33];
  work[34] = (rhs[34] - lu[86] * work[23]);
  work[35] = rhs[35];
  work[36] = rhs[36];
  work[37] = rhs[37];
  work[38] = rhs[38];
  work[39] = rhs[39];
  work[40] = rhs[40];
  work[41] = rhs[41];
  work[42] = rhs[42];
  work[43] = rhs[43];
  work[44] = rhs[44];
  work[45] = rhs[45];
  work[46] = rhs[46];
  work[47] = rhs[47];
  work[48] = rhs[48];
  work[49] = rhs[49];
  work[50] = (((((((((rhs[50] - lu[151] * work[17]) - lu[152] * work[30]) - lu[153] * work[35]) - lu[154] * work[36]) - lu[155] * work[43]) - lu[156] * work[44]) - lu[157] * work[45]) - lu[158] * work[46]) - lu[159] * work[47]);
  work[51] = (((((((((rhs[51] - lu[184] * work[17]) - lu[185] * work[18]) - lu[186] * work[19]) - lu[187] * work[21]) - lu[188] * work[24]) - lu[189] * work[33]) - lu[190] * work[39]) - lu[191] * work[48]) - lu[192] * work[50]);
  work[52] = rhs[52];
  work[53] = (rhs[53] - lu[227] * work[52]);
  work[54] = rhs[54];
  work[55] = (rhs[55] - lu[239] * work[52]);
  work[56] = rhs[56];
  work[57] = rhs[57];
  work[58] = ((((((((((((((((rhs[58] - lu[252] * work[35]) - lu[253] * work[36]) - lu[254] * work[43]) - lu[255] * work[44]) - lu[256] * work[45]) - lu[257] * work[46]) - lu[258] * work[47]) - lu[259] * work[48]) - lu[260] * work[50]) - lu[261] * work[51]) - lu[262] * work[52]) - lu[263] * work[53]) - lu[264] * work[54]) - lu[265] * work[55]) - lu[266] * work[56]) - lu[267] * work[57]);
  work[59] = ((((((((rhs[59] - lu[291] * work[35]) - lu[292] * work[36]) - lu[293] * work[37]) - lu[294] * work[44]) - lu[295] * work[46]) - lu[296] * work[49]) - lu[297] * work[53]) - lu[298] * work[54]);
  work[60] = (((((((((rhs[60] - lu[307] * work[39]) - lu[308] * work[48]) - lu[309] * work[51]) - lu[310] * work[52]) - lu[311] * work[53]) - lu[312] * work[54]) - lu[313] * work[55]) - lu[314] * work[56]) - lu[315] * work[57]);
  work[61] = rhs[61];
  work[62] = ((rhs[62] - lu[343] * work[52]) - lu[344] * work[61]);
  work[63] = (((((((((((((((((rhs[63] - lu[350] * work[18]) - lu[351] * work[43]) - lu[352] * work[44]) - lu[353] * work[45]) - lu[354] * work[47]) - lu[355] * work[50]) - lu[356] * work[51]) - lu[357] * work[52]) - lu[358] * work[53]) - lu[359] * work[54]) - lu[360] * work[55]) - lu[361] * work[56]) - lu[362] * work[57]) - lu[363] * work[59]) - lu[364] * work[60]) - lu[365] * work[61]) - lu[366] * work[62]);
  work[64] = ((((((((((((((rhs[64] - lu[389] * work[23]) - lu[390] * work[34]) - lu[391] * work[51]) - lu[392] * work[52]) - lu[393] * work[53]) - lu[394] * work[54]) - lu[395] * work[55]) - lu[396] * work[56]) - lu[397] * work[57]) - lu[398] * work[59]) - lu[399] * work[60]) - lu[400] * work[61]) - lu[401] * work[62]) - lu[402] * work[63]);
  work[65] = ((((((((rhs[65] - lu[427] * work[35]) - lu[428] * work[36]) - lu[429] * work[44]) - lu[430] * work[46]) - lu[431] * work[53]) - lu[432] * work[55]) - lu[433] * work[61]) - lu[434] * work[62]);
  work[66] = (((((((((((((((((rhs[66] - lu[441] * work[39]) - lu[442] * work[45]) - lu[443] * work[47]) - lu[444] * work[48]) - lu[445] * work[51]) - lu[446] * work[52]) - lu[447] * work[53]) - lu[448] * work[54]) - lu[449] * work[55]) - lu[450] * work[56]) - lu[451] * work[57]) - lu[452] * work[60]) - lu[453] * work[61]) - lu[454] * work[62]) - lu[455] * work[63]) - lu[456] * work[64]) - lu[457] * work[65]);
  work[67] = (((((((((((((((((rhs[67] - lu[480] * work[24]) - lu[481] * work[33]) - lu[482] * work[50]) - lu[483] * work[51]) - lu[484] * work[52]) - lu[485] * work[53]) - lu[486] * work[54]) - lu[487] * work[55]) - lu[488] * work[56]) - lu[489] * work[57]) - lu[490] * work[60]) - lu[491] * work[61]) - lu[492] * work[62]) - lu[493] * work[63]) - lu[494] * work[64]) - lu[495] * work[65]) - lu[496] * work[66]);
  work[68] = rhs[68];
  work[69] = (((((rhs[69] - lu[523] * work[19]) - lu[524] * work[53]) - lu[525] * work[55]) - lu[526] * work[61]) - lu[527] * work[62]);
  work[70] = (((rhs[70] - lu[533] * work[44]) - lu[534] * work[46]) - lu[535] * work[52]);
  work[71] = ((rhs[71] - lu[541] * work[44]) - lu[542] * work[46]);
  work[72] = (rhs[72] - lu[546] * work[44]);
  work[73] = (((((((((((((((((((rhs[73] - lu[551] * work[51]) - lu[552] * work[52]) - lu[553] * work[53]) - lu[554] * work[54]) - lu[555] * work[55]) - lu[556] * work[56]) - lu[557] * work[57]) - lu[558] * work[60]) - lu[559] * work[61]) - lu[560] * work[62]) - lu[561] * work[63]) - lu[562] * work[64]) - lu[563] * work[65]) - lu[564] * work[66]) - lu[565] * work[67]) - lu[566] * work[68]) - lu[567] * work[70]) - lu[568] * work[71]) - lu[569] * work[72]);
  work[74] = (((((((((((((((((((((rhs[74] - lu[586] * work[21]) - lu[587] * work[51]) - lu[588] * work[52]) - lu[589] * work[53]) - lu[590] * work[54]) - lu[591] * work[55]) - lu[592] * work[56]) - lu[593] * work[57]) - lu[594] * work[60]) - lu[595] * work[61]) - lu[596] * work[62]) - lu[597] * work[63]) - lu[598] * work[64]) - lu[599] * work[65]) - lu[600] * work[66]) - lu[601] * work[67]) - lu[602] * work[68]) - lu[603] * work[70]) - lu[604] * work[71]) - lu[605] * work[72]) - lu[606] * work[73]);
  work[75] = (((((((((((((((((((((rhs[75] - lu[622] * work[51]) - lu[623] * work[52]) - lu[624] * work[53]) - lu[625] * work[54]) - lu[626] * work[55]) - lu[627] * work[56]) - lu[628] * work[57]) - lu[629] * work[60]) - lu[630] * work[61]) - lu[631] * work[62]) - lu[632] * work[63]) - lu[633] * work[64]) - lu[634] * work[65]) - lu[635] * work[66]) - lu[636] * work[67]) - lu[637] * work[68]) - lu[638] * work[70]) - lu[639] * work[71]) - lu[640] * work[72]) - lu[641] * work[73]) - lu[642] * work[74]);
  work[76] = ((((((((((((((((((((((((rhs[76] - lu[657] * work[23]) - lu[658] * work[34]) - lu[659] * work[51]) - lu[660] * work[52]) - lu[661] * work[53]) - lu[662] * work[54]) - lu[663] * work[55]) - lu[664] * work[56]) - lu[665] * work[57]) - lu[666] * work[60]) - lu[667] * work[61]) - lu[668] * work[62]) - lu[669] * work[63]) - lu[670] * work[64]) - lu[671] * work[65]) - lu[672] * work[66]) - lu[673] * work[67]) - lu[674] * work[68]) - lu[675] * work[70]) - lu[676] * work[71]) - lu[677] * work[72]) - lu[678] * work[73]) - lu[679] * work[74]) - lu[680] * work[75]);
  work[77] = ((((((((((((((((((((((((((((((((((((((((((((((rhs[77] - lu[694] * work[23]) - lu[695] * work[24]) - lu[696] * work[25]) - lu[697] * work[26]) - lu[698] * work[27]) - lu[699] * work[32]) - lu[700] * work[34]) - lu[701] * work[35]) - lu[702] * work[36]) - lu[703] * work[37]) - lu[704] * work[38]) - lu[705] * work[40]) - lu[706] * work[41]) - lu[707] * work[42]) - lu[708] * work[43]) - lu[709] * work[44]) - lu[710] * work[45]) - lu[711] * work[46]) - lu[712] * work[47]) - lu[713] * work[48]) - lu[714] * work[49]) - lu[715] * work[50]) - lu[716] * work[51]) - lu[717] * work[52]) - lu[718] * work[53]) - lu[719] * work[54]) - lu[720] * work[55]) - lu[721] * work[56]) - lu[722] * work[57]) - lu[723] * work[59]) - lu[724] * work[60]) - lu[725] * work[61]) - lu[726] * work[62]) - lu[727] * work[63]) - lu[728] * work[64]) - lu[729] * work[65]) - lu[730] * work[66]) - lu[731] * work[67]) - lu[732] * work[68]) - lu[733] * work[70]) - lu[734] * work[71]) - lu[735] * work[72]) - lu[736] * work[73]) - lu[737] * work[74]) - lu[738] * work[75]) - lu[739] * work[76]);
  work[78] = (((((((((((((((((((((((((((((((((((((((((((((rhs[78] - lu[754] * work[23]) - lu[755] * work[24]) - lu[756] * work[25]) - lu[757] * work[26]) - lu[758] * work[27]) - lu[759] * work[31]) - lu[760] * work[32]) - lu[761] * work[34]) - lu[762] * work[35]) - lu[763] * work[36]) - lu[764] * work[37]) - lu[765] * work[40]) - lu[766] * work[41]) - lu[767] * work[43]) - lu[768] * work[44]) - lu[769] * work[45]) - lu[770] * work[46]) - lu[771] * work[47]) - lu[772] * work[49]) - lu[773] * work[50]) - lu[774] * work[51]) - lu[775] * work[52]) - lu[776] * work[53]) - lu[777] * work[54]) - lu[778] * work[55]) - lu[779] * work[56]) - lu[780] * work[57]) - lu[781] * work[59]) - lu[782] * work[60]) - lu[783] * work[61]) - lu[784] * work[62]) - lu[785] * work[63]) - lu[786] * work[64]) - lu[787] * work[65]) - lu[788] * work[66]) - lu[789] * work[67]) - lu[790] * work[68]) - lu[791] * work[70]) - lu[792] * work[71]) - lu[793] * work[72]) - lu[794] * work[73]) - lu[795] * work[74]) - lu[796] * work[75]) - lu[797] * work[76]) - lu[798] * work[77]);
  work[79] = (((((((((((((((((((((((((((((((rhs[79] - lu[812] * work[33]) - lu[813] * work[37]) - lu[814] * work[44]) - lu[815] * work[46]) - lu[816] * work[49]) - lu[817] * work[50]) - lu[818] * work[51]) - lu[819] * work[52]) - lu[820] * work[53]) - lu[821] * work[54]) - lu[822] * work[55]) - lu[823] * work[56]) - lu[824] * work[57]) - lu[825] * work[60]) - lu[826] * work[61]) - lu[827] * work[62]) - lu[828] * work[63]) - lu[829] * work[64]) - lu[830] * work[65]) - lu[831] * work[66]) - lu[832] * work[67]) - lu[833] * work[68]) - lu[834] * work[70]) - lu[835] * work[71]) - lu[836] * work[72]) - lu[837] * work[73]) - lu[838] * work[74]) - lu[839] * work[75]) - lu[840] * work[76]) - lu[841] * work[77]) - lu[842] * work[78]);
  work[80] = (((((((((((((((((((((((((((((((((((((((rhs[80] - lu[855] * work[32]) - lu[856] * work[35]) - lu[857] * work[36]) - lu[858] * work[37]) - lu[859] * work[38]) - lu[860] * work[43]) - lu[861] * work[44]) - lu[862] * work[45]) - lu[863] * work[46]) - lu[864] * work[47]) - lu[865] * work[48]) - lu[866] * work[49]) - lu[867] * work[50]) - lu[868] * work[51]) - lu[869] * work[52]) - lu[870] * work[53]) - lu[871] * work[54]) - lu[872] * work[55]) - lu[873] * work[56]) - lu[874] * work[57]) - lu[875] * work[60]) - lu[876] * work[61]) - lu[877] * work[62]) - lu[878] * work[63]) - lu[879] * work[64]) - lu[880] * work[65]) - lu[881] * work[66]) - lu[882] * work[67]) - lu[883] * work[68]) - lu[884] * work[70]) - lu[885] * work[71]) - lu[886] * work[72]) - lu[887] * work[73]) - lu[888] * work[74]) - lu[889] * work[75]) - lu[890] * work[76]) - lu[891] * work[77]) - lu[892] * work[78]) - lu[893] * work[79]);
  work[81] = ((((((((((((((((((((((((((((((((((((((rhs[81] - lu[905] * work[31]) - lu[906] * work[40]) - lu[907] * work[41]) - lu[908] * work[43]) - lu[909] * work[44]) - lu[910] * work[45]) - lu[911] * work[47]) - lu[912] * work[48]) - lu[913] * work[49]) - lu[914] * work[50]) - lu[915] * work[51]) - lu[916] * work[52]) - lu[917] * work[53]) - lu[918] * work[54]) - lu[919] * work[55]) - lu[920] * work[56]) - lu[921] * work[57]) - lu[922] * work[59]) - lu[923] * work[60]) - lu[924] * work[61]) - lu[925] * work[62]) - lu[926] * work[63]) - lu[927] * work[64]) - lu[928] * work[65]) - lu[929] * work[66]) - lu[930] * work[67]) - lu[931] * work[68]) - lu[932] * work[70]) - lu[933] * work[71]) - lu[934] * work[72]) - lu[935] * work[73]) - lu[936] * work[74]) - lu[937] * work[75]) - lu[938] * work[76]) - lu[939] * work[77]) - lu[940] * work[78]) - lu[941] * work[79]) - lu[942] * work[80]);
  work[82] = (((((((((((((((((((((((((((((((((((((((rhs[82] - lu[953] * work[32]) - lu[954] * work[35]) - lu[955] * work[36]) - lu[956] * work[37]) - lu[957] * work[43]) - lu[958] * work[44]) - lu[959] * work[45]) - lu[960] * work[46]) - lu[961] * work[47]) - lu[962] * work[48]) - lu[963] * work[50]) - lu[964] * work[51]) - lu[965] * work[52]) - lu[966] * work[53]) - lu[967] * work[54]) - lu[968] * work[55]) - lu[969] * work[56]) - lu[970] * work[57]) - lu[971] * work[60]) - lu[972] * work[61]) - lu[973] * work[62]) - lu[974] * work[63]) - lu[975] * work[64]) - lu[976] * work[65]) - lu[977] * work[66]) - lu[978] * work[67]) - lu[979] * work[68]) - lu[980] * work[70]) - lu[981] * work[71]) - lu[982] * work[72]) - lu[983] * work[73]) - lu[984] * work[74]) - lu[985] * work[75]) - lu[986] * work[76]) - lu[987] * work[77]) - lu[988] * work[78]) - lu[989] * work[79]) - lu[990] * work[80]) - lu[991] * work[81]);
  work[83] = (((((((((((((((((((((((((((((((rhs[83] - lu[1001] * work[33]) - lu[1002] * work[34]) - lu[1003] * work[51]) - lu[1004] * work[52]) - lu[1005] * work[53]) - lu[1006] * work[54]) - lu[1007] * work[55]) - lu[1008] * work[56]) - lu[1009] * work[57]) - lu[1010] * work[60]) - lu[1011] * work[61]) - lu[1012] * work[62]) - lu[1013] * work[63]) - lu[1014] * work[64]) - lu[1015] * work[65]) - lu[1016] * work[66]) - lu[1017] * work[67]) - lu[1018] * work[68]) - lu[1019] * work[70]) - lu[1020] * work[71]) - lu[1021] * work[72]) - lu[1022] * work[73]) - lu[1023] * work[74]) - lu[1024] * work[75]) - lu[1025] * work[76]) - lu[1026] * work[77]) - lu[1027] * work[78]) - lu[1028] * work[79]) - lu[1029] * work[80]) - lu[1030] * work[81]) - lu[1031] * work[82]);
  work[84] = (((((((((((((((((((((((((((((((rhs[84] - lu[1040] * work[35]) - lu[1041] * work[36]) - lu[1042] * work[37]) - lu[1043] * work[44]) - lu[1044] * work[45]) - lu[1045] * work[46]) - lu[1046] * work[49]) - lu[1047] * work[52]) - lu[1048] * work[53]) - lu[1049] * work[54]) - lu[1050] * work[55]) - lu[1051] * work[56]) - lu[1052] * work[57]) - lu[1053] * work[59]) - lu[1054] * work[61]) - lu[1055] * work[62]) - lu[1056] * work[65]) - lu[1057] * work[68]) - lu[1058] * work[71]) - lu[1059] * work[72]) - lu[1060] * work[73]) - lu[1061] * work[74]) - lu[1062] * work[75]) - lu[1063] * work[76]) - lu[1064] * work[77]) - lu[1065] * work[78]) - lu[1066] * work[79]) - lu[1067] * work[80]) - lu[1068] * work[81]) - lu[1069] * work[82]) - lu[1070] * work[83]);
  work[85] = ((((((((((((((((((((((((((((((((((((((rhs[85] - lu[1078] * work[38]) - lu[1079] * work[43]) - lu[1080] * work[44]) - lu[1081] * work[45]) - lu[1082] * work[47]) - lu[1083] * work[48]) - lu[1084] * work[50]) - lu[1085] * work[51]) - lu[1086] * work[52]) - lu[1087] * work[53]) - lu[1088] * work[54]) - lu[1089] * work[55]) - lu[1090] * work[56]) - lu[1091] * work[57]) - lu[1092] * work[60]) - lu[1093] * work[61]) - lu[1094] * work[62]) - lu[1095] * work[63]) - lu[1096] * work[64]) - lu[1097] * work[65]) - lu[1098] * work[66]) - lu[1099] * work[67]) - lu[1100] * work[68]) - lu[1101] * work[70]) - lu[1102] * work[71]) - lu[1103] * work[72]) - lu[1104] * work[73]) - lu[1105] * work[74]) - lu[1106] * work[75]) - lu[1107] * work[76]) - lu[1108] * work[77]) - lu[1109] * work[78]) - lu[1110] * work[79]) - lu[1111] * work[80]) - lu[1112] * work[81]) - lu[1113] * work[82]) - lu[1114] * work[83]) - lu[1115] * work[84]);
  work[86] = ((((((((((((((((((((((((((((((((((((((rhs[86] - lu[1122] * work[39]) - lu[1123] * work[41]) - lu[1124] * work[42]) - lu[1125] * work[45]) - lu[1126] * work[48]) - lu[1127] * work[50]) - lu[1128] * work[51]) - lu[1129] * work[52]) - lu[1130] * work[53]) - lu[1131] * work[54]) - lu[1132] * work[55]) - lu[1133] * work[56]) - lu[1134] * work[57]) - lu[1135] * work[60]) - lu[1136] * work[61]) - lu[1137] * work[62]) - lu[1138] * work[63]) - lu[1139] * work[64]) - lu[1140] * work[65]) - lu[1141] * work[66]) - lu[1142] * work[67]) - lu[1143] * work[68]) - lu[1144] * work[70]) - lu[1145] * work[71]) - lu[1146] * work[72]) - lu[1147] * work[73]) - lu[1148] * work[74]) - lu[1149] * work[75]) - lu[1150] * work[76]) - lu[1151] * work[77]) - lu[1152] * work[78]) - lu[1153] * work[79]) - lu[1154] * work[80]) - lu[1155] * work[81]) - lu[1156] * work[82]) - lu[1157] * work[83]) - lu[1158] * work[84]) - lu[1159] * work[85]);
  work[87] = (((((((((((((((((((((((((((((((((((((((rhs[87] - lu[1165] * work[43]) - lu[1166] * work[44]) - lu[1167] * work[45]) - lu[1168] * work[47]) - lu[1169] * work[48]) - lu[1170] * work[50]) - lu[1171] * work[51]) - lu[1172] * work[52]) - lu[1173] * work[53]) - lu[1174] * work[54]) - lu[1175] * work[55]) - lu[1176] * work[56]) - lu[1177] * work[57]) - lu[1178] * work[60]) - lu[1179] * work[61]) - lu[1180] * work[62]) - lu[1181] * work[63]) - lu[1182] * work[64]) - lu[1183] * work[65]) - lu[1184] * work[66]) - lu[1185] * work[67]) - lu[1186] * work[68]) - lu[1187] * work[70]) - lu[1188] * work[71]) - lu[1189] * work[72]) - lu[1190] * work[73]) - lu[1191] * work[74]) - lu[1192] * work[75]) - lu[1193] * work[76]) - lu[1194] * work[77]) - lu[1195] * work[78]) - lu[1196] * work[79]) - lu[1197] * work[80]) - lu[1198] * work[81]) - lu[1199] * work[82]) - lu[1200] * work[83]) - lu[1201] * work[84]) - lu[1202] * work[85]) - lu[1203] * work[86]);
  work[88] = (((((((((((((((((((((((((((((((((((((((((rhs[88] - lu[1208] * work[43]) - lu[1209] * work[44]) - lu[1210] * work[45]) - lu[1211] * work[46]) - lu[1212] * work[47]) - lu[1213] * work[48]) - lu[1214] * work[50]) - lu[1215] * work[51]) - lu[1216] * work[52]) - lu[1217] * work[53]) - lu[1218] * work[54]) - lu[1219] * work[55]) - lu[1220] * work[56]) - lu[1221] * work[57]) - lu[1222] * work[60]) - lu[1223] * work[61]) - lu[1224] * work[62]) - lu[1225] * work[63]) - lu[1226] * work[64]) - lu[1227] * work[65]) - lu[1228] * work[66]) - lu[1229] * work[67]) - lu[1230] * work[68]) - lu[1231] * work[70]) - lu[1232] * work[71]) - lu[1233] * work[72]) - lu[1234] * work[73]) - lu[1235] * work[74]) - lu[1236] * work[75]) - lu[1237] * work[76]) - lu[1238] * work[77]) - lu[1239] * work[78]) - lu[1240] * work[79]) - lu[1241] * work[80]) - lu[1242] * work[81]) - lu[1243] * work[82]) - lu[1244] * work[83]) - lu[1245] * work[84]) - lu[1246] * work[85]) - lu[1247] * work[86]) - lu[1248] * work[87]);
  work[89] = (((((((((((((((((((((rhs[89] - lu[1252] * work[49]) - lu[1253] * work[52]) - lu[1254] * work[53]) - lu[1255] * work[54]) - lu[1256] * work[55]) - lu[1257] * work[57]) - lu[1258] * work[61]) - lu[1259] * work[62]) - lu[1260] * work[68]) - lu[1261] * work[77]) - lu[1262] * work[78]) - lu[1263] * work[79]) - lu[1264] * work[80]) - lu[1265] * work[81]) - lu[1266] * work[82]) - lu[1267] * work[83]) - lu[1268] * work[84]) - lu[1269] * work[85]) - lu[1270] * work[86]) - lu[1271] * work[87]) - lu[1272] * work[88]);
  work[90] = ((((((((((((((((((((((((((((((((((((rhs[90] - lu[1276] * work[50]) - lu[1277] * work[51]) - lu[1278] * work[52]) - lu[1279] * work[53]) - lu[1280] * work[54]) - lu[1281] * work[55]) - lu[1282] * work[56]) - lu[1283] * work[57]) - lu[1284] * work[60]) - lu[1285] * work[61]) - lu[1286] * work[62]) - lu[1287] * work[63]) - lu[1288] * work[64]) - lu[1289] * work[65]) - lu[1290] * work[66]) - lu[1291] * work[67]) - lu[1292] * work[68]) - lu[1293] * work[70]) - lu[1294] * work[71]) - lu[1295] * work[72]) - lu[1296] * work[73]) - lu[1297] * work[74]) - lu[1298] * work[75]) - lu[1299] * work[76]) - lu[1300] * work[77]) - lu[1301] * work[78]) - lu[1302] * work[79]) - lu[1303] * work[80]) - lu[1304] * work[81]) - lu[1305] * work[82]) - lu[1306] * work[83]) - lu[1307] * work[84]) - lu[1308] * work[85]) - lu[1309] * work[86]) - lu[1310] * work[87]) - lu[1311] * work[88]);
  work[91] = (((((((((((((rhs[91] - lu[1315] * work[70]) - lu[1316] * work[77]) - lu[1317] * work[78]) - lu[1318] * work[79]) - lu[1319] * work[80]) - lu[1320] * work[81]) - lu[1321] * work[82]) - lu[1322] * work[83]) - lu[1323] * work[84]) - lu[1324] * work[85]) - lu[1325] * work[86]) - lu[1326] * work[87]) - lu[1327] * work[88]);
  work[92] = (((((((((((((rhs[92] - lu[1331] * work[49]) - lu[1332] * work[77]) - lu[1333] * work[78]) - lu[1334] * work[79]) - lu[1335] * work[80]) - lu[1336] * work[81]) - lu[1337] * work[82]) - lu[1338] * work[83]) - lu[1339] * work[84]) - lu[1340] * work[85]) - lu[1341] * work[86]) - lu[1342] * work[87]) - lu[1343] * work[88]);
  work[93] = (((((((((((((((((((((((((((((((((((((rhs[93] - lu[1347] * work[50]) - lu[1348] * work[51]) - lu[1349] * work[52]) - lu[1350] * work[53]) - lu[1351] * work[54]) - lu[1352] * work[55]) - lu[1353] * work[56]) - lu[1354] * work[57]) - lu[1355] * work[59]) - lu[1356] * work[60]) - lu[1357] * work[61]) - lu[1358] * work[62]) - lu[1359] * work[63]) - lu[1360] * work[64]) - lu[1361] * work[65]) - lu[1362] * work[66]) - lu[1363] * work[67]) - lu[1364] * work[68]) - lu[1365] * work[70]) - lu[1366] * work[71]) - lu[1367] * work[72]) - lu[1368] * work[73]) - lu[1369] * work[74]) - lu[1370] * work[75]) - lu[1371] * work[76]) - lu[1372] * work[77]) - lu[1373] * work[78]) - lu[1374] * work[79]) - lu[1375] * work[80]) - lu[1376] * work[81]) - lu[1377] * work[82]) - lu[1378] * work[83]) - lu[1379] * work[84]) - lu[1380] * work[85]) - lu[1381] * work[86]) - lu[1382] * work[87]) - lu[1383] * work[88]);
  work[94] = (((((((((((((rhs[94] - lu[1386] * work[77]) - lu[1387] * work[78]) - lu[1388] * work[79]) - lu[1389] * work[80]) - lu[1390] * work[81]) - lu[1391] * work[82]) - lu[1392] * work[83]) - lu[1393] * work[84]) - lu[1394] * work[85]) - lu[1395] * work[86]) - lu[1396] * work[87]) - lu[1397] * work[88]) - lu[1398] * work[93]);
  work[95] = ((rhs[95] - lu[1400] * work[93]) - lu[1401] * work[94]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan_backward_chunk_0(const double* __restrict__ lu, const double* __restrict__ work, double* __restrict__ solution) {
  solution[95] = (work[95] / lu[1402]);
  solution[94] = (work[94] / lu[1399]);
  solution[93] = ((work[93] - lu[1385] * solution[94]) / lu[1384]);
  solution[92] = (((work[92] - lu[1345] * solution[93]) - lu[1346] * solution[94]) / lu[1344]);
  solution[91] = (((work[91] - lu[1329] * solution[93]) - lu[1330] * solution[94]) / lu[1328]);
  solution[90] = (((work[90] - lu[1313] * solution[93]) - lu[1314] * solution[94]) / lu[1312]);
  solution[89] = (((work[89] - lu[1274] * solution[93]) - lu[1275] * solution[94]) / lu[1273]);
  solution[88] = (((work[88] - lu[1250] * solution[93]) - lu[1251] * solution[94]) / lu[1249]);
  solution[87] = ((((work[87] - lu[1205] * solution[88]) - lu[1206] * solution[93]) - lu[1207] * solution[94]) / lu[1204]);
  solution[86] = (((((work[86] - lu[1161] * solution[87]) - lu[1162] * solution[88]) - lu[1163] * solution[93]) - lu[1164] * solution[94]) / lu[1160]);
  solution[85] = ((((((work[85] - lu[1117] * solution[86]) - lu[1118] * solution[87]) - lu[1119] * solution[88]) - lu[1120] * solution[93]) - lu[1121] * solution[94]) / lu[1116]);
  solution[84] = (((((((work[84] - lu[1072] * solution[85]) - lu[1073] * solution[86]) - lu[1074] * solution[87]) - lu[1075] * solution[88]) - lu[1076] * solution[93]) - lu[1077] * solution[94]) / lu[1071]);
  solution[83] = ((((((((work[83] - lu[1033] * solution[84]) - lu[1034] * solution[85]) - lu[1035] * solution[86]) - lu[1036] * solution[87]) - lu[1037] * solution[88]) - lu[1038] * solution[93]) - lu[1039] * solution[94]) / lu[1032]);
  solution[82] = (((((((((work[82] - lu[993] * solution[83]) - lu[994] * solution[84]) - lu[995] * solution[85]) - lu[996] * solution[86]) - lu[997] * solution[87]) - lu[998] * solution[88]) - lu[999] * solution[93]) - lu[1000] * solution[94]) / lu[992]);
  solution[81] = ((((((((((work[81] - lu[944] * solution[82]) - lu[945] * solution[83]) - lu[946] * solution[84]) - lu[947] * solution[85]) - lu[948] * solution[86]) - lu[949] * solution[87]) - lu[950] * solution[88]) - lu[951] * solution[93]) - lu[952] * solution[94]) / lu[943]);
  solution[80] = (((((((((((work[80] - lu[895] * solution[81]) - lu[896] * solution[82]) - lu[897] * solution[83]) - lu[898] * solution[84]) - lu[899] * solution[85]) - lu[900] * solution[86]) - lu[901] * solution[87]) - lu[902] * solution[88]) - lu[903] * solution[93]) - lu[904] * solution[94]) / lu[894]);
  solution[79] = ((((((((((((work[79] - lu[844] * solution[80]) - lu[845] * solution[81]) - lu[846] * solution[82]) - lu[847] * solution[83]) - lu[848] * solution[84]) - lu[849] * solution[85]) - lu[850] * solution[86]) - lu[851] * solution[87]) - lu[852] * solution[88]) - lu[853] * solution[93]) - lu[854] * solution[94]) / lu[843]);
  solution[78] = (((((((((((((work[78] - lu[800] * solution[79]) - lu[801] * solution[80]) - lu[802] * solution[81]) - lu[803] * solution[82]) - lu[804] * solution[83]) - lu[805] * solution[84]) - lu[806] * solution[85]) - lu[807] * solution[86]) - lu[808] * solution[87]) - lu[809] * solution[88]) - lu[810] * solution[93]) - lu[811] * solution[94]) / lu[799]);
  solution[77] = ((((((((((((((work[77] - lu[741] * solution[78]) - lu[742] * solution[79]) - lu[743] * solution[80]) - lu[744] * solution[81]) - lu[745] * solution[82]) - lu[746] * solution[83]) - lu[747] * solution[84]) - lu[748] * solution[85]) - lu[749] * solution[86]) - lu[750] * solution[87]) - lu[751] * solution[88]) - lu[752] * solution[93]) - lu[753] * solution[94]) / lu[740]);
  solution[76] = (((((((((((((work[76] - lu[682] * solution[77]) - lu[683] * solution[78]) - lu[684] * solution[79]) - lu[685] * solution[80]) - lu[686] * solution[81]) - lu[687] * solution[82]) - lu[688] * solution[83]) - lu[689] * solution[85]) - lu[690] * solution[86]) - lu[691] * solution[87]) - lu[692] * solution[88]) - lu[693] * solution[93]) / lu[681]);
  solution[75] = ((((((((((((((work[75] - lu[644] * solution[76]) - lu[645] * solution[77]) - lu[646] * solution[78]) - lu[647] * solution[79]) - lu[648] * solution[80]) - lu[649] * solution[81]) - lu[650] * solution[82]) - lu[651] * solution[83]) - lu[652] * solution[85]) - lu[653] * solution[86]) - lu[654] * solution[87]) - lu[655] * solution[88]) - lu[656] * solution[93]) / lu[643]);
  solution[74] = (((((((((((((((work[74] - lu[608] * solution[75]) - lu[609] * solution[76]) - lu[610] * solution[77]) - lu[611] * solution[78]) - lu[612] * solution[79]) - lu[613] * solution[80]) - lu[614] * solution[81]) - lu[615] * solution[82]) - lu[616] * solution[83]) - lu[617] * solution[85]) - lu[618] * solution[86]) - lu[619] * solution[87]) - lu[620] * solution[88]) - lu[621] * solution[93]) / lu[607]);
  solution[73] = ((((((((((((((((work[73] - lu[571] * solution[74]) - lu[572] * solution[75]) - lu[573] * solution[76]) - lu[574] * solution[77]) - lu[575] * solution[78]) - lu[576] * solution[79]) - lu[577] * solution[80]) - lu[578] * solution[81]) - lu[579] * solution[82]) - lu[580] * solution[83]) - lu[581] * solution[85]) - lu[582] * solution[86]) - lu[583] * solution[87]) - lu[584] * solution[88]) - lu[585] * solution[93]) / lu[570]);
  solution[72] = ((((work[72] - lu[548] * solution[73]) - lu[549] * solution[77]) - lu[550] * solution[93]) / lu[547]);
  solution[71] = (((work[71] - lu[544] * solution[77]) - lu[545] * solution[93]) / lu[543]);
  solution[70] = (((((work[70] - lu[537] * solution[77]) - lu[538] * solution[79]) - lu[539] * solution[83]) - lu[540] * solution[93]) / lu[536]);
  solution[69] = (((((work[69] - lu[529] * solution[77]) - lu[530] * solution[79]) - lu[531] * solution[83]) - lu[532] * solution[93]) / lu[528]);
  solution[68] = (((((work[68] - lu[519] * solution[77]) - lu[520] * solution[79]) - lu[521] * solution[83]) - lu[522] * solution[93]) / lu[518]);
  solution[67] = (((((((((((((((((((((work[67] - lu[498] * solution[68]) - lu[499] * solution[70]) - lu[500] * solution[71]) - lu[501] * solution[72]) - lu[502] * solution[73]) - lu[503] * solution[74]) - lu[504] * solution[75]) - lu[505] * solution[76]) - lu[506] * solution[77]) - lu[507] * solution[78]) - lu[508] * solution[79]) - lu[509] * solution[80]) - lu[510] * solution[81]) - lu[511] * solution[82]) - lu[512] * solution[83]) - lu[513] * solution[85]) - lu[514] * solution[86]) - lu[515] * solution[87]) - lu[516] * solution[88]) - lu[517] * solution[93]) / lu[497]);
  solution[66] = ((((((((((((((((((((((work[66] - lu[459] * solution[67]) - lu[460] * solution[68]) - lu[461] * solution[70]) - lu[462] * solution[71]) - lu[463] * solution[72]) - lu[464] * solution[73]) - lu[465] * solution[74]) - lu[466] * solution[75]) - lu[467] * solution[76]) - lu[468] * solution[77]) - lu[469] * solution[78]) - lu[470] * solution[79]) - lu[471] * solution[80]) - lu[472] * solution[81]) - lu[473] * solution[82]) - lu[474] * solution[83]) - lu[475] * solution[85]) - lu[476] * solution[86]) - lu[477] * solution[87]) - lu[478] * solution[88]) - lu[479] * solution[93]) / lu[458]);
  solution[65] = ((((((work[65] - lu[436] * solution[71]) - lu[437] * solution[77]) - lu[438] * solution[79]) - lu[439] * solution[83]) - lu[440] * solution[93]) / lu[435]);
  solution[64] = ((((((((((((((((((((((((work[64] - lu[404] * solution[65]) - lu[405] * solution[66]) - lu[406] * solution[67]) - lu[407] * solution[68]) - lu[408] * solution[70]) - lu[409] * solution[71]) - lu[410] * solution[72]) - lu[411] * solution[73]) - lu[412] * solution[74]) - lu[413] * solution[75]) - lu[414] * solution[76]) - lu[415] * solution[77]) - lu[416] * solution[78]) - lu[417] * solution[79]) - lu[418] * solution[80]) - lu[419] * solution[81]) - lu[420] * solution[82]) - lu[421] * solution[83]) - lu[422] * solution[85]) - lu[423] * solution[86]) - lu[424] * solution[87]) - lu[425] * solution[88]) - lu[426] * solution[93]) / lu[403]);
  solution[63] = ((((((((((((((((((((((work[63] - lu[368] * solution[64]) - lu[369] * solution[65]) - lu[370] * solution[66]) - lu[371] * solution[67]) - lu[372] * solution[68]) - lu[373] * solution[72]) - lu[374] * solution[73]) - lu[375] * solution[74]) - lu[376] * solution[75]) - lu[377] * solution[76]) - lu[378] * solution[77]) - lu[379] * solution[78]) - lu[380] * solution[79]) - lu[381] * solution[80]) - lu[382] * solution[82]) - lu[383] * solution[83]) - lu[384] * solution[85]) - lu[385] * solution[86]) - lu[386] * solution[87]) - lu[387] * solution[88]) - lu[388] * solution[93]) / lu[367]);
  solution[62] = (((((work[62] - lu[346] * solution[77]) - lu[347] * solution[79]) - lu[348] * solution[83]) - lu[349] * solution[93]) / lu[345]);
  solution[61] = (((((work[61] - lu[339] * solution[77]) - lu[340] * solution[79]) - lu[341] * solution[83]) - lu[342] * solution[93]) / lu[338]);
  solution[60] = ((((((((((((((((((((((work[60] - lu[317] * solution[61]) - lu[318] * solution[62]) - lu[319] * solution[63]) - lu[320] * solution[64]) - lu[321] * solution[65]) - lu[322] * solution[66]) - lu[323] * solution[67]) - lu[324] * solution[73]) - lu[325] * solution[74]) - lu[326] * solution[75]) - lu[327] * solution[76]) - lu[328] * solution[77]) - lu[329] * solution[78]) - lu[330] * solution[79]) - lu[331] * solution[80]) - lu[332] * solution[83]) - lu[333] * solution[85]) - lu[334] * solution[86]) - lu[335] * solution[87]) - lu[336] * solution[88]) - lu[337] * solution[93]) / lu[316]);
  solution[59] = ((((((((work[59] - lu[300] * solution[61]) - lu[301] * solution[68]) - lu[302] * solution[72]) - lu[303] * solution[77]) - lu[304] * solution[79]) - lu[305] * solution[83]) - lu[306] * solution[93]) / lu[299]);
  solution[58] = (((((((((((((((((((((((work[58] - lu[269] * solution[60]) - lu[270] * solution[61]) - lu[271] * solution[62]) - lu[272] * solution[63]) - lu[273] * solution[64]) - lu[274] * solution[65]) - lu[275] * solution[66]) - lu[276] * solution[67]) - lu[277] * solution[73]) - lu[278] * solution[74]) - lu[279] * solution[75]) - lu[280] * solution[76]) - lu[281] * solution[77]) - lu[282] * solution[78]) - lu[283] * solution[79]) - lu[284] * solution[80]) - lu[285] * solution[83]) - lu[286] * solution[85]) - lu[287] * solution[86]) - lu[288] * solution[87]) - lu[289] * solution[88]) - lu[290] * solution[93]) / lu[268]);
  solution[57] = (((((work[57] - lu[248] * solution[77]) - lu[249] * solution[79]) - lu[250] * solution[83]) - lu[251] * solution[93]) / lu[247]);
  solution[56] = (work[56] / lu[246]);
  solution[55] = ((((((work[55] - lu[241] * solution[61]) - lu[242] * solution[77]) - lu[243] * solution[79]) - lu[244] * solution[83]) - lu[245] * solution[93]) / lu[240]);
  solution[54] = (((((work[54] - lu[235] * solution[77]) - lu[236] * solution[79]) - lu[237] * solution[83]) - lu[238] * solution[93]) / lu[234]);
  solution[53] = ((((((work[53] - lu[229] * solution[61]) - lu[230] * solution[77]) - lu[231] * solution[79]) - lu[232] * solution[83]) - lu[233] * solution[93]) / lu[228]);
  solution[52] = (((((work[52] - lu[223] * solution[77]) - lu[224] * solution[79]) - lu[225] * solution[83]) - lu[226] * solution[93]) / lu[222]);
  solution[51] = (((((((((((((((((((((((((((((work[51] - lu[194] * solution[52]) - lu[195] * solution[53]) - lu[196] * solution[54]) - lu[197] * solution[55]) - lu[198] * solution[56]) - lu[199] * solution[57]) - lu[200] * solution[60]) - lu[201] * solution[61]) - lu[202] * solution[62]) - lu[203] * solution[63]) - lu[204] * solution[64]) - lu[205] * solution[65]) - lu[206] * solution[66]) - lu[207] * solution[67]) - lu[208] * solution[73]) - lu[209] * solution[74]) - lu[210] * solution[75]) - lu[211] * solution[76]) - lu[212] * solution[77]) - lu[213] * solution[78]) - lu[214] * solution[79]) - lu[215] * solution[80]) - lu[216] * solution[83]) - lu[217] * solution[85]) - lu[218] * solution[86]) - lu[219] * solution[87]) - lu[220] * solution[88]) - lu[221] * solution[93]) / lu[193]);
  solution[50] = ((((((((((((((((((((((((work[50] - lu[161] * solution[51]) - lu[162] * solution[52]) - lu[163] * solution[53]) - lu[164] * solution[54]) - lu[165] * solution[55]) - lu[166] * solution[56]) - lu[167] * solution[57]) - lu[168] * solution[60]) - lu[169] * solution[61]) - lu[170] * solution[62]) - lu[171] * solution[65]) - lu[172] * solution[66]) - lu[173] * solution[67]) - lu[174] * solution[77]) - lu[175] * solution[78]) - lu[176] * solution[79]) - lu[177] * solution[80]) - lu[178] * solution[83]) - lu[179] * solution[85]) - lu[180] * solution[86]) - lu[181] * solution[87]) - lu[182] * solution[88]) - lu[183] * solution[93]) / lu[160]);
  solution[49] = (((work[49] - lu[149] * solution[77]) - lu[150] * solution[79]) / lu[148]);
  solution[48] = ((work[48] - lu[147] * solution[77]) / lu[146]);
  solution[47] = ((work[47] - lu[145] * solution[77]) / lu[144]);
  solution[46] = ((work[46] - lu[143] * solution[77]) / lu[142]);
  solution[45] = ((work[45] - lu[141] * solution[77]) / lu[140]);
  solution[44] = ((work[44] - lu[139] * solution[77]) / lu[138]);
  solution[43] = ((((((((((((((((work[43] - lu[123] * solution[44]) - lu[124] * solution[45]) - lu[125] * solution[47]) - lu[126] * solution[50]) - lu[127] * solution[52]) - lu[128] * solution[53]) - lu[129] * solution[54]) - lu[130] * solution[55]) - lu[131] * solution[57]) - lu[132] * solution[60]) - lu[133] * solution[61]) - lu[134] * solution[77]) - lu[135] * solution[79]) - lu[136] * solution[83]) - lu[137] * solution[88]) / lu[122]);
  solution[42] = ((work[42] - lu[121] * solution[77]) / lu[120]);
  solution[41] = ((((work[41] - lu[117] * solution[77]) - lu[118] * solution[78]) - lu[119] * solution[86]) / lu[116]);
  solution[40] = ((((work[40] - lu[113] * solution[77]) - lu[114] * solution[80]) - lu[115] * solution[86]) / lu[112]);
  solution[39] = ((((work[39] - lu[109] * solution[48]) - lu[110] * solution[51]) - lu[111] * solution[77]) / lu[108]);
  solution[38] = ((work[38] - lu[107] * solution[77]) / lu[106]);
  solution[37] = (((((work[37] - lu[102] * solution[44]) - lu[103] * solution[46]) - lu[104] * solution[77]) - lu[105] * solution[79]) / lu[101]);
  solution[36] = ((((work[36] - lu[98] * solution[44]) - lu[99] * solution[46]) - lu[100] * solution[77]) / lu[97]);
  solution[35] = ((((work[35] - lu[94] * solution[44]) - lu[95] * solution[46]) - lu[96] * solution[77]) / lu[93]);
  solution[34] = ((((((work[34] - lu[88] * solution[56]) - lu[89] * solution[76]) - lu[90] * solution[77]) - lu[91] * solution[78]) - lu[92] * solution[79]) / lu[87]);
  solution[33] = (((((((work[33] - lu[80] * solution[56]) - lu[81] * solution[67]) - lu[82] * solution[77]) - lu[83] * solution[78]) - lu[84] * solution[79]) - lu[85] * solution[83]) / lu[79]);
  solution[32] = ((((work[32] - lu[76] * solution[77]) - lu[77] * solution[78]) - lu[78] * solution[80]) / lu[75]);
  solution[31] = (((work[31] - lu[73] * solution[78]) - lu[74] * solution[81]) / lu[72]);
  solution[30] = (((((work[30] - lu[68] * solution[46]) - lu[69] * solution[54]) - lu[70] * solution[77]) - lu[71] * solution[79]) / lu[67]);
  solution[29] = (((((((work[29] - lu[61] * solution[52]) - lu[62] * solution[53]) - lu[63] * solution[54]) - lu[64] * solution[57]) - lu[65] * solution[61]) - lu[66] * solution[79]) / lu[60]);
  solution[28] = (((work[28] - lu[58] * solution[50]) - lu[59] * solution[78]) / lu[57]);
  solution[27] = ((work[27] - lu[56] * solution[77]) / lu[55]);
  solution[26] = ((((((work[26] - lu[50] * solution[34]) - lu[51] * solution[56]) - lu[52] * solution[76]) - lu[53] * solution[77]) - lu[54] * solution[78]) / lu[49]);
  solution[25] = (((work[25] - lu[46] * solution[56]) - lu[47] * solution[77]) / lu[45]);
  solution[24] = ((((work[24] - lu[42] * solution[56]) - lu[43] * solution[67]) - lu[44] * solution[77]) / lu[41]);
  solution[23] = ((((((work[23] - lu[36] * solution[34]) - lu[37] * solution[56]) - lu[38] * solution[76]) - lu[39] * solution[77]) - lu[40] * solution[78]) / lu[35]);
  solution[22] = ((((work[22] - lu[32] * solution[25]) - lu[33] * solution[56]) - lu[34] * solution[77]) / lu[31]);
  solution[21] = (((work[21] - lu[29] * solution[51]) - lu[30] * solution[74]) / lu[28]);
  solution[20] = (((work[20] - lu[26] * solution[51]) - lu[27] * solution[73]) / lu[25]);
  solution[19] = (work[19] / lu[24]);
  solution[18] = (((work[18] - lu[22] * solution[51]) - lu[23] * solution[63]) / lu[21]);
  solution[17] = ((((work[17] - lu[18] * solution[50]) - lu[19] * solution[51]) - lu[20] * solution[56]) / lu[17]);
  solution[16] = (work[16] / lu[16]);
  solution[15] = (work[15] / lu[15]);
  solution[14] = (work[14] / lu[14]);
  solution[13] = (work[13] / lu[13]);
  solution[12] = (work[12] / lu[12]);
  solution[11] = (work[11] / lu[11]);
  solution[10] = (work[10] / lu[10]);
  solution[9] = (work[9] / lu[9]);
  solution[8] = (work[8] / lu[8]);
  solution[7] = (work[7] / lu[7]);
  solution[6] = (work[6] / lu[6]);
  solution[5] = (work[5] / lu[5]);
  solution[4] = (work[4] / lu[4]);
  solution[3] = (work[3] / lu[3]);
  solution[2] = (work[2] / lu[2]);
  solution[1] = (work[1] / lu[1]);
  solution[0] = (work[0] / lu[0]);
}
#if defined(MKPP_DEFINE_HOST_KERNELS)
void
#else
KOKKOS_INLINE_FUNCTION void
#endif
solve_plan(const double* __restrict__ lu, const double* __restrict__ rhs, double* __restrict__ solution) {
  constexpr int N = 96;
  double work[N];
  solve_plan_forward_chunk_0(lu, work, rhs);
  solve_plan_backward_chunk_0(lu, work, solution);
}
}  // namespace mkpp::generated::saprcnov::detail
