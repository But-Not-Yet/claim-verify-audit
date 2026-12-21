# Claim Verification Audit — v9 reproduction

Code and numeric results for the v9 claim-verification measurement audit. No prompts, no model response text, and no third-party corpora are included.

## Reproduce

```bash
./check_repro.sh
```

## Contents

- `scripts/reproduce_results.py` — deterministic re-analysis from numeric results.
- `results/` — numeric labels, scores, verdicts, token usage, costs, and request hashes.
- `receipts/reproduced_summary.json` — machine-readable summary.
- `formalization/InannaV9/` — Lean 4.36.0/Mathlib proofs (15 theorems; no data or model calls).
- `MANIFEST.sha256` — hashes for this package.
- `HASH_PROVENANCE.md` — coverage and status of request hashes.

Full experimental reproduction requires upstream datasets and model access; the released package covers the verification results and selected serving measurements, not every paper table.

## License

Code: MIT (`LICENSE`). Upstream dataset terms apply to data obtained separately.
