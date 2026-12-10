#pragma once
#include "accessor.hpp"
// CPU builds link separately optimized definitions; device builds retain visible bodies.
namespace mkpp::generated::cracmm2::detail {
void compute_rates_chunk_0(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_1(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_2(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_3(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_4(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_5(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_6(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_7(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_rates_chunk_8(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_0(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_1(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_2(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_3(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_4(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_5(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_6(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_7(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_jacobian_chunk_8(const double*, double*, const double*, const double*, const double*, double, double, double);
void compute_thermal_table(double, double*);
void compute_shared_table(const double*, const double*, double*, double);
void factorize_plan_chunk_0(const double*, double*);
void factorize_plan_chunk_1(const double*, double*);
void factorize_plan_chunk_2(const double*, double*);
void factorize_plan_chunk_3(const double*, double*);
void factorize_plan_chunk_4(const double*, double*);
void factorize_plan_chunk_5(const double*, double*);
void factorize_plan_chunk_6(const double*, double*);
void factorize_plan_chunk_7(const double*, double*);
void factorize_plan_chunk_8(const double*, double*);
void factorize_plan_chunk_9(const double*, double*);
void factorize_plan_chunk_10(const double*, double*);
void factorize_plan_chunk_11(const double*, double*);
void factorize_plan_chunk_12(const double*, double*);
void factorize_plan_chunk_13(const double*, double*);
void factorize_plan_chunk_14(const double*, double*);
void factorize_plan_chunk_15(const double*, double*);
void factorize_plan_chunk_16(const double*, double*);
void factorize_plan(const double*, double*);
void solve_plan_forward_chunk_0(const double*, double*, const double*);
void solve_plan_forward_chunk_1(const double*, double*, const double*);
void solve_plan_backward_chunk_0(const double*, double*, const double*);
void solve_plan_backward_chunk_1(const double*, double*, const double*);
void solve_plan(const double*, const double*, double*);
void solve_lu(const double*, const double*, double*);
}  // namespace mkpp::generated::cracmm2::detail
