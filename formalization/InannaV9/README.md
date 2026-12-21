# InannaV9 Lean formalization

Lean 4.36.0 + Mathlib v4.36.0. No input data or model calls.

- `InannaV9/Core.lean`: six core algebraic theorems.
- `InannaV9/PaperChecks.lean`: nine supplementary checks (four-part ARC composition, Table X rationals, sharp bounds, fixed-pool FN/TP relation, decision rule).

Build:

```bash
export PATH="$HOME/.elan/bin:$PATH"
./verify.sh
```

Scope: exact algebraic identities only; empirical counts, labels, overlap, and price model are assumptions.
