# Variable glossary and naming audit

## Stage names

The paper-stage names are canonical: `G0`, `P0a`, `P0b`, `P1`, `P1a`, `P1b`, `P3`, `P2-Plus`, `Exp2`. These names appear in directory names and in the `source` fields of some raw records.

## Raw record fields (JSONL)

| Field | Meaning |
|---|---|
| `panel` | `eval`, `replication`, `meeting`, or `reserve`. |
| `group` | Source/article/meeting key, e.g. `article:11317` or `meeting:...`. |
| `mode` | `batch`, `single`, `top3`, or `3way`. |
| `kind` | For Top-3 records: `minicheck` or `length`; for 3-way: `3way`. |
| `units` | Ordered list of sentence IDs; IDs look like `ragtruth:1480/3` or `tofu:.../2`. |
| `verdicts` | Ordered list of letters aligned with `units`; v9 35B uses `S` (supported) and `U` (unsupported). |
| `selected` | 1-based sentence numbers selected from the source; aligned with `units`. |
| `status` | `ok` or a parse/transport failure label. |
| `raw` | Complete provider response object, including `provider`, `model`, `choices`, `usage`, `cost`. |
| `usage.prompt_tokens` | Input tokens for the call. |
| `usage.completion_tokens` | Output tokens for the call. |
| `usage.prompt_tokens_details.cached_tokens` | Provider-reported cached input tokens where present. |
| `usage.completion_tokens_details.reasoning_tokens` | Must be 0 for v9 35B calls. |
| `truth_label` (`y` in upstream truth files) | 1 = unsupported/hallucinated, 0 = supported. |
| `y_strict`, `y_conflict`, `y_no_implicit` | Upstream label-definition variants retained for sensitivity checks. |
| `p_support` (MiniCheck) | Model support probability for the candidate sentence. |
| `score` (MiniCheck) | `1 - p_support`; higher means less supported. |
| `flag` (MiniCheck) | `int(not (p_support > 0.5))`. |
| `prefix_cache_delta` (P0b) | Cumulative delta of the `/metrics` counters from the start of the arm; use the **final** record, never a sum over records. |

## Analysis script names

`reproduce_results.py` uses descriptive names for derived values: `truth_labels`, `group_units`, `batch_verdicts`, `single_verdicts`, `selected_verdicts`, `top3_verdicts`, `three_way_verdicts`, `reserve_rows`, `cross_family_rows`, `prefix_cache_summary`. Standard metric abbreviations `tp`, `fp`, `fn` are used only as output keys; they are not used as input names.

## Audit actions completed

- Removed legacy `source` labels from public JSONL copies; the source group remains recoverable from `panel` + `group`.
- Removed absolute host paths and internal endpoint/title identifiers from sanitized P0b headers; `base_url` is normalized to `http://localhost:18080`.
- Removed provider request bodies from P0b call records; response usage/content and the frozen request plan remain.
- No API keys, credentials, access tokens, or private hostnames are present in the package.
- `truth_label` is documented as the upstream `y` field; the raw schema was not silently renamed.
- Top-3 `length` sources whose selected set is identical to MiniCheck reuse the stored MiniCheck verdict; the 10/31 dedupe sources are therefore not duplicated in the raw API calls. `reproduce_results.py` applies this fallback explicitly.
