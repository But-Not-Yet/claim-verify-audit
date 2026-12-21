#!/usr/bin/env python3
"""Recompute the v9 release summaries from the frozen raw JSONL files.

No API calls, no network, no model weights. Run from the package root:
    python3 scripts/reproduce_results.py
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw"
DATA = ROOT / "results"


def load_jsonl(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_truth_dir():
    labels = {}
    groups = {}
    for panel in ("eval", "replication", "meeting"):
        for row in load_jsonl(DATA / "public_data" / panel / "truth.jsonl"):
            group_key = (panel, row["group"])
            groups[group_key] = [unit["id"] for unit in row["units"]]
            for unit in row["units"]:
                labels[unit["id"]] = int(unit["y"])
    return labels, groups


def load_reserve_truth():
    labels = {}
    groups = {}
    for row in load_jsonl(DATA / "truth_cal.jsonl"):
        groups[row["group"]] = [unit["id"] for unit in row["units"]]
        for unit in row["units"]:
            labels[unit["id"]] = int(unit["y"])
    return labels, groups


def load_scores(filename):
    out = {}
    for row in load_jsonl(DATA / "minicheck" / filename):
        for unit in row["units"]:
            out[unit["id"]] = float(unit["score"])
    return out


def group_verdicts(rows, mode_key, kind=None):
    """Map (group, mode, kind) -> {sentence_id: 'S' or 'U'}."""
    out = collections.defaultdict(dict)
    for row in rows:
        if row.get("status") != "ok":
            continue
        mode = row.get(mode_key)
        if kind is not None and row.get("kind") != kind:
            continue
        key = (row.get("panel"), row.get("group"), mode)
        units = row.get("units") or []
        verdicts = row.get("verdicts") or []
        if len(units) != len(verdicts):
            raise ValueError(f"units/verdicts length mismatch: {key}")
        for unit_id, verdict in zip(units, verdicts):
            if verdict not in ("S", "U"):
                raise ValueError(f"invalid verdict {verdict!r} for {unit_id}")
            out[key][unit_id] = verdict
    return out


def tally(groups, labels, verdict_map, key_fn, fallback=None):
    tp = fp = fn = 0
    for group_key, unit_ids in groups.items():
        source_map = verdict_map.get(key_fn(group_key), {})
        for unit_id in unit_ids:
            verdict = source_map.get(unit_id)
            if verdict is None and fallback is not None:
                verdict = fallback.get((group_key, unit_id))
            alert = verdict == "U"
            truth = labels[unit_id]
            if alert and truth == 1:
                tp += 1
            elif alert and truth == 0:
                fp += 1
            elif not alert and truth == 1:
                fn += 1
    return {"tp": tp, "fp": fp, "fn": fn}


def total_cost(rows):
    return round(sum(float((row.get("raw") or {}).get("usage", {}).get("cost") or 0) for row in rows), 6)


def main():
    labels, groups = load_truth_dir()
    primary_rows = load_jsonl(RAW / "p1_main_results.jsonl")
    batch_map = group_verdicts(primary_rows, "mode")
    batch = tally(groups, labels, batch_map, lambda key: (key[0], key[1], "batch"))
    # For sources with no single call (m=1), the frozen protocol reuses batch.
    single_fallback_map = {}
    for (panel, group, mode), values in batch_map.items():
        if mode == "single":
            for unit_id, verdict in values.items():
                single_fallback_map[((panel, group), unit_id)] = verdict
    for (panel, group, mode), values in batch_map.items():
        if mode == "batch":
            if not any(k[0] == panel and k[1] == group and k[2] == "single" for k in batch_map):
                for unit_id, verdict in values.items():
                    single_fallback_map[((panel, group), unit_id)] = verdict
    single = tally(groups, labels, batch_map, lambda key: (key[0], key[1], "single"), single_fallback_map)

    primary_top3_rows = load_jsonl(RAW / "p1a_main_results.jsonl")
    top3_map = group_verdicts(primary_top3_rows, "kind")
    # For m<=3 the frozen protocol reuses the full batch; for m>3 only selected units alert.
    def top3_tally(kind):
        tp = fp = fn = 0
        selected_map = top3_map
        length_groups = {
            (group_panel, group_name)
            for (group_panel, group_name, record_kind) in selected_map
            if record_kind == "length"
        }
        for group_key, unit_ids in groups.items():
            chosen = selected_map.get((group_key[0], group_key[1], kind), {})
            minicheck_values = selected_map.get((group_key[0], group_key[1], "minicheck"), {})
            for unit_id in unit_ids:
                if unit_id in chosen:
                    alert = chosen[unit_id] == "U"
                elif len(unit_ids) <= 3:
                    alert = batch_map.get((group_key[0], group_key[1], "batch"), {}).get(unit_id) == "U"
                elif kind == "length" and group_key not in length_groups:
                    # Selectors are identical for this source; the single stored call is reused.
                    alert = minicheck_values.get(unit_id) == "U"
                else:
                    alert = False
                truth = labels[unit_id]
                if alert and truth == 1:
                    tp += 1
                elif alert and truth == 0:
                    fp += 1
                elif not alert and truth == 1:
                    fn += 1
        return {"tp": tp, "fp": fp, "fn": fn}
    top3_mc = top3_tally("minicheck")
    top3_len = top3_tally("length")

    primary_three_way_rows = load_jsonl(RAW / "p1b_main_results.jsonl")
    p1b_map = group_verdicts(primary_three_way_rows, "kind")
    scores = {}
    for filename in ("scores_eval.jsonl", "scores_replication.jsonl", "scores_meeting.jsonl"):
        scores.update(load_scores(filename))
    three_way = {"tp": 0, "fp": 0, "fn": 0}
    for group_key, unit_ids in groups.items():
        chosen = p1b_map.get((group_key[0], group_key[1], "3way"), {})
        for unit_id in unit_ids:
            score = scores[unit_id]
            if score >= 0.8:
                alert = True
            elif score < 0.2:
                alert = False
            elif unit_id in chosen:
                alert = chosen[unit_id] == "U"
            else:
                alert = batch_map.get((group_key[0], group_key[1], "single"), {}).get(unit_id) == "U"
            truth = labels[unit_id]
            if alert and truth == 1:
                three_way["tp"] += 1
            elif alert and truth == 0:
                three_way["fp"] += 1
            elif not alert and truth == 1:
                three_way["fn"] += 1

    reserve_labels, reserve_groups = load_reserve_truth()
    reserve_rows = load_jsonl(RAW / "p3_main_results.jsonl")
    p3_map = group_verdicts(reserve_rows, "mode")
    def reserve_tally(mode):
        tp = fp = fn = 0
        for group, unit_ids in reserve_groups.items():
            chosen = p3_map.get(("reserve", group, mode), {})
            for unit_id in unit_ids:
                alert = chosen.get(unit_id) == "U"
                truth = reserve_labels[unit_id]
                if alert and truth == 1:
                    tp += 1
                elif alert and truth == 0:
                    fp += 1
                elif not alert and truth == 1:
                    fn += 1
        return {"tp": tp, "fp": fp, "fn": fn}
    p3_batch = reserve_tally("batch")
    p3_single = reserve_tally("single")
    reserve_mb_rows = load_jsonl(RAW / "p3_mb_main_results.jsonl")
    p3_mb_map = group_verdicts(reserve_mb_rows, "mode")
    # Separate top3 kinds from the raw records directly.
    per_kind = {}
    for row in reserve_mb_rows:
        if row.get("status") != "ok":
            continue
        key = (row["mode"], row.get("kind"))
        per_kind.setdefault(key, {})
        for unit_id, verdict in zip(row["units"], row["verdicts"]):
            per_kind[key][unit_id] = verdict
    def reserve_top3(kind):
        out = {"tp": 0, "fp": 0, "fn": 0}
        chosen = per_kind.get(("top3", kind), {})
        minicheck_values = per_kind.get(("top3", "minicheck"), {})
        length_groups = {row["group"] for row in reserve_mb_rows if row.get("mode") == "top3" and row.get("kind") == "length"}
        for group, unit_ids in reserve_groups.items():
            for unit_id in unit_ids:
                if unit_id in chosen:
                    alert = chosen[unit_id] == "U"
                elif len(unit_ids) <= 3:
                    alert = p3_map.get(("reserve", group, "batch"), {}).get(unit_id) == "U"
                elif kind == "length" and group not in length_groups:
                    alert = minicheck_values.get(unit_id) == "U"
                else:
                    alert = False
                truth = reserve_labels[unit_id]
                if alert and truth == 1:
                    out["tp"] += 1
                elif alert and truth == 0:
                    out["fp"] += 1
                elif not alert and truth == 1:
                    out["fn"] += 1
        return out
    p3_mc = reserve_top3("minicheck")
    p3_len = reserve_top3("length")
    reserve_scores = load_scores("scores_cal.jsonl")
    p3_three = {"tp": 0, "fp": 0, "fn": 0}
    chosen3 = per_kind.get(("3way", "3way"), {})
    for group, unit_ids in reserve_groups.items():
        for unit_id in unit_ids:
            score = reserve_scores[unit_id]
            if score >= 0.8:
                alert = True
            elif score < 0.2:
                alert = False
            elif unit_id in chosen3:
                alert = chosen3[unit_id] == "U"
            else:
                alert = p3_map.get(("reserve", group, "single"), {}).get(unit_id) == "U"
            truth = reserve_labels[unit_id]
            if alert and truth == 1:
                p3_three["tp"] += 1
            elif alert and truth == 0:
                p3_three["fp"] += 1
            elif not alert and truth == 1:
                p3_three["fn"] += 1

    cross_family_rows = load_jsonl(RAW / "p2plus_main_results.jsonl")
    p2_summary = {}
    for model_key in ("hy4-flash", "deepseek-v4.1-flash-1214"):
        rows = [row for row in cross_family_rows if row.get("model_key") == model_key]
        row_map = collections.defaultdict(dict)
        for row in rows:
            if row.get("status") != "ok":
                continue
            key = (row["mode"], row.get("kind") or "")
            for unit_id, verdict in zip(row["units"], row["verdicts"]):
                row_map[key][unit_id] = verdict
        def p2_tally(mode):
            tp = fp = fn = 0
            for group, unit_ids in reserve_groups.items():
                for unit_id in unit_ids:
                    alert = row_map.get((mode, ""), {}).get(unit_id) == "U"
                    truth = reserve_labels[unit_id]
                    if alert and truth == 1: tp += 1
                    elif alert and truth == 0: fp += 1
                    elif not alert and truth == 1: fn += 1
            return {"tp": tp, "fp": fp, "fn": fn}
        def p2_top3(kind):
            tp = fp = fn = 0
            chosen = row_map.get(("top3", kind), {})
            minicheck_values = row_map.get(("top3", "minicheck"), {})
            length_groups = {row["group"] for row in rows if row.get("mode") == "top3" and row.get("kind") == "length"}
            for group, unit_ids in reserve_groups.items():
                for unit_id in unit_ids:
                    if unit_id in chosen:
                        alert = chosen[unit_id] == "U"
                    elif len(unit_ids) <= 3:
                        alert = row_map.get(("batch", ""), {}).get(unit_id) == "U"
                    elif kind == "length" and group not in length_groups:
                        alert = minicheck_values.get(unit_id) == "U"
                    else:
                        alert = False
                    truth = reserve_labels[unit_id]
                    if alert and truth == 1: tp += 1
                    elif alert and truth == 0: fp += 1
                    elif not alert and truth == 1: fn += 1
            return {"tp": tp, "fp": fp, "fn": fn}
        p2_three = {"tp": 0, "fp": 0, "fn": 0}
        chosen = row_map.get(("3way", "3way"), {})
        for group, unit_ids in reserve_groups.items():
            for unit_id in unit_ids:
                score = reserve_scores[unit_id]
                if score >= 0.8: alert = True
                elif score < 0.2: alert = False
                elif unit_id in chosen: alert = chosen[unit_id] == "U"
                else: alert = row_map.get(("single", ""), {}).get(unit_id) == "U"
                truth = reserve_labels[unit_id]
                if alert and truth == 1: p2_three["tp"] += 1
                elif alert and truth == 0: p2_three["fp"] += 1
                elif not alert and truth == 1: p2_three["fn"] += 1
        p2_summary[model_key] = {"batch": p2_tally("batch"), "single": p2_tally("single"), "top3_minicheck": p2_top3("minicheck"), "top3_length": p2_top3("length"), "three_way": p2_three, "rows": len(rows), "cost": total_cost(rows)}

    exp2 = load_jsonl(RAW / "exp2_results.jsonl")
    exp2_by_job = collections.defaultdict(dict)
    for row in exp2:
        exp2_by_job[row.get("job_sha256")][row.get("condition")] = row.get("verdict")
    identical = sum(1 for pair in exp2_by_job.values() if pair.get("full_report") == pair.get("no_report"))
    flipped = sum(1 for pair in exp2_by_job.values() if pair.get("full_report") != pair.get("no_report") and pair.get("full_report") is not None and pair.get("no_report") is not None)

    g0_rows = load_jsonl(RAW / "g0_calls.jsonl") + load_jsonl(RAW / "g0_16_balanced_calls.jsonl")
    g0_cost = round(sum(float((row.get("raw") or {}).get("usage", {}).get("cost") or 0) for row in g0_rows), 6)

    p0b_summary = {}
    p0b_calls = {}
    for label, filename in (("on", "p0b_on_results.jsonl"), ("off", "p0b_off_results.jsonl")):
        records = [row for row in load_jsonl(RAW / filename) if row.get("record") == "call"]
        final = records[-1].get("prefix_cache_delta", {}) if records else {}
        queries = final.get("prefix_cache_queries_total", 0) or 0
        hits = final.get("prefix_cache_hits_total", 0) or 0
        p0b_summary[label] = {"calls": len(records), "ok": sum(row.get("status") == "ok" for row in records), "queries": queries, "hits": hits, "hit_rate": round(hits / queries, 6) if queries else 0.0}
        p0b_calls[label] = {}
        for row in records:
            wave = str(row.get("wave", "")).replace("_on", "").replace("_off", "")
            for unit_id, verdict in zip(row.get("units", []), row.get("verdict_tokens", [])):
                if verdict not in ("S", "U"):
                    raise ValueError(f"invalid p0b verdict {verdict!r} for {unit_id}")
                p0b_calls[label][(wave, unit_id)] = verdict
    common_units = sorted(set(p0b_calls["on"]) & set(p0b_calls["off"]))
    p0b_summary["compared_sentences"] = len(common_units)
    p0b_summary["verdict_flips"] = sum(p0b_calls["on"][u] != p0b_calls["off"][u] for u in common_units)

    p0a = load_jsonl(RAW / "p0a_results.jsonl")
    p0a_prompt = collections.defaultdict(set)
    for row in p0a:
        if row.get("status") == "ok":
            p0a_prompt[(row.get("ub"), row.get("source_id"))].add((row.get("timings") or {}).get("prompt_n"))

    summary = {
        "primary_343": {"batch": batch, "single_fallback": single, "calls": len(primary_rows), "cost": total_cost(primary_rows)},
        "primary_top3": {"minicheck": top3_mc, "length": top3_len, "calls": len(primary_top3_rows), "cost": total_cost(primary_top3_rows)},
        "primary_three_way": {**three_way, "calls": len(primary_three_way_rows), "cost": total_cost(primary_three_way_rows)},
        "reserve_80": {"batch": p3_batch, "single": p3_single, "top3_minicheck": p3_mc, "top3_length": p3_len, "three_way": p3_three, "full_calls": len(reserve_rows), "mb_calls": len(reserve_mb_rows), "cost": round(total_cost(reserve_rows) + total_cost(reserve_mb_rows), 6)},
        "p2_plus": p2_summary,
        "exp2": {"calls": len(exp2), "pairs": len(exp2_by_job), "identical": identical, "flipped": flipped, "cost": total_cost(exp2)},
        "g0": {"calls": len(g0_rows), "cost": g0_cost, "providers": sorted({(row.get("raw") or {}).get("provider") for row in g0_rows})},
        "p0a": {"calls": len(p0a), "ok": sum(row.get("status") == "ok" for row in p0a), "prompt_n_by_ub": {str(ub): 0 for ub in (128, 256, 512)}},
        "p0b": p0b_summary,
    }
    for ub in (128, 256, 512):
        summary["p0a"]["prompt_n_by_ub"][str(ub)] = sorted({list(value)[0] for (key_ub, source_id), value in p0a_prompt.items() if key_ub == ub and value})
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    (ROOT / "receipts" / "reproduced_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
