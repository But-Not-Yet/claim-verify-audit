# Request-hash provenance

- `results/raw/p1_main_results.jsonl`: `request_sha256` is the hash of the actual released request object where present (**526/2,034** rows). The remaining **1,508/2,034** rows have no stored request hash.
- `results/raw/p1_schedule.jsonl`: the 526 non-empty hashes are from an earlier prompt template and are stored as `legacy_request_sha256`; they are **not** expected to match the final request hashes.
- `p1a`, `p1b`, `p3`, and `p2plus` raw records do not carry request hashes.
- Treat absent/legacy hashes as unavailable provenance; do not use them as integrity checks for the final request body.

This is a documentation correction; no model verdicts or numeric results were changed.
