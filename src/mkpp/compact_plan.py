"""Build compact numeric storage and ordered sparse LU traversal metadata."""

from typing import Any


def compact_plan(
    species_count: int,
    jacobian_entries: list[tuple[int, int, str]],
    permutation: list[int] | None,
    l_locations: set[tuple[int, int]],
    u_locations: set[tuple[int, int]],
    reciprocal_pivots: bool = False,
) -> dict[str, Any]:
    """Preserve row-wise Doolittle operation order while omitting structural zeros."""
    n = species_count
    order = permutation or list(range(n))
    if n <= 0 or len(order) != n or set(order) != set(range(n)):
        raise ValueError("FATAL ERROR: compact plan requires a complete species permutation")
    if any((i, i) not in u_locations for i in range(n)):
        raise ValueError("FATAL ERROR: compact LU plan is missing a diagonal pivot")
    if any(not (0 <= j < i < n) for i, j in l_locations) or any(not (0 <= i <= j < n) for i, j in u_locations):
        raise ValueError("FATAL ERROR: compact LU entries are outside their triangular structure")
    physical_j = [(i, j) for i, j, _ in jacobian_entries]
    inverse = {physical: logical for logical, physical in enumerate(order)}
    j_slots = {(inverse[i], inverse[j]): slot for slot, (i, j) in enumerate(physical_j)}
    w_locations = sorted(set(j_slots) | {(i, i) for i in range(n)})
    w_slots = {location: slot for slot, location in enumerate(w_locations)}
    lu_slots = {location: slot for slot, location in enumerate(sorted(l_locations | u_locations))}
    operations = []
    products = []
    for row in range(n):
        locations = [(row, column) for column in range(row, n) if (row, column) in u_locations]
        locations += [(lower, row) for lower in range(row + 1, n) if (lower, row) in l_locations]
        for i, j in locations:
            stop = row
            begin = len(products)
            for inner in range(stop):
                if (i, inner) in l_locations and (inner, j) in u_locations:
                    products.append((lu_slots[i, inner], lu_slots[inner, j]))
            operations.append(
                {
                    "output": lu_slots[i, j],
                    "w": w_slots.get((i, j), -1),
                    "begin": begin,
                    "end": len(products),
                    "diagonal": lu_slots[row, row] if i != row else -1,
                }
            )
    lower = []
    upper = []
    lower_offsets = [0]
    upper_offsets = [0]
    for row in range(n):
        lower.extend((column, lu_slots[row, column]) for column in range(row) if (row, column) in l_locations)
        upper.extend((column, lu_slots[row, column]) for column in range(row + 1, n) if (row, column) in u_locations)
        lower_offsets.append(len(lower))
        upper_offsets.append(len(upper))

    # Unrolled scalar expressions in the same Doolittle order as `operations`:
    # value = w_in (or 0) - sum(products); lu[out] = value [/ lu[diag]].
    # Emitting these straight-line recurrences lets the compiler keep the
    # compact arrays in registers/L1 and removes two indirect table loads per
    # product in the inner loop. The evaluation order (left-fold subtraction
    # over products in ascending inner index) is exactly the table loop's, so
    # results are bit-identical.
    def _terms(begin: int, end: int) -> list[str]:
        return [f"lu[{products[p][0]}] * lu[{products[p][1]}]" for p in range(begin, end)]

    def _fold(terms: list[str]) -> str:
        # Left-fold subtraction: ((t0 - t1) - t2) ... matching the table loop.
        if not terms:
            return "0.0"
        acc = terms[0]
        for term in terms[1:]:
            acc = f"({acc} - {term})"
        return acc

    def _sub_fold(base: str, terms: list[str]) -> str:
        # base - t0 - t1 - ... as a left fold starting from base.
        acc = base
        for term in terms:
            acc = f"({acc} - {term})"
        return acc

    # Reciprocal-pivot variant (experimental, NOT bit-identical): each pivot
    # row's L entries divide by the same diagonal; computing one reciprocal
    # per row and multiplying replaces ~(entries-per-row) divisions with one
    # division + multiplies. Rounding differs from division by <=1 ulp per
    # entry, amplified by the factorization recurrence. Gated by
    # `reciprocal_pivots` so the default artifact stays bit-identical.
    slot_to_loc = {slot: loc for loc, slot in lu_slots.items()}
    factorize_lines: list[str] = []
    for op in operations:
        out_row, out_col = slot_to_loc[op["output"]]
        base = f"w[{op['w']}]" if op["w"] >= 0 else "0.0"
        value = _sub_fold(base, _terms(op["begin"], op["end"]))
        if op["diagonal"] >= 0:
            if reciprocal_pivots:
                # op["diagonal"] is lu_slots[pivot_row, pivot_row]; the L
                # entry in column pivot_row divides by THAT pivot, whose
                # reciprocal was emitted right after its diagonal op.
                pivot_row = slot_to_loc[op["diagonal"]][0]
                value = f"({value} * inv_pivot[{pivot_row}])"
            else:
                value = f"({value} / lu[{op['diagonal']}])"
        factorize_lines.append(f"lu[{op['output']}] = {value};")
        if reciprocal_pivots and out_row == out_col:
            # This op just computed pivot (out_row, out_row); U-row ops for
            # outer row out_row precede the L-column ops consuming it.
            factorize_lines.append(f"inv_pivot[{out_row}] = 1.0 / lu[{op['output']}];")

    def _row_terms(offset_list: list[tuple[int, int]], row: int, offsets: list[int], var: str) -> list[str]:
        return [f"lu[{slot}] * {var}[{column}]" for column, slot in offset_list[offsets[row] : offsets[row + 1]]]

    diagonals = [lu_slots[i, i] for i in range(n)]

    # Chunked emission: splitting the straight-line recurrences into helpers
    # of ~256 operations bounds per-function optimizer work (a single 54k-line
    # function costs ~17 s at -O3 vs ~0.6 s for the table loop; chunked
    # helpers compile in ~1 s total and keep the no-indirection runtime win).
    def _chunked(lines: list[str]) -> list[list[str]]:
        size = 256
        return [lines[i : i + size] for i in range(0, len(lines), size)] or [[]]

    forward_lines = [
        f"work[{row}] = {_sub_fold(f'rhs[{row}]', _row_terms(lower, row, lower_offsets, 'work'))};" for row in range(n)
    ]
    backward_lines = []
    for row in range(n - 1, -1, -1):
        expr = _sub_fold(f"work[{row}]", _row_terms(upper, row, upper_offsets, "solution"))
        backward_lines.append(f"solution[{row}] = ({expr} / lu[{diagonals[row]}]);")

    return {
        "j_slots": j_slots,
        "w_locations": w_locations,
        "w_slots": w_slots,
        "lu_slots": lu_slots,
        "operations": operations,
        "products": products,
        "lower": lower,
        "upper": upper,
        "lower_offsets": lower_offsets,
        "upper_offsets": upper_offsets,
        "diagonals": diagonals,
        "factorize_lines": factorize_lines,
        "factorize_chunks": _chunked(factorize_lines),
        "reciprocal_pivots": reciprocal_pivots,
        "forward_lines": forward_lines,
        "forward_chunks": _chunked(forward_lines),
        "backward_lines": backward_lines,
        "backward_chunks": _chunked(backward_lines),
        "numeric_bytes": 8 * (max(1, len(j_slots)) + len(w_slots) + len(lu_slots)),
    }
