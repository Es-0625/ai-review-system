"""Independent saved-artifact audit. Standard library only; no service/search calls.
Prepared without opening ROOT/holdout. Use --execute only after parent release.
An audit pass reconciles bounded references and ledgers, not universal meaning.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import argparse
import ast
import hashlib
import json
import math
import os
import re
import sqlite3
import sys
import textwrap
import traceback
import unicodedata
import zlib

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent
OLD = ROOT.parent / "2026-11-12-02"
ARMS = ("body", "metadata", "improved")
EVIDENCE_STATES = ("correct_target", "wrong_target", "mixed_targets", "unannotated", "not_in_source", "malformed")
POLARITY_STATES = ("matched", "mismatched", "attribute_mismatch", "conflicting_reference", "unavailable", "missing", "invalid")
SCOPE_STATES = ("matched", "mismatched", "conflicting_reference", "unavailable", "missing", "invalid", "not_applicable")
ATTRIBUTE = {"approved": "approval", "not_approved": "approval", "done": "completion", "not_done": "completion"}
SCOPE_FIELDS = ("extent", "quantity", "total", "unit", "part_label", "expression")
CHECKS = Counter()
FAILURES = []

def load(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def lines(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf8").splitlines() if line.strip()]


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dump_new(path, value):
    with Path(path).open("x", encoding="utf8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, default=lambda item: sorted(item) if isinstance(item, set) else repr(item))
        stream.write("\n")


def test(condition, group, label, detail=None):
    CHECKS[group] += 1
    if not condition:
        FAILURES.append({"category": group, "check": label, "detail": detail})


def equivalent(left, right):
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(equivalent(left[key], right[key]) for key in left)
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        return len(left) == len(right) and all(equivalent(a, b) for a, b in zip(left, right))
    if isinstance(left, float) or isinstance(right, float):
        return isinstance(left, (float, int)) and isinstance(right, (float, int)) and math.isclose(left, right, rel_tol=1e-12, abs_tol=1e-12)
    return left == right


def same(left, right, group, label):
    test(equivalent(left, right), group, label, None if equivalent(left, right) else {"computed": left, "saved": right})


def subset_fields(computed, saved, group, label):
    same(computed, {key: saved.get(key) for key in computed}, group, label)


def norm(text):
    """Contract normalization: no semantic rewriting or interior punctuation removal."""
    folded = unicodedata.normalize("NFKC", text).lower()
    return "".join(folded.split()).strip(".,!?。;:\"' ")


def input_tokens(text):
    # Token conservation / stored index verification only, never scoring.
    return [word for word in unicodedata.normalize("NFKC", text).lower().split() if word != "문서"]


def file_set(folder):
    return {path.relative_to(ROOT).as_posix() for path in Path(folder).rglob("*") if path.is_file() and "__pycache__" not in path.parts}


def ledger(path, expected=None, base=ROOT, group="hashes"):
    value = load(path)
    rows = value["files"] if isinstance(value, dict) else value
    names = [row["path"] for row in rows]
    test(len(names) == len(set(names)), group, str(path.name) + ": no duplicate paths")
    if expected is not None:
        same(set(names), set(expected), group, str(path.name) + ": exact path coverage")
    missing, changed, byte_count = [], [], 0
    for row in rows:
        target = (base / row["path"]).resolve()
        if not target.is_relative_to(base.resolve()) or not target.is_file():
            missing.append(row["path"])
            continue
        size = target.stat().st_size
        byte_count += size
        if sha(target) != row["sha256"] or ("bytes" in row and row["bytes"] != size):
            changed.append(row["path"])
    test(not missing and not changed, group, str(path.name) + ": every hash and byte size", {"missing": missing, "changed": changed})
    return {"files": len(rows), "bytes": byte_count, "coverage_exact": expected is not None and set(names) == set(expected), "missing": missing, "changed": changed}


def response_metrics(task, response):
    positive = task["answerability"] == "answerable"
    gold = set(task["accepted_document_ids"])
    test(bool(gold) == positive, "labels", task["task_id"] + ": answerability matches gold presence")
    ok = response["ok"] is True
    result = response["data"]["results"] if ok else []
    ranks = [i + 1 for i, item in enumerate(result) if item["doc_id"] in gold]
    first = min(ranks) if ranks else None
    best_score = result[0]["score"] if result else None
    ties = [item["doc_id"] for item in result if item["score"] == best_score]
    return {"execution_ok": ok, "rank": first, "hit1": ok and first == 1 if positive else None,
            "hit3": ok and first is not None and first <= 3 if positive else None,
            "rr": float(Fraction(1, first)) if ok and first else 0,
            "result_count": len(result), "correct_empty": ok and not result if not positive else None,
            "false_positive": ok and bool(result) if not positive else None,
            "top_tie_ids": ties, "gold_in_top_tie": bool(gold.intersection(ties))}


def aggregate(rows):
    pos = [row for row in rows if row["answerability"] == "answerable"]
    neg = [row for row in rows if row["answerability"] == "unanswerable"]
    n = len(pos)
    output = {"answerable_total": n, "unanswerable_total": len(neg), "arms": {}, "pairs": {}}
    for arm in ARMS:
        ranks = [row[arm]["rank"] if row[arm]["execution_ok"] else None for row in pos]
        hit1, hit3 = sum(rank == 1 for rank in ranks), sum(rank is not None and rank <= 3 for rank in ranks)
        reciprocal_sum = sum((Fraction(1, rank) for rank in ranks if rank is not None), Fraction())
        output["arms"][arm] = {
            "hit1_correct": hit1, "hit3_correct": hit3, "mrr": float(reciprocal_sum / n) if n else None,
            "gold_retrieved": sum(rank is not None for rank in ranks),
            "correct_empty": sum(row[arm]["correct_empty"] is True for row in neg),
            "false_positive": sum(row[arm]["false_positive"] is True for row in neg),
            "execution_failures": sum(not row[arm]["execution_ok"] for row in rows),
            "top_tie_count": sum(len(row[arm]["top_tie_ids"]) > 1 for row in pos),
            "gold_in_top_tie": sum(row[arm]["gold_in_top_tie"] for row in pos),
            "hit1_rate": hit1 / n if n else None, "hit3_rate": hit3 / n if n else None}
    for before, after in (("body", "metadata"), ("body", "improved"), ("metadata", "improved")):
        gain = [row["task_id"] for row in pos if row[before]["rank"] != 1 and row[after]["rank"] == 1]
        loss = [row["task_id"] for row in pos if row[before]["rank"] == 1 and row[after]["rank"] != 1]
        output["pairs"][before + "_to_" + after] = {
            "gained_ids": gain, "lost_ids": loss, "gained": len(gain), "lost": len(loss),
            "unchanged": n - len(gain) - len(loss), "delta_percentage_points": (len(gain) - len(loss)) * 100 / n if n else None,
            "rank_improved": [row["task_id"] for row in pos if row[after]["rr"] > row[before]["rr"]],
            "rank_worsened": [row["task_id"] for row in pos if row[after]["rr"] < row[before]["rr"]]}
    return output


def actual_explanations(saved):
    return saved["improved"].get("candidate_explanations", {}) if saved["improved"]["execution_ok"] else {}


def semantic_diagnostics(tasks, saved_by_id):
    details, state_counts, supported, focus_spans = [], Counter(), [], []
    for task in tasks:
        exps = actual_explanations(saved_by_id[task["task_id"]])
        for doc_id, exp in exps.items():
            state = exp.get("state", {}).get("status", "unavailable")
            state_counts[state] += 1
            constraints = exp.get("query_constraints", {})
            q = unicodedata.normalize("NFKC", task["query"]).lower()
            focus = constraints.get("focus_text")
            backgrounds = constraints.get("background_texts")
            span_valid = isinstance(focus, str) and focus in q and isinstance(backgrounds, list) and all(isinstance(b, str) and b in q for b in backgrounds)
            test(span_valid, "query_spans", task["task_id"] + "/" + doc_id + ": normalized focus/background are query spans")
            if state == "supported":
                supported.append({"task_id": task["task_id"], "doc_id": doc_id, "query": task["query"],
                    "question_form": task.get("question_form", "other"), "query_constraints": constraints,
                    "saved_state": exp.get("state"), "target_evidence": exp.get("target_evidence"),
                    "is_gold_document": doc_id in task["accepted_document_ids"]})
        first = next(iter(exps.values()), {})
        focus_spans.append({"task_id": task["task_id"], "query": task["query"], "constraints": first.get("query_constraints")})
        form = task.get("question_form", "other")
        if form == "other":
            continue
        mode = "inquiry" if form.endswith("_inquiry") else "filter"
        expected_state = task.get("requested_state") if mode == "filter" else None
        actual = [exp["query_constraints"] for exp in exps.values()]
        correct = bool(actual) and all(item.get("question_mode") == mode and item.get("state_requirement", item.get("state")) == expected_state for item in actual)
        def status_for(ids):
            return [{"doc_id": ident, "status": exps[ident]["state"]["status"] if ident in exps else "unavailable"} for ident in ids]
        details.append({"task_id": task["task_id"], "question_form": form, "expected_mode": mode,
            "expected_state": expected_state, "form_correct": correct, "actual": actual[:1],
            "wrong_target_checks": status_for(task.get("wrong_target_document_ids", [])) if mode == "filter" else [],
            "gold_checks": status_for(task["accepted_document_ids"]) if mode == "filter" else []})
    filters = [item for item in details if item["expected_mode"] == "filter"]
    wrongs = [scope for item in details for scope in item["wrong_target_checks"]]
    result = {"form_total": len(details), "form_correct": sum(item["form_correct"] for item in details),
        "wrong_target_checked": sum(item["status"] != "unavailable" for item in wrongs),
        "wrong_target_supported": sum(item["status"] == "supported" for item in wrongs),
        "wrong_target_unavailable": sum(item["status"] == "unavailable" for item in wrongs),
        "filter_total": len(filters),
        "filter_gold_supported": sum(any(x["status"] == "supported" for x in item["gold_checks"]) for item in filters),
        "filter_gold_all_unknown": sum(bool(item["gold_checks"]) and all(x["status"] == "unknown" for x in item["gold_checks"]) for item in filters),
        "filter_gold_absent": sum(not item["gold_checks"] for item in filters),
        "filter_gold_unavailable": sum(any(x["status"] == "unavailable" for x in item["gold_checks"]) for item in filters),
        "by_form": {form: {"total": sum(item["question_form"] == form for item in details),
            "correct": sum(item["question_form"] == form and item["form_correct"] for item in details)} for form in sorted({item["question_form"] for item in details})},
        "details": details}
    return result, {"all_candidate_state_counts": dict(state_counts), "all_candidate_explanations": sum(state_counts.values()),
        "supported_candidates": supported, "query_focus_spans": focus_spans,
        "goldless_filter_ids": [item["task_id"] for item in filters if not item["gold_checks"]],
        "missing_gold_explanation_filter_ids": [item["task_id"] for item in filters if any(x["status"] == "unavailable" for x in item["gold_checks"])],
        "scope": "Saved classification output, not independent regeneration or universal semantic correctness."}


def alias_outcome(exps, catalog, business_id, owner):
    if not exps:
        return "unavailable", []
    details = []
    for exp in exps.values():
        constraints = exp.get("query_constraints")
        if not isinstance(constraints, dict) or not isinstance(constraints.get("target_terms"), list):
            item = {"topic": None, "businesses": [], "status": "unavailable"}
        else:
            topic = norm(" ".join(constraints["target_terms"]))
            matching = [(len(norm(alias)), business["business_id"]) for business in catalog["businesses"]
                if business["owner"] == owner for alias in business.get("aliases", []) if norm(alias) and norm(alias) in topic]
            longest = max((length for length, _ in matching), default=0)
            winners = sorted({ident for length, ident in matching if length == longest})
            if len(winners) > 1:
                state = "ambiguous"
            elif not winners:
                state = "unresolved"
            else:
                state = "matched" if winners[0] == business_id else "wrong_target"
            item = {"topic": topic, "businesses": winners, "status": state}
        details.append(item)
    states = {item["status"] for item in details}
    overall = sorted(states)[0] if len(states) == 1 else "inconsistent"
    unique = []
    for item in details:
        if item not in unique:
            unique.append(item)
    return overall, unique


def annotation_integrity(tasks, documents, catalog, focus_rows):
    businesses = {row["business_id"]: row for row in catalog["businesses"]}
    docs = {row["doc_id"]: row for row in documents}
    focus = {row["task_id"]: row for row in focus_rows}
    same(len(businesses), len(catalog["businesses"]), "annotations", "unique business identifiers")
    same(len({row["evidence_id"] for row in catalog["entries"]}), len(catalog["entries"]), "annotations", "unique evidence identifiers")
    same(len(focus), len(focus_rows), "annotations", "unique focus task identifiers")
    same(set(focus), {task["task_id"] for task in tasks}, "annotations", "focus covers every task exactly")
    for entry in catalog["entries"]:
        label = entry["evidence_id"]
        doc = docs[entry["doc_id"]]
        same(businesses[entry["business_id"]]["owner"], doc["owner"], "annotations", label + ": same owner")
        quoted = norm(entry["quote"])
        test(len(quoted) >= 10 and norm(doc.get("expected_text", doc.get("text", ""))).count(quoted) == 1, "annotations", label + ": unique source quote >= 10 normalized characters")
        test(entry["action"] in {"approval", "completion"} and entry["state"] in {"done", "not_done", "approved", "not_approved", "uncertain"}, "annotations", label + ": bounded action/state vocabulary")
        test(entry["state"] == "uncertain" or ATTRIBUTE.get(entry["state"]) == entry["action"], "annotations", label + ": state belongs to reference attribute")
        if 'claim_scope' in entry:
            valid = entry['action'] == 'completion' and scope_valid(entry['claim_scope'])
            test(valid and norm(entry['claim_scope']['expression']) in quoted, 'annotations', label + ': reference scope schema and source expression')
    for task in tasks:
        row = focus[task["task_id"]]
        same(businesses[row["business_id"]]["owner"], task["actor"], "annotations", task["task_id"] + ": focus owner")
        if 'focus_business_id' in task:
            same(task['focus_business_id'], row.get('canonical_business_id', row['business_id']), 'annotations', task['task_id'] + ': query canonical identity equals focus canonical provenance')
        test(bool(row["focus_quote"]) and row["focus_quote"] in task["query"] and all(q and q in task["query"] for q in row.get("background_quotes", [])), "annotations", task["task_id"] + ": authored quotes are literal query spans")
        for key in ("question_form", "requested_state"):
            if key in row:
                same(row[key], task.get(key), "annotations", task["task_id"] + ": " + key)
        if 'requested_scope' in row:
            valid = scope_valid(row['requested_scope'])
            test(valid and norm(row['requested_scope']['expression']) in norm(task['query']), 'annotations', task['task_id'] + ': requested reference schema and query expression')
    return {"passed": not any(item["category"] == "annotations" for item in FAILURES), "catalog_entries": len(catalog["entries"]),
        "focus_tasks": len(focus), "semantic_tasks": sum(task.get("question_form", "other") != "other" for task in tasks)}


def independent_polarity(identity, declarations, references, selected_action):
    """Decision table written locally from the frozen evidence contract."""
    explicit = [value for value in declarations if value is not None]
    result = {"declared_states": explicit, "reference_action": selected_action, "reference_states": []}
    if identity != "correct_target":
        status, reason = "unavailable", "source_or_business_not_verified"
    elif not explicit:
        status, reason = "missing", "no_declared_state"
    elif any(not isinstance(value, str) or value not in set(ATTRIBUTE) | {"uncertain"} for value in explicit):
        status, reason = "invalid", "invalid_declared_state"
    else:
        declared_attributes = {ATTRIBUTE[value] for value in explicit if value in ATTRIBUTE}
        resolved = selected_action
        if resolved is None and len(declared_attributes) == 1:
            resolved = sorted(declared_attributes)[0]
        result["reference_action"] = resolved
        if resolved is None:
            status, reason = "unavailable", "state_attribute_unresolved"
        elif any(attribute != resolved for attribute in declared_attributes):
            status, reason = "attribute_mismatch", "declared_state_has_different_attribute"
        else:
            reference_states = sorted({entry["state"] for entry in references if entry["action"] == resolved})
            result["reference_states"] = reference_states
            if not reference_states:
                status, reason = "unavailable", "no_same_attribute_reference"
            elif len(reference_states) > 1:
                status, reason = "conflicting_reference", "reference_states_disagree_no_selection"
            elif all(value == reference_states[0] for value in explicit):
                status, reason = "matched", "same_attribute_reference_agrees"
            else:
                status, reason = "mismatched", "declared_state_differs_from_reference"
    return {**result, "status": status, "reason": reason}


def audit_database(run, arm, snapshot, docs, metadata, candidates, reqmap, resmap, tasks, paired, usage, runtime, clock):
    state = run / "states" / arm
    database = state / "service.sqlite3"
    before_hash = sha(database)
    connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    connection.execute("PRAGMA query_only=ON")
    try:
        same(connection.execute("PRAGMA query_only").fetchone(), (1,), "sqlite", arm + ": query_only active")
        same(connection.execute("PRAGMA integrity_check").fetchall(), [("ok",)], "sqlite", arm + ": integrity")
        same(dict(connection.execute("SELECT key,value FROM settings")), {"clock": str(clock), "search_mode": arm}, "sqlite", arm + ": persisted clock and mode")
        for table, field in (("documents", "documents"), ("history", "history"), ("jobs", "jobs"), ("search_index", "index"), ("lifecycle", "lifecycle"), ("snapshots", "snapshots")):
            values = [json.loads(row[0]) for row in connection.execute("SELECT data FROM " + table + " ORDER BY owner_id,entity_id")]
            stable = lambda records: sorted(json.dumps(record, sort_keys=True, ensure_ascii=False) for record in records)
            same(stable(values), stable(snapshot[field]), "sqlite", arm + ": database/snapshot " + table)
        owners = sorted(candidates)
        same(connection.execute("SELECT owner_id,month,documents,queries FROM usage ORDER BY owner_id").fetchall(),
            [(owner, datetime.fromtimestamp(clock, timezone.utc).strftime("%Y-%m"), 12, usage[arm][owner]["monthly_queries"]) for owner in owners], "sqlite", arm + ": usage rows")
        receipts = set(connection.execute("SELECT owner_id,request_id FROM query_receipts"))
        same(receipts, {(task["actor"], "query-" + task["task_id"]) for task in tasks if paired[task["task_id"]][arm]["execution_ok"]}, "sqlite", arm + ": successful query receipts")
        records = connection.execute("SELECT owner_id,request_id,operation,succeeded,response,receipt,payload_hash FROM requests").fetchall()
        same(len(records), 144, "sqlite", arm + ": 144 request records")
        for owner, rid, operation, succeeded, response_json, receipt_json, payload_hash in records:
            req = reqmap[(arm, rid)]["request"]
            same((owner, operation), (runtime["token_map"][req["token"]], req["op"]), "sqlite", arm + "/" + rid + ": owner and operation")
            serialized = json.dumps({"op": req["op"], "args": req["args"]}, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
            same(payload_hash, hashlib.sha256(serialized.encode("utf8")).hexdigest(), "sqlite", arm + "/" + rid + ": independent payload hash")
            if operation == "search":
                same((succeeded, response_json, receipt_json), (0, None, None), "sqlite", arm + "/" + rid + ": content-free read ledger")
            else:
                same((bool(succeeded), json.loads(response_json)), (resmap[(arm, rid)]["response"]["ok"], resmap[(arm, rid)]["response"]), "sqlite", arm + "/" + rid + ": stored mutation response")
    finally:
        connection.close()
    same(before_hash, sha(database), "sqlite", arm + ": database bytes unchanged")
    return {"arm": arm, "uri_mode": "ro&immutable=1", "query_only": True, "sha256_before_and_after": before_hash, "request_records": len(records), "query_receipts": len(receipts)}


def audit_trial(name="holdout-01", dataset="holdout", historical=False, compare_evidence=True):
    run, bundle = ROOT / "reports" / name, ROOT / dataset / "bundle"
    tasks, docs = load(bundle / "tasks.json"), load(bundle / "assets/documents.json")
    metadata = {row["doc_id"]: row["recorded_ai_response"] for row in load(bundle / "assets/metadata.json")}
    docmap = {row["doc_id"]: row for row in docs}
    owners = sorted({row["owner"] for row in docs})
    candidates = {owner: sorted(row["doc_id"] for row in docs if row["owner"] == owner) for owner in owners}
    requests, responses, saved = lines(run / "requests.jsonl"), lines(run / "responses.jsonl"), lines(run / "paired-results.jsonl")
    paired, summary = {row["task_id"]: row for row in saved}, load(run / "summary.json")
    same((len(docs), len(tasks), len(owners)), (36, 72, 3), "trial", name + ": document/task/owner counts")
    same(Counter(task["answerability"] for task in tasks), Counter(answerable=60, unanswerable=12), "trial", name + ": answerability split")
    same({owner: len(ids) for owner, ids in candidates.items()}, {owner: 12 for owner in owners}, "trial", name + ": 12 candidates per owner")
    same([row["sequence"] for row in requests], list(range(1, 433)), "transcripts", name + ": request sequence")
    same([row["sequence"] for row in responses], list(range(1, 433)), "transcripts", name + ": response sequence")
    same([row["task_id"] for row in saved], [task["task_id"] for task in tasks], "transcripts", name + ": exact task order")
    reqmap, resmap = {}, {}
    for request_row, response_row in zip(requests, responses):
        request = request_row["request"]
        key = (request_row["arm"], request["request_id"])
        test(key not in reqmap, "transcripts", name + ": unique arm/request identifier")
        reqmap[key], resmap[key] = request_row, response_row
        same((request_row["sequence"], *key), (response_row["sequence"], response_row["arm"], response_row["request_id"]), "transcripts", name + ": request/response join")
        same(set(response_row["response"]), {"request_id", "ok", "state", "data", "error"}, "transcripts", name + ": response shape")
        same(response_row["response"]["request_id"], request["request_id"], "transcripts", name + ": response identifier")
    operations = Counter(row["request"]["op"] for row in requests)
    same(operations, Counter(ingest=108, process=108, search=216), "transcripts", name + ": operation counts")
    rows, orders = [], []
    for task in tasks:
        ident = task["task_id"]
        row = paired[ident]
        subset_fields(task, row, "labels", ident + ": paired task unchanged")
        record = dict(task)
        ordered = sorted((reqmap[(arm, "query-" + ident)] for arm in ARMS), key=lambda item: item["sequence"])
        order = [item["arm"] for item in ordered]
        orders.append(tuple(order))
        same(order, row["order"], "controls", ident + ": saved versus actual arm order")
        for arm in ARMS:
            key = arm, "query-" + ident
            raw = resmap[key]
            expected_request = {"request_id": key[1], "token": "synthetic-" + task["actor"] + "-token", "op": "search", "args": {"query": task["query"], "limit": 20}}
            same(reqmap[key]["request"], expected_request, "controls", ident + "/" + arm + ": only raw query and limit")
            same(row[arm]["response"], raw["response"], "transcripts", ident + "/" + arm + ": paired raw response")
            same(row[arm]["elapsed_ms"], raw["elapsed_ms"], "transcripts", ident + "/" + arm + ": paired raw latency")
            record[arm] = response_metrics(task, raw["response"])
            subset_fields(record[arm], row[arm], "metrics", ident + "/" + arm + ": all paired metrics")
            results = raw["response"]["data"]["results"] if raw["response"]["ok"] else []
            ids = [item["doc_id"] for item in results]
            test(len(ids) == len(set(ids)) and len(ids) <= 20 and set(ids).issubset(candidates[task["actor"]]), "controls", ident + "/" + arm + ": owner/limit/unique results")
            same(results, sorted(results, key=lambda item: (-item["score"], item["doc_id"])), "controls", ident + "/" + arm + ": stable ranked order")
            test(all(item["version"] == item["indexed_version"] == 1 and item["score"] > 0 and item["metadata"] == metadata[item["doc_id"]] for item in results), "controls", ident + "/" + arm + ": version/score/metadata")
            if arm == "improved":
                exps = actual_explanations(row)
                same(set(exps), set(candidates[task["actor"]]) if record[arm]["execution_ok"] else set(), "controls", ident + ": all candidate explanations")
                same(set(ids), {doc_id for doc_id, exp in exps.items() if exp["score"] > 0}, "controls", ident + ": positive explanation scores match results")
                test(all(item["score"] == exps[item["doc_id"]]["score"] for item in results), "controls", ident + ": explanation/result score agreement")
        rows.append(record)
    same(Counter(orders), Counter({order: 12 for order in permutations(ARMS)}), "controls", name + ": six balanced permutations")
    derived = aggregate(rows)
    subset_fields(derived, summary, "metrics", name + ": overall and all pairs")
    derived["by_kind"] = {kind: aggregate([row for row in rows if row["kind"] == kind]) for kind in sorted({task["kind"] for task in tasks})}
    derived["by_actor"] = {owner: aggregate([row for row in rows if row["actor"] == owner]) for owner in owners}
    same(derived["by_kind"], summary["by_kind"], "metrics", name + ": all kind groups")
    same(derived["by_actor"], summary["by_actor"], "metrics", name + ": all owner groups")
    derived["latency"] = {}
    for arm in ARMS:
        times = [resmap[(arm, "query-" + task["task_id"])]["elapsed_ms"] for task in tasks]
        derived["latency"][arm] = {"samples": len(times), "p95_ms": sorted(times)[math.ceil(.95 * len(times)) - 1]}
        subset_fields(derived["latency"][arm], summary["latency"][arm], "metrics", arm + ": nearest-rank p95")
    same(summary["public_requests"], len(requests), "trial", name + ": summary request count")
    same(summary["status"], "failed_responses" if any(not row[arm]["execution_ok"] for row in rows for arm in ARMS) else "completed", "trial", name + ": execution outcome")
    same(summary["live_service_ai_calls"], 0, "trial", name + ": recorded live AI calls")
    controls, runtime = load(run / "controls.json"), load(bundle / "runtime-contract.json")
    same(runtime["configuration"]["initial_user_quota"], {"monthly_docs": 100, "monthly_queries": 1000, "storage_bytes": 524288000}, "controls", name + ": identical declared quota contract")
    same((runtime["configuration"]["clock"], runtime["configuration"]["provider"], runtime["configuration"]["network"]), ("2026-11-11T00:00:00Z", "recorded", "disabled"), "controls", name + ": fixed runtime provider/network/clock")
    same(controls["candidate_sets"], candidates, "controls", name + ": candidate declarations")
    same((controls["limit"], controls["raw_query_only"], controls["search_mode_default"]), (20, True, "metadata"), "controls", name + ": declared input boundary/default")
    clock = int(datetime.fromisoformat(runtime["configuration"]["clock"].replace("Z", "+00:00")).timestamp())
    usage, snapshots, database_checks = load(run / "usage.json"), {}, []
    setup = load(run / "setup.json")
    same({(row["arm"], row["doc_id"]) for row in setup}, {(arm, doc["doc_id"]) for arm in ARMS for doc in docs}, "setup", name + ": complete setup coverage")
    test(len(setup) == 108 and all(row["ready_text_metadata_blob_index_match"] is True for row in setup), "setup", name + ": setup assertions")
    for arm in ARMS:
        before, after = load(run / (arm + "-before.json")), load(run / (arm + "-after.json"))
        same(before, after, "read_only_state", arm + ": all pre/post inspection fields unchanged")
        same(after["clock"], clock, "controls", arm + ": fixed clock")
        snapshots[arm] = after
        actual_docs, indexes = {row["doc_id"]: row for row in after["documents"]}, {row["doc_id"]: row for row in after["index"]}
        same(set(actual_docs), set(docmap), "setup", arm + ": document coverage")
        same(set(indexes), set(docmap), "setup", arm + ": index coverage")
        for doc_id, doc in docmap.items():
            actual = actual_docs[doc_id]
            same((actual["owner_id"], actual["state"], actual["version"], actual["text"], actual["metadata"], actual["original_sha256"]),
                (doc["owner"], "ready", 1, doc["expected_text"], metadata[doc_id], doc["sha256"]), "setup", arm + "/" + doc_id + ": stored document and metadata")
            content = actual["text"] if arm == "body" else " ".join([actual["text"], metadata[doc_id]["title"], metadata[doc_id]["category"], *metadata[doc_id]["tags"]])
            same(indexes[doc_id]["tokens"], dict(Counter(input_tokens(content))), "setup", arm + "/" + doc_id + ": independent index token counts")
            same((indexes[doc_id]["owner_id"], indexes[doc_id]["version"]), (doc["owner"], 1), "setup", arm + "/" + doc_id + ": index owner/version")
            same(actual["size_bytes"], (bundle / doc["path"]).stat().st_size, "setup", arm + "/" + doc_id + ": byte size")
            for operation, args, state in (("ingest", {"path": doc["path"], "client_document_id": doc_id}, "received"), ("process", {"doc_id": doc_id, "expected_version": 1}, "ready")):
                rid = operation + "-" + doc_id
                same(reqmap[(arm, rid)]["request"], {"request_id": rid, "token": "synthetic-" + doc["owner"] + "-token", "op": operation, "args": args}, "setup", arm + "/" + rid + ": raw setup request")
                response = resmap[(arm, rid)]["response"]
                test(response["ok"] is True and response["state"] == state, "setup", arm + "/" + rid + ": setup success state")
        for relative, expected_sha in after["blobs"].items():
            same(sha(run / "states" / arm / relative), expected_sha, "setup", arm + ": blob SHA-256")
        for owner in owners:
            expected_usage = {"monthly_documents": 12, "monthly_queries": sum(row["actor"] == owner and row[arm]["execution_ok"] for row in rows),
                "storage_bytes": sum(actual_docs[doc_id]["size_bytes"] for doc_id in candidates[owner]), "backup_bytes": 0}
            same(usage[arm][owner], expected_usage, "usage", arm + "/" + owner + ": independently reconstructed usage")
        database_checks.append(audit_database(run, arm, after, docs, metadata, candidates, reqmap, resmap, tasks, paired, usage, runtime, clock))
    same(snapshots["body"]["documents"], snapshots["metadata"]["documents"], "controls", "body/metadata same documents")
    same(snapshots["metadata"]["documents"], snapshots["improved"]["documents"], "controls", "metadata/improved same documents")
    same(snapshots["metadata"]["index"], snapshots["improved"]["index"], "controls", "metadata/improved same index")
    for first, last in (("body", "metadata"), ("metadata", "improved")):
        if all(row[arm]["execution_ok"] for row in rows for arm in (first, last)):
            same(usage[first], usage[last], "usage", first + "/" + last + ": same usage")
    expected_query_usage = {arm: {owner: sum(row["actor"] == owner and row[arm]["execution_ok"] for row in rows) for owner in owners} for arm in ARMS}
    subset_fields({"same_observed_usage": usage["body"] == usage["metadata"] == usage["improved"], "expected_queries": expected_query_usage}, load(run / "usage-validation.json"), "usage", "usage-validation derived from raw response success")
    code_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / "service/doc_service").rglob("*.py")} | {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("*.py")} | {"metrics.py", "run_comparison.py", "evidence_validation.py", "scope_validation.py"}
    snapshot_root = run / "code-snapshot"
    snapshot_paths = {p.relative_to(snapshot_root).as_posix() for p in snapshot_root.rglob("*") if p.is_file()}
    if historical:
        code_paths = snapshot_paths
    same(snapshot_paths, code_paths, "run_manifest", name + ": exact snapshot code path coverage")
    annotation_folder = ROOT / dataset / "annotations"
    run_paths = code_paths | file_set(bundle) | file_set(annotation_folder)
    if historical:
        manifest_rows = load(run / "run-input-manifest.json")["files"]
        same(len(manifest_rows), len({row["path"] for row in manifest_rows}), "run_manifest", name + ": no duplicate input paths")
        same({row["path"] for row in manifest_rows}, run_paths, "run_manifest", name + ": exact historical input path coverage")
        for entry in manifest_rows:
            actual_path = snapshot_root / entry["path"] if entry["path"] in code_paths else ROOT / entry["path"]
            same((sha(actual_path), actual_path.stat().st_size), (entry["sha256"], entry["bytes"]), "run_manifest", name + ": preserved historical input " + entry["path"])
        manifest = {"files": len(manifest_rows), "bytes": sum(row["bytes"] for row in manifest_rows), "coverage_exact": True, "historical_code_from_snapshot": True}
    else:
        manifest = ledger(run / "run-input-manifest.json", run_paths, group="run_manifest")
    same(sha(run / "run-input-manifest.json"), summary["run_input_manifest_sha256"], "run_manifest", "summary links run manifest")
    input_manifest = load(run / "run-input-manifest.json")
    for entry in input_manifest["files"]:
        if entry["path"] in code_paths:
            same(sha(run / "code-snapshot" / entry["path"]), entry["sha256"], "run_manifest", "code snapshot " + entry["path"])
    catalog, focus_rows = load(annotation_folder / "evidence-catalog.json"), load(annotation_folder / "task-focus.json")["rows"]
    annotations = annotation_integrity(tasks, docs, catalog, focus_rows)
    subset_fields(annotations, load(run / "annotation-input-validation.json"), "annotations", "saved annotation validation")
    semantic, interpretation = semantic_diagnostics(tasks, paired)
    subset_fields(semantic, summary["semantic_diagnostics"], "semantics", "independent form and state diagnostics")
    same(interpretation["all_candidate_explanations"], 864 if not any(not row["improved"]["execution_ok"] for row in rows) else sum(len(actual_explanations(row)) for row in saved), "semantics", "complete candidate state distribution")
    evidence, evidence_extra = evidence_diagnostics(tasks, paired, catalog, docs, focus_rows)
    if compare_evidence:
        subset_fields(evidence, load(run / "evidence-audit.json"), "evidence", name + ": all independently recalculated evidence details")
        subset_fields({key: value for key, value in evidence.items() if key != "details"}, summary["evidence_diagnostics"], "evidence", name + ": summary evidence totals")
    pairs = derived["pairs"]["metadata_to_improved"]
    result = {"recomputed": derived, "requests": len(requests), "responses": len(responses), "search_requests": operations["search"],
        "operation_counts": dict(operations), "order_counts": {"/".join(order): count for order, count in Counter(orders).items()},
        "candidate_counts": {owner: len(ids) for owner, ids in candidates.items()}, "sqlite": database_checks, "run_manifest": manifest,
        "annotation_integrity": annotations, "semantic_diagnostics": semantic, "semantic_interpretation": interpretation,
        "evidence_diagnostics": evidence, "evidence_interpretation": evidence_extra,
        "tie_change_context": {"gained_top_tie_ids": [ident for ident in pairs["gained_ids"] if len(paired[ident]["improved"]["top_tie_ids"]) > 1],
            "gained_unique_top_ids": [ident for ident in pairs["gained_ids"] if len(paired[ident]["improved"]["top_tie_ids"]) == 1],
            "lost_gold_in_top_tie_ids": [ident for ident in pairs["lost_ids"] if paired[ident]["improved"]["gold_in_top_tie"]]}}
    return result, tasks, docs


def raw_coverage():
    # Independent directory inventory, rather than inferring coverage solely
    # from the ledger's own list.  Include each saved trial/regression folder.
    folders = [path for path in (ROOT / "reports").iterdir() if path.is_dir() and re.fullmatch(r"(?:dev|holdout|regression)-\d+", path.name)]
    return set().union(*(file_set(folder) for folder in folders)), [folder.name for folder in sorted(folders)]


def scope_norm(value):
    return ''.join(unicodedata.normalize('NFKC', value).lower().split())


def scope_valid(value):
    if not isinstance(value, dict) or not set(SCOPE_FIELDS).issubset(value):
        return False
    if value['extent'] not in {'whole', 'part', 'unspecified'}:
        return False
    if any(value[k] is not None and (type(value[k]) is not int or value[k] < 1) for k in ('quantity', 'total')):
        return False
    if value['quantity'] and value['total'] and value['quantity'] > value['total']:
        return False
    if any(value[k] is not None and (not isinstance(value[k], str) or not value[k].strip()) for k in ('unit', 'part_label')):
        return False
    if (value['quantity'] is not None or value['total'] is not None) and value['unit'] is None:
        return False
    return isinstance(value['expression'], str) and (bool(value['expression'].strip()) or
        (value['extent'] == 'unspecified' and all(value[k] is None for k in SCOPE_FIELDS[1:-1])))


def scope_key(value):
    return tuple(scope_norm(value[k]) if isinstance(value[k], str) else value[k] for k in SCOPE_FIELDS[:-1])


def request_key(value):
    # An explicit but unresolved scope is not equivalent to absent restriction.
    explicit_unresolved = value['extent'] == 'unspecified' and all(value[k] is None for k in SCOPE_FIELDS[1:-1]) and bool(value['expression'].strip())
    return (*scope_key(value), explicit_unresolved)


def scope_relation(observed, requested):
    if not scope_valid(observed) or not scope_valid(requested):
        return 'unknown'
    if requested['extent'] == 'unspecified' and not requested['expression'].strip() and all(requested[k] is None for k in SCOPE_FIELDS[1:-1]):
        return 'same'
    extents = observed['extent'], requested['extent']
    if 'unspecified' in extents:
        return 'unknown'
    for key in ('unit', 'part_label'):
        if observed[key] is not None and requested[key] is not None and scope_norm(observed[key]) != scope_norm(requested[key]):
            return 'disjoint'
    if observed['total'] and requested['total'] and observed['total'] != requested['total']:
        return 'disjoint'
    if extents == ('part', 'part') and requested['total'] is not None and observed['total'] is None:
        return 'unknown'
    if extents == ('part', 'whole'):
        return 'part_of'
    if extents[0] != extents[1]:
        return 'unknown'
    if requested['extent'] == 'whole':
        return 'same' if all(requested[k] is None or requested[k] == observed[k] for k in ('quantity', 'total', 'unit')) else 'unknown'
    if observed['quantity'] and requested['quantity'] and observed['quantity'] != requested['quantity']:
        return 'disjoint'
    if any((observed[k] is None) != (requested[k] is None) for k in ('quantity', 'unit', 'part_label')):
        return 'unknown'
    if observed['quantity'] is None and observed['part_label'] is None:
        return 'unknown'
    return 'same'


def reference_scope(identity, claim, references, action, clause):
    result = {'reference_ids': []}
    if action != 'completion':
        state, reason = 'not_applicable', 'not_completion'
    elif identity != 'correct_target':
        state, reason = 'unavailable', 'source_or_business_not_verified'
    elif claim is None:
        state, reason = 'missing', 'claim_scope_not_emitted'
    elif not scope_valid(claim) or not isinstance(clause, str) or scope_norm(claim['expression']) not in scope_norm(clause):
        state, reason = 'invalid', 'scope_schema_or_source_expression_invalid'
    else:
        refs = [r for r in references if r['action'] == 'completion' and scope_valid(r.get('claim_scope'))]
        if not refs:
            state, reason = 'unavailable', 'no_annotated_scope_reference'
        else:
            result['reference_ids'] = [r['evidence_id'] for r in refs if scope_key(r['claim_scope']) == scope_key(claim)]
            state, reason = ('matched', 'same_explicit_scope') if result['reference_ids'] else ('mismatched', 'declared_scope_differs_from_reference')
    return {**result, 'status': state, 'reason': reason}


def reference_fit(identity, claim, references, requested, desired, form, actual):
    result = {'expected_status': None, 'actual_status': actual.get('status') if isinstance(actual, dict) else None, 'scope_relation': None}
    if identity != 'correct_target':
        state, reason = 'unavailable', 'source_or_business_not_verified'
    elif actual is None:
        state, reason = 'missing', 'requirement_fit_missing'
    elif not isinstance(actual, dict) or actual.get('status') not in {'supported', 'contradicted', 'unknown'}:
        state, reason = 'invalid', 'invalid_requirement_fit'
    elif form == 'other':
        state, reason = 'not_applicable', 'no_independent_state_question_label'
    else:
        action = 'approval' if form.startswith('approval_') else 'completion'
        if action == 'completion' and (not scope_valid(claim) or not scope_valid(requested)):
            state, reason = 'unavailable', 'claim_or_request_scope_unverified'
        else:
            refs = [r for r in references if r['action'] == action and (action != 'completion' or
                (scope_valid(r.get('claim_scope')) and scope_key(r['claim_scope']) == scope_key(claim)))]
            states = {r['state'] for r in refs}
            if not refs:
                state, reason = 'unavailable', 'no_same_scope_reference'
            elif len(states) != 1:
                state, reason = 'conflicting_reference', 'same_scope_reference_states_disagree'
            else:
                observed = next(iter(states))
                relation = scope_relation(claim, requested) if action == 'completion' else 'not_applicable'
                expected = ('supported' if observed == desired else 'contradicted') if desired is not None and observed != 'uncertain' and relation in {'same', 'not_applicable'} else 'unknown'
                result.update(expected_status=expected, scope_relation=relation)
                state, reason = ('matched' if actual['status'] == expected else 'mismatched'), 'reference_based_requirement_fit'
    return {**result, 'status': state, 'reason': reason}


def reference_summary(checks, actual, form):
    result = {'expected_status': None, 'actual_status': actual.get('status') if isinstance(actual, dict) else None}
    if form == 'other':
        state, reason = 'not_applicable', 'not_a_labelled_state_question'
    elif actual is None:
        state, reason = 'missing', 'document_requirement_fit_missing'
    elif not isinstance(actual, dict) or actual.get('status') not in {'supported', 'contradicted', 'unknown'}:
        state, reason = 'invalid', 'invalid_document_requirement_fit'
    elif not checks or any(check.get('expected_status') is None for check in checks):
        state, reason = 'unavailable', 'no_complete_verified_used_claims'
    else:
        definite = {check['expected_status'] for check in checks} - {'unknown'}
        expected = next(iter(definite)) if len(definite) == 1 else 'unknown'
        result['expected_status'] = expected
        state, reason = ('matched' if actual['status'] == expected else 'mismatched'), 'aggregation_of_verified_used_claims_not_annotation_completeness'
    return {**result, 'status': state, 'reason': reason}


def request_scope_status(wanted, actual, query):
    if not scope_valid(wanted) or not actual:
        return 'unavailable'
    if any(item is None for item in actual):
        return 'missing'
    if any(not scope_valid(item) or norm(item['expression']) not in norm(query) for item in actual):
        return 'invalid'
    return 'matched' if all(request_key(item) == request_key(wanted) for item in actual) else 'mismatched'


def channel_occurrences(exp):
    found = []
    target = exp.get('target_evidence')
    if isinstance(target, dict) and target.get('available') is True:
        observations = target.get('observations')
        if isinstance(observations, list):
            found.extend(('target_observation', item) for item in observations)
        else:
            found.append(('target_observation', {'invalid_observation_list': True}))
    state = exp.get('state', {})
    for collection in (state.get('evidence', []), state.get('requirement_fits', {}).get('state_requirement', {}).get('evidence', [])):
        found.extend(('ranking_state', item) for item in collection if isinstance(item, dict))
    found.extend(('requirement_fit', item) for item in exp.get('requirement_fit', {}).get('evidence', []) if isinstance(item, dict))
    return found


def all_observation_fields(value, path=''):
    """Inspect emitted dictionaries even in excluded/unavailable channels."""
    if isinstance(value, dict):
        if 'clause' in value and any(key in value for key in ('state', 'observed_state', 'claim_scope')):
            yield path, value
        for key, child in value.items():
            yield from all_observation_fields(child, path + '/' + key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from all_observation_fields(child, path + '/' + str(index))


def clauses_used(exp):
    raw, grouped = channel_occurrences(exp), {}
    for channel, item in raw:
        clause = item.get('clause') if isinstance(item, dict) else None
        claim = item.get('claim_scope') if isinstance(item, dict) else None
        key = (norm(clause) if isinstance(clause, str) else repr(item), scope_key(claim) if scope_valid(claim) else json.dumps(claim, ensure_ascii=False, sort_keys=True))
        row = grouped.setdefault(key, {'clause': clause, 'channels': [], 'declared_states': [], 'claim_scope': claim, 'claim_scopes': [], 'fits': [], 'alias_checks': []})
        for field, value in (('channels', channel), ('claim_scopes', claim)):
            if value not in row[field]:
                row[field].append(value)
        if isinstance(item, dict):
            for field, value in (('declared_states', item.get('observed_state', item.get('state'))), ('fits', item.get('fit')),
                ('alias_checks', item.get('state') == item['observed_state'] if 'observed_state' in item else None)):
                if value not in row[field]:
                    row[field].append(value)
    return list(grouped.values()), len(raw), len(raw) - len(grouped)


def evidence_diagnostics(tasks, paired, catalog, documents, focus_rows):
    sources = {d['doc_id']: d.get('expected_text', d.get('text', '')) for d in documents}
    focus = {f['task_id']: f for f in focus_rows}
    details, occurrence_count, duplicate_count, excluded_count = [], 0, 0, 0
    raw_invalid_scopes, raw_alias_mismatches, raw_alias_missing = [], [], []
    all_emitted, all_aliases, all_invalid, raw_query_scope_invalid = 0, Counter(), [], []
    for task in tasks:
        exps, form = actual_explanations(paired[task['task_id']]), task.get('question_form', 'other')
        per_doc = {}
        for doc_id, exp in exps.items():
            for path, observation in all_observation_fields(exp):
                all_emitted += 1
                alias = 'missing' if 'observed_state' not in observation else 'matched' if observation.get('state') == observation['observed_state'] else 'mismatched'
                all_aliases[alias] += 1
                claim = observation.get('claim_scope')
                if claim is not None and (not scope_valid(claim) or not isinstance(observation.get('clause'), str) or scope_norm(claim['expression']) not in scope_norm(observation['clause'])):
                    all_invalid.append({'task_id': task['task_id'], 'doc_id': doc_id, 'path': path, 'clause': observation.get('clause'), 'claim_scope': claim})
            request = exp.get('query_constraints', {}).get('requested_scope')
            if request is not None and (not scope_valid(request) or norm(request['expression']) not in norm(task['query'])):
                raw_query_scope_invalid.append({'task_id': task['task_id'], 'doc_id': doc_id, 'requested_scope': request})
            items, occurrences, duplicates = clauses_used(exp)
            per_doc[doc_id] = items
            occurrence_count += occurrences
            duplicate_count += duplicates
            excluded_count += len(exp.get('target_evidence', {}).get('excluded_evidence', []))
            for position, (channel, item) in enumerate(channel_occurrences(exp)):
                if not isinstance(item, dict):
                    continue
                location = {'task_id': task['task_id'], 'doc_id': doc_id, 'channel': channel, 'position': position}
                claim = item.get('claim_scope')
                if claim is not None and (not scope_valid(claim) or not isinstance(item.get('clause'), str) or scope_norm(claim['expression']) not in scope_norm(item['clause'])):
                    raw_invalid_scopes.append({**location, 'clause': item.get('clause'), 'claim_scope': claim})
                if 'observed_state' not in item:
                    raw_alias_missing.append(location)
                elif item.get('state') != item['observed_state']:
                    raw_alias_mismatches.append({**location, 'state': item.get('state'), 'observed_state': item['observed_state']})
        applicable = form != 'other' or any(per_doc.values())
        row = {'task_id': task['task_id'], 'status': 'applicable' if applicable else 'not_applicable', 'basis': 'labelled_state_question' if form != 'other' else 'returned_state_evidence'}
        if not applicable:
            details.append(row)
            continue
        reference = focus.get(task['task_id'], {})
        expected = reference.get('business_id')
        if not expected:
            details.append({**row, 'status': 'reference_unavailable'})
            continue
        kinds = {exp.get('query_constraints', {}).get('state_kind') for exp in exps.values()}
        action = ('approval' if form.startswith('approval_') else 'completion') if form != 'other' else ('approval' if kinds == {'approved'} else 'completion' if kinds == {'done'} else None)
        relevant = [entry for entry in catalog['entries'] if action is None or entry['action'] == action]
        target_status, target_details = alias_outcome(exps, catalog, expected, task['actor'])
        gold, used = set(task['accepted_document_ids']), []
        for doc_id, items in per_doc.items():
            for item in items:
                quote = norm(item['clause']) if isinstance(item['clause'], str) else ''
                item_action = action
                if item_action is None:
                    attributes = {ATTRIBUTE[s] for s in item['declared_states'] if isinstance(s, str) and s in ATTRIBUTE}
                    if len(attributes) == 1:
                        item_action = next(iter(attributes))
                matches = []
                if not quote:
                    identity = 'malformed'
                elif quote not in norm(sources.get(doc_id, '')):
                    identity = 'not_in_source'
                else:
                    matches = [entry for entry in relevant if entry['doc_id'] == doc_id and (item_action is None or entry['action'] == item_action)
                        and min(len(quote), len(norm(entry['quote']))) >= 10 and (quote in norm(entry['quote']) or norm(entry['quote']) in quote)]
                    identities = {entry['business_id'] for entry in matches}
                    identity = 'unannotated' if not identities else 'correct_target' if identities == {expected} else 'mixed_targets' if expected in identities else 'wrong_target'
                scope_checks = [reference_scope(identity, claim, matches, item_action, item['clause']) for claim in item['claim_scopes']]
                scope_check = reference_scope(identity, item['claim_scope'], matches, item_action, item['clause'])
                bad = [check for check in scope_checks if check['status'] not in {'matched', 'not_applicable'}]
                if bad:
                    scope_check = next((check for check in bad if check['status'] == 'invalid'), bad[0])
                scoped = [entry for entry in matches if entry['evidence_id'] in scope_check['reference_ids']] if scope_check['status'] == 'matched' else matches
                polarity_identity = 'scope_unverified' if item_action == 'completion' and item['claim_scope'] is not None and scope_check['status'] != 'matched' else identity
                polarity = independent_polarity(polarity_identity, item['declared_states'], scoped, item_action)
                fits = [fit for fit in item['fits'] if fit is not None]
                fit_identity = 'scope_unverified' if item_action == 'completion' and scope_check['status'] != 'matched' else identity
                fit = reference_fit(fit_identity, item['claim_scope'], scoped, reference.get('requested_scope'), task.get('requested_state'), form, fits[0] if fits else None)
                if len({json.dumps(value, ensure_ascii=False, sort_keys=True) for value in fits}) > 1:
                    fit = {**fit, 'status': 'invalid', 'reason': 'conflicting_fit_declarations_across_channels'}
                alias_status = 'mismatched' if False in item['alias_checks'] else 'matched' if True in item['alias_checks'] else 'not_applicable'
                used.append({'doc_id': doc_id, 'is_gold_document': doc_id in gold, **item, 'status': identity, 'polarity': polarity,
                    'claim_scope_check': scope_check, 'requirement_check': fit, 'state_alias_status': alias_status, 'channel_scope_checks': scope_checks,
                    'matched_evidence_ids': [entry['evidence_id'] for entry in matches], 'matched_business_ids': sorted({entry['business_id'] for entry in matches}),
                    'scope': 'Business identity and separate declared-state/reference comparison; no universal operation/time truth.'})
        on_gold = [item for item in used if item['is_gold_document']]
        summary_checks = [{'doc_id': doc_id, **reference_summary([item['requirement_check'] for item in used if item['doc_id'] == doc_id], exp.get('requirement_fit'), form)} for doc_id, exp in exps.items()]
        row.update(expected_business_id=expected, expected_action=action, focus_target_status=target_status, focus_target_details=target_details,
            explanation_documents=len(exps), observation_fields_missing=sum(not isinstance(exp.get('target_evidence'), dict) or exp['target_evidence'].get('available') is not True or not isinstance(exp['target_evidence'].get('observations'), list) for exp in exps.values()),
            gold_absent=not gold, gold_explanation_unavailable=bool(gold) and any(doc not in exps for doc in gold),
            gold_reference_evidence_available=any(entry['doc_id'] in gold and entry['business_id'] == expected for entry in relevant),
            gold_correct_evidence_used=any(item['status'] == 'correct_target' for item in on_gold), gold_wrong_evidence_used=any(item['status'] in {'wrong_target', 'mixed_targets'} for item in on_gold),
            gold_no_evidence_used=bool(gold.intersection(exps)) and not on_gold,
            polarity_counts={state: sum(item['polarity']['status'] == state for item in used) for state in POLARITY_STATES},
            gold_polarity_matched=any(item['polarity']['status'] == 'matched' for item in on_gold), gold_polarity_mismatched=any(item['polarity']['status'] in {'mismatched', 'attribute_mismatch'} for item in on_gold),
            requested_scope_status=request_scope_status(reference.get('requested_scope'), [exp.get('query_constraints', {}).get('requested_scope') for exp in exps.values()], task['query']) if form.startswith('completion_') else 'not_applicable',
            scope_counts={state: sum(item['claim_scope_check']['status'] == state for item in used) for state in SCOPE_STATES},
            requirement_fit_counts={state: sum(item['requirement_check']['status'] == state for item in used) for state in SCOPE_STATES},
            requirement_summary_counts={state: sum(item['status'] == state for item in summary_checks) for state in SCOPE_STATES}, requirement_summary_checks=summary_checks,
            state_alias_counts={state: sum(item['state_alias_status'] == state for item in used) for state in ('matched', 'mismatched', 'not_applicable')},
            gold_requirement_matched=any(item['requirement_check']['status'] == 'matched' for item in on_gold), gold_requirement_mismatched=any(item['requirement_check']['status'] in {'mismatched', 'invalid'} for item in on_gold),
            counts={state: sum(item['status'] == state for item in used) for state in EVIDENCE_STATES}, used_evidence=used)
        details.append(row)
    active = [row for row in details if row['status'] == 'applicable']
    result = {'version': 'focus-evidence-3', 'applicable_tasks': len(active), 'applicable_by_basis': dict(Counter(row['basis'] for row in active)),
        'reference_unavailable_tasks': sum(row['status'] == 'reference_unavailable' for row in details), 'focus_status_counts': dict(Counter(row['focus_target_status'] for row in active)),
        'used_evidence_counts': {state: sum(row['counts'][state] for row in active) for state in EVIDENCE_STATES},
        'requested_scope_status_counts': dict(Counter(row['requested_scope_status'] for row in active)),
        'tasks_with_wrong_evidence': [row['task_id'] for row in active if row['counts']['wrong_target'] or row['counts']['mixed_targets']],
        'tasks_with_unverified_evidence': [row['task_id'] for row in active if any(row['counts'][state] for state in ('unannotated', 'not_in_source', 'malformed'))], 'details': details}
    for field, vocabulary in (('polarity_counts', POLARITY_STATES), ('scope_counts', SCOPE_STATES), ('requirement_fit_counts', SCOPE_STATES), ('requirement_summary_counts', SCOPE_STATES), ('state_alias_counts', ('matched', 'mismatched', 'not_applicable'))):
        result[field] = {state: sum(row[field][state] for row in active) for state in vocabulary}
    mappings = {'gold_requirement_matched_tasks': 'gold_requirement_matched', 'gold_requirement_mismatched_tasks': 'gold_requirement_mismatched', 'gold_polarity_matched_tasks': 'gold_polarity_matched', 'gold_polarity_mismatched_tasks': 'gold_polarity_mismatched', 'gold_absent_tasks': 'gold_absent', 'gold_explanation_unavailable_tasks': 'gold_explanation_unavailable', 'gold_reference_evidence_tasks': 'gold_reference_evidence_available', 'gold_correct_evidence_tasks': 'gold_correct_evidence_used', 'gold_wrong_evidence_tasks': 'gold_wrong_evidence_used', 'gold_no_evidence_tasks': 'gold_no_evidence_used'}
    result.update({key: sum(row[field] for row in active) for key, field in mappings.items()})
    extra = {'used_occurrences_before_deduplication': occurrence_count, 'duplicates_removed_within_document': duplicate_count,
        'excluded_observation_occurrences_not_counted_as_used': excluded_count, 'raw_scope_expression_violations': raw_invalid_scopes,
        'raw_state_alias_mismatches': raw_alias_mismatches, 'raw_observed_state_missing': raw_alias_missing,
        'used_unique_clauses': sum(len(row['used_evidence']) for row in active),
        'wrong_inside_gold': [{'task_id': row['task_id'], **item} for row in active for item in row['used_evidence'] if item['is_gold_document'] and item['status'] in {'wrong_target', 'mixed_targets'}],
        'all_emitted_observation_occurrences_including_unused': all_emitted, 'all_emitted_alias_status_counts': dict(all_aliases),
        'all_emitted_scope_expression_violations_including_unused': all_invalid, 'all_query_scope_expression_violations': raw_query_scope_invalid}
    same(extra['used_unique_clauses'] + duplicate_count, occurrence_count, 'evidence_deduplication', 'all raw channel occurrences reconciled without hiding scope expressions')
    return result, extra


def pdf_text(data):
    """Bounded independent decoder for the generated one-font Identity-H PDFs.

    It handles Flate streams, bfchar/bfrange ToUnicode, and the emitted TJ
    line arrays. Unsupported constructions fail; this is not a general PDF
    library or a visual rendering claim.
    """
    objects = {int(m[1]): m[2] for m in re.finditer(rb'(\d+)\s+0\s+obj\b(.*?)endobj', data, re.S)}
    page_ids = [ident for ident, value in objects.items() if re.search(rb'/Type\s*/Page\b', value)]
    streams = {}
    for ident, body in objects.items():
        marker = re.search(rb'\bstream\r?\n', body)
        if marker is None:
            continue
        length = re.search(rb'/Length\s+(\d+)\b', body[:marker.start()])
        if length is None:
            raise ValueError('PDF requires a direct stream length')
        payload = body[marker.end():marker.end() + int(length[1])]
        if b'/Filter' in body[:marker.start()]:
            if not re.search(rb'/Filter\s*/FlateDecode\b', body[:marker.start()]):
                raise ValueError('PDF has an unsupported stream filter')
            payload = zlib.decompress(payload)
        streams[ident] = payload
    cmaps = [value for value in streams.values() if b'begincmap' in value or b'beginbfchar' in value or b'beginbfrange' in value]
    if len(cmaps) != 1:
        raise ValueError('PDF decoder expects exactly one ToUnicode CMap')
    cmap, unicode_map = cmaps[0], {}
    for block in re.findall(rb'beginbfchar(.*?)endbfchar', cmap, re.S):
        for source, destination in re.findall(rb'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>', block):
            unicode_map[int(source, 16)] = bytes.fromhex(destination.decode()).decode('utf-16-be')
    for block in re.findall(rb'beginbfrange(.*?)endbfrange', cmap, re.S):
        for match in re.finditer(rb'<([0-9a-fA-F]+)>\s*<([0-9a-fA-F]+)>\s*(<([0-9a-fA-F]+)>|\[(.*?)\])', block, re.S):
            first, last = int(match[1], 16), int(match[2], 16)
            if match[4] is not None:
                start, width = int(match[4], 16), len(match[4]) // 2
                for offset, glyph in enumerate(range(first, last + 1)):
                    unicode_map[glyph] = (start + offset).to_bytes(width, 'big').decode('utf-16-be')
            else:
                values = re.findall(rb'<([0-9a-fA-F]+)>', match[5])
                if len(values) != last - first + 1:
                    raise ValueError('PDF CMap range cardinality mismatch')
                for glyph, value in zip(range(first, last + 1), values):
                    unicode_map[glyph] = bytes.fromhex(value.decode()).decode('utf-16-be')
    output = []
    for ident in page_ids:
        contents = re.search(rb'/Contents\s*(\[(.*?)\]|(\d+)\s+0\s+R)', objects[ident], re.S)
        if contents is None:
            raise ValueError('PDF page has no direct content reference')
        content_ids = [int(v) for v in re.findall(rb'(\d+)\s+0\s+R', contents[0])]
        for content_id in content_ids:
            stream = streams[content_id]
            if re.search(rb'(?<![A-Za-z])Tj\b', stream):
                raise ValueError('PDF decoder only accepts generated TJ arrays')
            for array in re.findall(rb'\[(.*?)\]\s*TJ\b', stream, re.S):
                if b'(' in array:
                    raise ValueError('PDF contains a literal-string text command')
                text = ''
                for value in re.findall(rb'<([0-9a-fA-F]*)>', array):
                    if len(value) % 4:
                        raise ValueError('PDF glyph sequence is not Identity-H')
                    for start in range(0, len(value), 4):
                        text += unicode_map[int(value[start:start + 4], 16)]
                if text.strip():
                    output.append(text)
    return len(page_ids), '\n'.join(output)


def saved_invariance(rows):
    groups, aliases = {}, []
    for row in rows:
        for doc, exp in row['improved'].get('candidate_explanations', {}).items():
            for obs in exp.get('target_evidence', {}).get('observations', []):
                if not isinstance(obs, dict) or not isinstance(obs.get('clause'), str):
                    continue
                shape = json.dumps({key: value for key, value in (obs.get('claim_scope') or {}).items() if key != 'expression'}, ensure_ascii=False, sort_keys=True)
                key = doc, norm(obs['clause']), exp.get('query_constraints', {}).get('state_kind'), shape
                groups.setdefault(key, []).append({'task_id': row['task_id'], 'observed_state': obs.get('observed_state'), 'state': obs.get('state'), 'fit': obs.get('fit'), 'query': row['query']})
                if obs.get('observed_state') != obs.get('state'):
                    aliases.append({'task_id': row['task_id'], 'doc_id': doc, 'observation': obs})
    repeated = [(key, values) for key, values in groups.items() if len({v['task_id'] for v in values}) > 1]
    return {'observed_groups': len(groups), 'repeated_across_queries': len(repeated),
        'state_conflicts': [{'doc_id': key[0], 'canonical_clause': key[1], 'state_kind': key[2], 'scope': json.loads(key[3]), 'occurrences': values} for key, values in repeated if len({v['observed_state'] for v in values}) > 1],
        'state_alias_mismatches': aliases}


def audit_saved_diagnostics(results, final_dev):
    source = ROOT / 'reports/saved-result-diagnostics.json'
    saved = load(source)
    same(saved['service_calls'], 0, 'saved_diagnostics', 'saved diagnostic helper declares zero service calls')
    same(set(saved['datasets']), {'dev', 'holdout'}, 'saved_diagnostics', 'both saved datasets covered')
    checked = {}
    for dataset, name in (('dev', final_dev), ('holdout', 'holdout-01')):
        record = saved['datasets'][dataset]
        folder = ROOT / 'reports' / name
        same(record['run'], name, 'saved_diagnostics', dataset + ': selected run')
        same(record['source_sha256'], {file: sha(folder / file) for file in ('summary.json', 'evidence-audit.json', 'paired-results.jsonl')}, 'saved_diagnostics', dataset + ': exact source hashes')
        expected = results[dataset]
        subset_fields({key: expected['recomputed'][key] for key in ('answerable_total', 'unanswerable_total', 'arms', 'pairs')}, record['retrieval'], 'saved_diagnostics', dataset + ': retrieval independently agrees')
        audit = expected['evidence_diagnostics']
        subset_fields({key: value for key, value in audit.items() if key != 'details'}, record['counts'], 'saved_diagnostics', dataset + ': evidence counts independently agree')
        rows = lines(folder / 'paired-results.jsonl')
        invariance = saved_invariance(rows)
        subset_fields(invariance, record['invariance'], 'saved_diagnostics', dataset + ': independent saved fact consistency')
        used = [{'task_id': detail['task_id'], **item} for detail in audit['details'] for item in detail.get('used_evidence', [])]
        same(record['used_evidence_total'], len(used), 'saved_diagnostics', dataset + ': used evidence denominator')
        same(record['used_completion_evidence'], [item for item in used if item['polarity'].get('reference_action') == 'completion'], 'saved_diagnostics', dataset + ': all used completion observations')
        issues = [item for item in used if item['status'] != 'correct_target' or item['polarity']['status'] not in ('matched', 'unavailable') or item['claim_scope_check']['status'] not in ('matched', 'not_applicable', 'unavailable') or item['requirement_check']['status'] not in ('matched', 'not_applicable', 'unavailable')]
        same(record['issue_examples'], issues, 'saved_diagnostics', dataset + ': issue list is an extraction, not a new evaluation')
        same(record['reason_counts'], {kind: dict(Counter(item[kind]['reason'] for item in used)) for kind in ('polarity', 'claim_scope_check', 'requirement_check')}, 'saved_diagnostics', dataset + ': reasons independently counted')
        if dataset == 'dev':
            trace = record['development_original_failure_trace']
            old = next(row for row in lines(OLD / 'reports/holdout-01/paired-results.jsonl') if row['task_id'] == 'Z028')
            new = next(row for row in rows if row['task_id'] == 'Z028')
            subset_fields({'task_id': 'Z028', 'query': new['query'], 'gold': new['accepted_document_ids'], 'before_rank': old['improved']['rank'], 'after_rank': new['improved']['rank']}, trace, 'saved_diagnostics', 'Z028 failure trace task and ranks')
            for doc in ('Y020', 'Y030'):
                detail = next(d for d in audit['details'] if d['task_id'] == 'Z028')
                same(trace['documents'][doc], {'before': old['improved']['candidate_explanations'][doc], 'after': new['improved']['candidate_explanations'][doc], 'audit': [item for item in detail.get('used_evidence', []) if item['doc_id'] == doc]}, 'saved_diagnostics', 'Z028/' + doc + ': exact retained before/after output')
        else:
            same(record['development_original_failure_trace'], {}, 'saved_diagnostics', 'holdout has no invented development trace')
        checked[dataset] = {'run': name, 'used_evidence': len(used), 'invariance': invariance, 'source_sha256': record['source_sha256']}
    return {'source_sha256': sha(source), 'datasets': checked, 'service_calls': 0}


def audit_development(final_dev):
    old_bundle, new_bundle = OLD / 'holdout/bundle', ROOT / 'dev/bundle'
    relative_files = lambda folder: {path.relative_to(folder).as_posix() for path in folder.rglob('*') if path.is_file()}
    old_paths, new_paths = relative_files(old_bundle), relative_files(new_bundle)
    same(old_paths, new_paths, 'development', 'exact prior-holdout/new-development bundle coverage')
    same(len(new_paths), 41, 'development', '41 preserved development files')
    for path in sorted(old_paths):
        same((sha(old_bundle / path), (old_bundle / path).stat().st_size), (sha(new_bundle / path), (new_bundle / path).stat().st_size), 'development', path + ': byte identical')
    old_ann, kept_ann = OLD / 'holdout/annotations', ROOT / 'dev/annotations-original'
    ann_paths = relative_files(old_ann)
    same(ann_paths, relative_files(kept_ann), 'development', 'original annotation coverage')
    for path in sorted(ann_paths):
        same(sha(old_ann / path), sha(kept_ann / path), 'development', path + ': original annotation bytes')
    original_catalog, enriched_catalog = load(kept_ann / 'evidence-catalog.json'), load(ROOT / 'dev/annotations/evidence-catalog.json')
    old_entries = {entry['evidence_id']: entry for entry in original_catalog['entries']}
    new_entries = {entry['evidence_id']: entry for entry in enriched_catalog['entries']}
    same(set(old_entries), set(new_entries), 'development', 'scope enrichment preserves evidence identities')
    for ident, original in old_entries.items():
        subset_fields(original, new_entries[ident], 'development', ident + ': original annotation facts preserved')
    old = {row['task_id']: row for row in lines(OLD / 'reports/holdout-01/paired-results.jsonl')}
    runs, exact = {}, 0
    for folder in sorted((ROOT / 'reports').glob('dev-*')):
        if not folder.is_dir() or not (folder / 'paired-results.jsonl').is_file():
            continue
        rows = lines(folder / 'paired-results.jsonl')
        for row in rows:
            for arm in ('body', 'metadata'):
                same(row[arm]['response'], old[row['task_id']][arm]['response'], 'development', folder.name + '/' + row['task_id'] + '/' + arm + ': exact old baseline response')
                exact += 1
        if (folder / 'summary.json').is_file():
            runs[folder.name], _, _ = audit_trial(folder.name, 'dev', historical=folder.name != final_dev, compare_evidence=folder.name == final_dev)
            runs[folder.name]['evidence_comparison_scope'] = 'frozen final reference checker exact comparison' if folder.name == final_dev else 'new bounded independent diagnostic retained; earlier evaluator schema is not asserted equal'
        else:
            test((folder / 'failure.json').is_file(), 'development', folder.name + ': incomplete run retains failure record')
            runs[folder.name] = {'status': 'incomplete_preserved', 'completed_pairs': len(rows)}
    test(final_dev in runs, 'development', 'sealed final development run exists')
    return {'byte_identical_bundle_files': len(new_paths), 'original_annotation_files': len(ann_paths), 'baseline_response_pairs': exact, 'runs': runs}


def collection_rows(package):
    if isinstance(package, list):
        return package
    for key in ('rows', 'queries', 'documents'):
        if key in package:
            return package[key]
    raise ValueError('No documented row collection')


NORMALIZATION_REPLACEMENTS = {'P01': '다온자료원', 'P02': '미루연구실', 'P03': '해온기록소'}
NORMALIZATION_FILES = {
    'documents': ('documents-raw.json', 'documents-normalized.json'),
    'metadata': ('metadata-raw.json', 'metadata-normalized.json'),
    'queries': ('queries-reviewed.json', 'queries-normalized.json'),
    'catalog': ('evidence-catalog-reviewed.json', 'evidence-catalog-normalized.json'),
    'focus': ('task-focus-reviewed.json', 'task-focus-normalized.json'),
}
MATERIALIZATION_ROUTES = {source: target for source, target in NORMALIZATION_FILES.values()}
MATERIALIZATION_ROUTES.update({'evidence-catalog-reviewed.json': 'evidence-catalog-owner-context.json', 'task-focus-reviewed.json': 'task-focus-owner-context.json'})
NORMALIZATION_TEXT_PATHS = {
    'documents': [r'/documents/\d+/(?:text|source_label)'],
    'metadata': [r'/rows/\d+/recorded_ai_response/(?:title|category|tags/\d+)', r'/rows/\d+/grounding/evidence/\d+/quote', r'/rows/\d+/grounding/tag_evidence/\d+/tag'],
    'queries': [r'/rows/\d+/(?:query|intent|gold_rationale|ambiguity_notes|target_description|focus_quote|background_quotes/\d+|scope_note)', r'/rows/\d+/requested_scope/expression', r'/new_businesses/\d+/(?:name|aliases/\d+)'],
    'catalog': [r'/businesses/\d+/(?:name|aliases/\d+|registration_note)', r'/entries/\d+/(?:quote|explanation|operation|claim_scope/expression)', r'/coverage_notes/\d+'],
    'focus': [r'/rows/\d+/(?:focus_quote|target_description|background_quotes/\d+|scope_note|requested_scope/expression)'],
}


def expected_normalization(value, kind):
    """Reconstruct only the explicitly authorized human-text replacements.

    The allowed paths are auditor-owned schema rules. They are not learned
    from the normalized artifact or from its author's declared change list.
    IDs, states, scope quantities/labels, gold sets and provenance stay exact.
    """
    changes = []
    patterns = NORMALIZATION_TEXT_PATHS[kind]
    def visit(item, pointer):
        if isinstance(item, dict):
            return {key: visit(child, pointer + '/' + key) for key, child in item.items()}
        if isinstance(item, list):
            return [visit(child, pointer + '/' + str(index)) for index, child in enumerate(item)]
        if isinstance(item, str) and any(re.fullmatch(pattern, pointer) for pattern in patterns):
            updated = item
            for old, new in NORMALIZATION_REPLACEMENTS.items():
                updated = updated.replace(old, new)
            if updated != item:
                changes.append({'pointer': pointer, 'before': item, 'after': updated, 'replacement_counts': {key: item.count(key) for key in NORMALIZATION_REPLACEMENTS if key in item}})
            return updated
        return item
    return visit(value, ''), changes


def parse_json_path(value):
    if not isinstance(value, str) or not value.startswith('$'):
        raise ValueError('Expected an explicit registered JSONPath')
    components = []
    cursor = 1
    while cursor < len(value):
        match = re.match(r'\.([^\.\[\]]+)|\[(\d+)\]', value[cursor:])
        if match is None:
            raise ValueError('Unsupported registered JSONPath: ' + value)
        components.append(match[1] if match[1] is not None else int(match[2]))
        cursor += len(match[0])
    return components


def value_at_path(value, components):
    for component in components:
        value = value[component]
    return value


def owner_context_plan(catalog, focus, documents, tasks):
    """Compute needed lookup contexts without changing canonical source facts."""
    businesses = {row['business_id']: row for row in catalog['businesses']}
    docs = {row['doc_id']: row for row in documents}
    queries = {row['task_id']: row for row in tasks}
    entries, focuses, needed = {}, {}, set()
    for entry in catalog['entries']:
        canonical, owner = entry['business_id'], docs[entry['doc_id']]['owner']
        if businesses[canonical]['owner'] != owner:
            entries[entry['evidence_id']] = canonical, owner
            needed.add((canonical, owner))
    for row in collection_rows(focus):
        canonical, owner = row['business_id'], queries[row['task_id']]['actor']
        if businesses[canonical]['owner'] != owner:
            focuses[row['task_id']] = canonical, owner
            needed.add((canonical, owner))
    return {'required_pairs': sorted(needed), 'entry_pairs': entries, 'focus_pairs': focuses}


def expected_owner_context(catalog, focus, documents, tasks):
    plan = owner_context_plan(catalog, focus, documents, tasks)
    originals = {row['business_id']: row for row in catalog['businesses']}
    def identity(canonical, owner):
        return canonical + '_CTX_' + owner
    def provenance(canonical, owner):
        return {'canonical_business_id': canonical, 'origin_owner': originals[canonical]['owner'], 'document_owner_context': owner}
    projections = [dict(originals[canonical], business_id=identity(canonical, owner), owner=owner, **provenance(canonical, owner), owner_semantics='document_access_context', is_owner_context_projection=True) for canonical, owner in plan['required_pairs']]
    entries = []
    for row in catalog['entries']:
        pair = plan['entry_pairs'].get(row['evidence_id'])
        entries.append(dict(row, business_id=identity(*pair), **provenance(*pair)) if pair else dict(row))
    focuses = []
    for row in collection_rows(focus):
        pair = plan['focus_pairs'].get(row['task_id'])
        focuses.append(dict(row, business_id=identity(*pair), **provenance(*pair)) if pair else dict(row))
    result_catalog = dict(catalog, businesses=[*catalog['businesses'], *projections], entries=entries)
    result_focus = dict(focus, rows=focuses) if isinstance(focus, dict) else focuses
    return result_catalog, result_focus, plan


def audit_owner_context(packages):
    directory = ROOT / 'holdout/authoring'
    original_catalog, original_focus = packages['catalog'], packages['focus']
    documents, tasks = collection_rows(packages['documents']), collection_rows(packages['queries'])
    expected_catalog, expected_focus, plan = expected_owner_context(original_catalog, original_focus, documents, tasks)
    actual_catalog = load(directory / 'evidence-catalog-owner-context.json')
    actual_focus = load(directory / 'task-focus-owner-context.json')
    canonical_count = len(original_catalog['businesses'])
    same(actual_catalog['businesses'][:canonical_count], original_catalog['businesses'], 'owner_context', 'all original canonical businesses and order preserved')
    expected_new = {row['business_id']: row for row in expected_catalog['businesses'][canonical_count:]}
    actual_new = actual_catalog['businesses'][canonical_count:]
    same(len(actual_new), len(expected_new), 'owner_context', 'exact number of necessary context projections')
    same({row['business_id']: row for row in actual_new}, expected_new, 'owner_context', 'projection IDs/provenance/name/aliases reconstructed independently')
    # New-row order is cosmetic. Existing canonical order and all entry/focus
    # order are preserved, while the new-record set is exact and unique.
    expected_catalog['businesses'] = original_catalog['businesses'] + [expected_new[row['business_id']] for row in actual_new]
    same(actual_catalog, expected_catalog, 'owner_context', 'only exact business projections and four specified entry fields change')
    same(actual_focus, expected_focus, 'owner_context', 'only exact focus lookup link and canonical provenance change')
    actual_focus_rows = {row['task_id']: row for row in collection_rows(actual_focus)}
    original_focus_rows = {row['task_id']: row for row in collection_rows(original_focus)}
    comparisons = []
    for task in tasks:
        prior_focus, final_focus = original_focus_rows[task['task_id']], actual_focus_rows[task['task_id']]
        canonical = final_focus.get('canonical_business_id', final_focus['business_id'])
        same(canonical, prior_focus['business_id'], 'owner_context', task['task_id'] + ': lookup context retains canonical target')
        if 'focus_business_id' in task:
            same(task['focus_business_id'], canonical, 'owner_context', task['task_id'] + ': unchanged query canonical target')
        for doc in documents:
            if doc['owner'] != task['actor']:
                continue
            old_ids = [entry['evidence_id'] for entry in original_catalog['entries'] if entry['doc_id'] == doc['doc_id'] and entry['business_id'] == prior_focus['business_id']]
            new_ids = [entry['evidence_id'] for entry in actual_catalog['entries'] if entry['doc_id'] == doc['doc_id'] and entry['business_id'] == final_focus['business_id']]
            same(new_ids, old_ids, 'owner_context', task['task_id'] + '/' + doc['doc_id'] + ': canonical evidence binding preserved')
            comparisons.append({'task_id': task['task_id'], 'doc_id': doc['doc_id'], 'canonical_business_id': canonical, 'context_business_id': final_focus['business_id'], 'evidence_ids': old_ids, 'passed': new_ids == old_ids})
    same(len(comparisons), 864, 'owner_context', 'all 72 by 12 same-owner evidence bindings independently checked')
    review_path = directory / 'input-ownership-review.json'
    review = load(review_path)
    test(review['passed'] is True and not review['failures'], 'owner_context', 'separate ownership-context review passed')
    test(bool(review['checks']) and all(row.get('passed') is True for row in review['checks'].values()), 'owner_context', 'all recorded ownership checks passed')
    for field in ('projection_alias_checks', 'candidate_binding_checks'):
        test(isinstance(review[field], list) and all(row.get('passed') is True for row in review[field]), 'owner_context', field + ': every recorded row passed')
    same(len(review['candidate_binding_checks']), len(comparisons), 'owner_context', 'recorded candidate binding coverage')
    declared_bindings = {(row['task_id'], row['candidate_document_id']): row for row in review['candidate_binding_checks']}
    same(len(declared_bindings), len(comparisons), 'owner_context', 'unique recorded task/candidate bindings')
    same(set(declared_bindings), {(row['task_id'], row['doc_id']) for row in comparisons}, 'owner_context', 'exact independently derived binding coverage')
    for row in comparisons:
        declaration = declared_bindings[(row['task_id'], row['doc_id'])]
        same((declaration['canonical_business_id'], declaration['lookup_business_id']), (row['canonical_business_id'], row['context_business_id']), 'owner_context', row['task_id'] + '/' + row['doc_id'] + ': reported canonical/lookup IDs')
        same((set(declaration['original_evidence_ids']), set(declaration['projected_evidence_ids'])), (set(row['evidence_ids']), set(row['evidence_ids'])), 'owner_context', row['task_id'] + '/' + row['doc_id'] + ': reported binding evidence matches independent source')
    same(review['projection_businesses'], actual_new, 'owner_context', 'reported complete projection business records')
    same(set(review['projected_evidence_ids']), set(plan['entry_pairs']), 'owner_context', 'exact projected evidence ID set')
    same(set(review['projected_focus_task_ids']), set(plan['focus_pairs']), 'owner_context', 'exact projected focus task set')
    routes = review['original_to_owner_context']
    same(len(routes), 2, 'owner_context', 'exactly two projected annotation copies')
    expected_routes = {'evidence-catalog-normalized.json': 'evidence-catalog-owner-context.json', 'task-focus-normalized.json': 'task-focus-owner-context.json'}
    same({Path(row['original_path']).name for row in routes}, set(expected_routes), 'owner_context', 'projection input route coverage')
    for row in routes:
        original = directory / Path(row['original_path']).name
        final = directory / expected_routes[original.name]
        same((Path(row['original_path']).resolve(), Path(row['path']).resolve(), row['original_sha256'], row['sha256'], row['bytes']), (original.resolve(), final.resolve(), sha(original), sha(final), final.stat().st_size), 'owner_context', original.name + ': exact source/destination hashes and bytes')
    preserved = review['preserved_prior_artifacts']
    same(len(preserved), 26, 'owner_context', '26 pre-existing original/reviewed/normalized artifacts retained')
    preserved_names = []
    for row in preserved:
        path = Path(row['path']).resolve()
        test(path.is_relative_to(directory), 'owner_context', 'preserved artifact is inside authoring directory', str(path))
        preserved_names.append(path.name)
        same((row['sha256_before'], row['sha256_after'], row['bytes_before'], row['bytes_after'], row['unchanged']), (sha(path), sha(path), path.stat().st_size, path.stat().st_size, True), 'owner_context', path.name + ': original bytes preserved')
    same(len(set(preserved_names)), len(preserved_names), 'owner_context', 'unique preserved paths')
    test({target for _, target in NORMALIZATION_FILES.values()} | {'input-normalization-review.json', 'gold-review.json'} <= set(preserved_names), 'owner_context', 'preservation covers normalization and original gold review')
    for row in [*review['linked_previous_reports'], review['script']]:
        same(row['sha256'], sha(Path(row['path'])), 'owner_context', 'linked preceding review or script: ' + Path(row['path']).name)
    declarations = review['changes']
    counts = Counter(row['type'] for row in declarations)
    same(counts, Counter(add_owner_context_business=len(expected_new), entry_owner_context_link=4 * len(plan['entry_pairs']), focus_owner_context_link=4 * len(plan['focus_pairs'])), 'owner_context', 'exact declared projection change cardinalities')
    derived_counts = {'documents': len(documents), 'queries': len(tasks), 'catalog_entries': len(actual_catalog['entries']), 'canonical_business_records': canonical_count, 'new_projection_business_records': len(expected_new), 'total_business_records': len(actual_catalog['businesses']), 'cross_owner_entry_links': len(plan['entry_pairs']), 'unchanged_same_owner_entries': len(actual_catalog['entries']) - len(plan['entry_pairs']), 'focus_rows': len(collection_rows(actual_focus)), 'projected_focus_rows': len(plan['focus_pairs']), 'unchanged_focus_rows': len(collection_rows(actual_focus)) - len(plan['focus_pairs']), 'candidate_binding_checks': len(comparisons), 'change_log_items': len(declarations), 'change_log_types': dict(counts)}
    same(review['counts'], derived_counts, 'owner_context', 'all owner-context counts independently reconstructed')
    seen = set()
    old_entries = {row['evidence_id']: row for row in original_catalog['entries']}
    new_entries = {row['evidence_id']: row for row in actual_catalog['entries']}
    for row in declarations:
        ident = row['record_id']
        kind = row['type']
        components = parse_json_path(row['json_path'])
        marker = kind, ident, row['json_path']
        test(marker not in seen, 'owner_context', 'unique declared projection change', marker)
        seen.add(marker)
        if kind == 'add_owner_context_business':
            expected_before, expected_after = None, expected_new[ident]
            source_name, output_name = 'evidence-catalog-normalized.json', 'evidence-catalog-owner-context.json'
        elif kind == 'entry_owner_context_link':
            field = components[-1]
            test(field in {'business_id', 'canonical_business_id', 'origin_owner', 'document_owner_context'} and ident in plan['entry_pairs'], 'owner_context', ident + ': only approved entry identity fields')
            expected_before, expected_after = old_entries[ident].get(field), new_entries[ident].get(field)
            source_name, output_name = 'evidence-catalog-normalized.json', 'evidence-catalog-owner-context.json'
        else:
            field = components[-1]
            test(kind == 'focus_owner_context_link' and field in {'business_id', 'canonical_business_id', 'origin_owner', 'document_owner_context'} and ident in plan['focus_pairs'], 'owner_context', ident + ': only approved focus identity fields')
            expected_before, expected_after = original_focus_rows[ident].get(field), actual_focus_rows[ident].get(field)
            source_name, output_name = 'task-focus-normalized.json', 'task-focus-owner-context.json'
        same((Path(row['original_path']).resolve(), Path(row['projected_path']).resolve()), ((directory / source_name).resolve(), (directory / output_name).resolve()), 'owner_context', ident + ': declared input/output source')
        same((row['before'], row['after'], row['old'], row['new']), (expected_before, expected_after, expected_before, expected_after), 'owner_context', ident + ': exact declared identity/provenance field values')
        destination = actual_catalog if output_name.startswith('evidence-') else actual_focus
        same(value_at_path(destination, components), expected_after, 'owner_context', ident + ': declared JSONPath points to exact updated value')
    validation = review['frozen_validation']
    same(Path(validation['module_path']).resolve(), (ROOT / 'evidence_validation.py').resolve(), 'owner_context', 'QA validated with frozen offline annotation checker')
    same((validation['function'], validation['sha256_before'], validation['sha256_after'], validation['call_count'], validation['exception']), ('validate_annotations', sha(ROOT / 'evidence_validation.py'), sha(ROOT / 'evidence_validation.py'), 1, None), 'owner_context', 'recorded frozen validator single call with unchanged code')
    expected_arguments = {'tasks': ('queries-normalized.json', 'rows'), 'documents': ('documents-normalized.json', 'documents'), 'catalog': ('evidence-catalog-owner-context.json', None), 'focus_rows': ('task-focus-owner-context.json', 'rows')}
    same(set(validation['arguments']), set(expected_arguments), 'owner_context', 'frozen QA validator argument coverage')
    for key, (filename, selector) in expected_arguments.items():
        pieces = validation['arguments'][key].split(' / ', 1)
        same(Path(pieces[0]).resolve(), (directory / filename).resolve(), 'owner_context', key + ': exact final QA input file')
        same(pieces[1] if len(pieces) == 2 else None, selector, 'owner_context', key + ': exact QA input collection')
    subset_fields({'passed': True, 'catalog_entries': len(actual_catalog['entries']), 'focus_tasks': len(collection_rows(actual_focus)), 'semantic_tasks': sum(task.get('question_form', 'other') != 'other' for task in tasks)}, validation['result'], 'owner_context', 'recorded annotation validation cardinalities')
    returned = dict(packages, catalog=actual_catalog, focus=actual_focus)
    return returned, {'review_sha256': sha(review_path), 'counts': derived_counts, 'canonical_businesses': canonical_count, 'projection_businesses': len(expected_new), 'projected_evidence': len(plan['entry_pairs']), 'projected_focus_rows': len(plan['focus_pairs']), 'unchanged_focus_rows': len(tasks) - len(plan['focus_pairs']), 'candidate_bindings': comparisons, 'preserved_prior_artifacts': len(preserved), 'service_calls': 0,
        'scope': 'Canonical business facts, aliases, quotations, observed states, scope quantities, queries and gold stay unchanged; only offline document-owner lookup identities and explicit provenance are added.'}


def audit_input_normalization():
    directory = ROOT / 'holdout/authoring'
    review_path = directory / 'input-normalization-review.json'
    review = load(review_path)
    same(review['mapping'], NORMALIZATION_REPLACEMENTS, 'input_normalization', 'exact authorized display-name mapping')
    test(review['passed'] is True and not review['failures'], 'input_normalization', 'separate normalization review passed')
    checks = review['checks']
    test(bool(checks) and all(value.get('passed') is True if isinstance(value, dict) else value is True for value in checks.values()), 'input_normalization', 'every recorded normalization check passed')
    for field in ('source_integrity_checks', 'focus_grounding_checks', 'metadata_grounding_checks', 'prior_candidate_grounding_checks'):
        test(isinstance(review[field], list) and all(row.get('passed') is True for row in review[field]), 'input_normalization', field + ': all normalization integrity/grounding rows passed')
    subset_fields({'search_calls': 0, 'score_calls': 0, 'service_calls': 0, 'search_attempts_before_normalization_reported_by_root': 0, 'bundle_before_normalization_reported_by_root': False, 'frozen_service_tests_harness_changed': False, 'semantic_gold_retuning': False}, review['execution_boundary'], 'input_normalization', 'normalization precedes search and changes no frozen code or gold decisions')
    expected_sources = {source for source, _ in NORMALIZATION_FILES.values()}
    same(set(review['field_allowlist']), expected_sources, 'input_normalization', 'registered allowlist covers exactly five input sources')
    routes = review['original_to_normalized']
    same(len(routes), 5, 'input_normalization', 'exactly five normalized copies')
    route_by_source = {Path(row['original_path']).name: row for row in routes}
    same(set(route_by_source), expected_sources, 'input_normalization', 'normalization route source coverage')
    packages, reconstructed, actual_counts = {}, [], Counter()
    for kind, (source_name, normalized_name) in NORMALIZATION_FILES.items():
        source_path, normalized_path = directory / source_name, directory / normalized_name
        source, normalized = load(source_path), load(normalized_path)
        row = route_by_source[source_name]
        same(Path(row['original_path']).resolve(), source_path.resolve(), 'input_normalization', source_name + ': exact original route')
        same(Path(row['path']).resolve(), normalized_path.resolve(), 'input_normalization', source_name + ': exact normalized route')
        same((row['original_sha256'], row['sha256'], row['bytes']), (sha(source_path), sha(normalized_path), normalized_path.stat().st_size), 'input_normalization', source_name + ': before/after hash and output bytes')
        expected, changes = expected_normalization(source, kind)
        same(normalized, expected, 'input_normalization', source_name + ': exact independently reconstructed allowed-text replacement; all other values preserved')
        registered = []
        for declared in review['field_allowlist'][source_name]:
            parts = parse_json_path(declared)
            pointer = '/' + '/'.join(str(part) for part in parts)
            referenced = value_at_path(source, parts)
            additional = (kind == 'metadata' and re.fullmatch(r'/rows/\d+/grounding', pointer)) or re.fullmatch(r'/(?:rows|entries)/\d+/(?:requested_scope|claim_scope)/(?:unit|part_label)', pointer)
            allowed = any(re.fullmatch(pattern, pointer) for pattern in NORMALIZATION_TEXT_PATHS[kind]) or bool(additional)
            test(allowed and (isinstance(referenced, str) or kind == 'metadata' and isinstance(referenced, dict)), 'input_normalization', source_name + ': registered path is explicit human text or unchanged scope label', declared)
            registered.append(pointer)
        same(len(registered), len(set(registered)), 'input_normalization', source_name + ': no duplicate registered fields')
        for change in changes:
            test(any(change['pointer'] == field or change['pointer'].startswith(field + '/') for field in registered), 'input_normalization', source_name + change['pointer'] + ': changed leaf is in registered allowlist')
            reconstructed.append({'source': source_name, 'normalized': normalized_name, **change})
            actual_counts.update(change['replacement_counts'])
        packages[kind] = normalized
    declared_changes = review['changes']
    actual = {(row['source'], row['pointer']): row for row in reconstructed}
    declared_map = {}
    for row in declared_changes:
        source = Path(row['original_path']).name
        pointer = '/' + '/'.join(str(part) for part in row['path_components'])
        key = source, pointer
        test(key not in declared_map, 'input_normalization', source + pointer + ': declared change unique')
        declared_map[key] = row
        same(parse_json_path(row['json_path']), row['path_components'], 'input_normalization', source + pointer + ': JSONPath and typed components agree')
        same(row['type'], 'display_owner_token_normalization', 'input_normalization', source + pointer + ': narrow change classification')
        if key not in actual:
            continue
        expected = actual[key]
        same(Path(row['normalized_path']).resolve(), (directory / expected['normalized']).resolve(), 'input_normalization', source + pointer + ': declared destination')
        same((row['before'], row['after'], row['old'], row['new'], row['replacement_counts']), (expected['before'], expected['after'], expected['before'], expected['after'], expected['replacement_counts']), 'input_normalization', source + pointer + ': exact declared values and substitution counts')
        test(isinstance(row['field'], str) and bool(row['field']), 'input_normalization', source + pointer + ': declared field label accompanies the exact typed path')
        original = load(directory / source)
        parts = row['path_components']
        if len(parts) >= 2 and isinstance(parts[1], int):
            record = value_at_path(original, parts[:2])
            identities = {record[key] for key in ('doc_id', 'task_id', 'evidence_id', 'business_id') if key in record}
            test(row['record_id'] in identities, 'input_normalization', source + pointer + ': declared record identity')
    same(set(declared_map), set(actual), 'input_normalization', 'all actual changed leaves exactly equal all declared changes')
    preserved = review['preserved_prior_artifacts']
    same(len(preserved), 18, 'input_normalization', '18 original/reviewed/QA artifacts preserved')
    names = []
    for row in preserved:
        path = Path(row['path']).resolve()
        test(path.is_relative_to(directory), 'input_normalization', 'preserved prior input path remains inside authoring directory', str(path))
        names.append(path.name)
        same((row['sha256_before'], row['sha256_after'], row['bytes_before'], row['bytes_after'], row['unchanged']), (sha(path), sha(path), path.stat().st_size, path.stat().st_size, True), 'input_normalization', path.name + ': original and reviewed bytes unchanged')
    same(len(names), len(set(names)), 'input_normalization', 'unique preserved original artifact names')
    qa_script_name = 'independent-gold-review.py' if 'script_sha256' in load(directory / 'gold-review.json') else 'qa_gold_review.py'
    test(expected_sources | {'queries-raw.json', 'evidence-catalog-raw.json', 'gold-review.json', 'gold-review.md', qa_script_name, 'metadata-validation.json'} <= set(names), 'input_normalization', 'preservation covers original QA and all routed source artifacts')
    for field in ('linked_original_gold_review', 'linked_original_gold_review_markdown', 'script'):
        link = review[field]
        path = Path(link['path'])
        same(link['sha256'], sha(path), 'input_normalization', field + ': exact linked bytes')
        if 'bytes' in link:
            same(link['bytes'], path.stat().st_size, 'input_normalization', field + ': byte size')
    counts = {'documents': len(collection_rows(packages['documents'])), 'metadata_rows': len(collection_rows(packages['metadata'])), 'queries': len(collection_rows(packages['queries'])), 'evidence_entries': len(packages['catalog']['entries']), 'businesses': len(packages['catalog']['businesses']), 'task_focus_rows': len(collection_rows(packages['focus'])),
        'prior_candidate_decisions_verified': 864, 'changed_text_leaves': len(reconstructed), 'changed_text_leaves_by_input': dict(Counter(row['source'] for row in reconstructed)), 'replacement_occurrences_by_owner_label': dict(actual_counts), 'gold_changes': 0, 'state_changes': 0, 'numeric_scope_changes': 0, 'structural_id_changes': 0}
    for key, value in counts.items():
        saved = review['counts'][key]
        if key == 'changed_text_leaves_by_input':
            # Zero-valued registered inputs are permitted in the report's map.
            saved = {Path(name).name: amount for name, amount in saved.items() if amount}
        same(value, saved, 'input_normalization', 'independent normalization count: ' + key)
    adapter_path = directory / 'materialize_normalized_inputs.py'
    parsed = ast.parse(adapter_path.read_text(encoding='utf8'))
    assignments = [node for node in parsed.body if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == 'ROUTES' for target in node.targets)]
    same(len(assignments), 1, 'input_normalization', 'adapter has one literal route definition')
    same(ast.literal_eval(assignments[0].value), MATERIALIZATION_ROUTES, 'input_normalization', 'adapter route constants equal independently fixed final five paths')
    attempt = load(ROOT / 'reports/holdout-build-attempt-02.json')
    outcome = load(ROOT / 'reports/holdout-build-result-02.json')
    failure = load(ROOT / 'reports/holdout-build-failure-01.json')
    expected_routes = [{'source': 'holdout/authoring/' + source, 'normalized': 'holdout/authoring/' + normalized, 'source_sha256': sha(directory / source), 'normalized_sha256': sha(directory / normalized)} for source, normalized in MATERIALIZATION_ROUTES.items()]
    same(attempt['routes'], expected_routes, 'input_normalization', 'actual adapter logged exact source/normalized routing')
    subset_fields({'phase': 'input_materialization_only', 'adapter_sha256': sha(adapter_path), 'code_manifest_sha256': sha(ROOT / 'code-manifest.json'), 'normalization_review_sha256': sha(review_path), 'ownership_review_sha256': sha(directory / 'input-ownership-review.json'), 'preserved_first_open_sha256': sha(ROOT / 'reports/holdout-first-open.json'), 'heldout_search_calls': 0}, attempt, 'input_normalization', 'input-only rerun links immutable first-open/code/both reviews')
    subset_fields({'passed': True, 'protected_code_unchanged': True, 'authoring_inputs_unchanged': True, 'first_open_preserved': True, 'heldout_search_calls': 0, 'attempt_sha256': sha(ROOT / 'reports/holdout-build-attempt-02.json')}, outcome, 'input_normalization', 'materialization outcome retains code, inputs and first-open marker')
    same(failure['heldout_search_calls'], 0, 'input_normalization', 'first failed input preparation was before any heldout searches')
    stamps = [load(ROOT / 'reports/holdout-first-open.json')['opened_at_utc'], attempt['started_at_utc'], outcome['finished_at_utc'], load(ROOT / 'holdout-manifest.json')['sealed_at_utc'], load(ROOT / 'reports/holdout-attempt.json')['claimed_at_utc']]
    dates = [datetime.fromisoformat(stamp.replace('Z', '+00:00')) for stamp in stamps]
    test(all(a < b for a, b in zip(dates, dates[1:])), 'input_normalization', 'first-open < normalized build < build finish < input seal < one search attempt', stamps)
    return packages, {'review_sha256': sha(review_path), 'source_preservation_files': len(preserved), 'counts': counts, 'changes': reconstructed, 'original_build_failure': failure, 'normalized_build_attempt': attempt, 'normalized_build_result': outcome,
        'limits': 'Input preparation failed once and was repeated with reviewed textual copies before search. Frozen service code was not changed; this is not a held-out search rerun.'}


def nested_changes(before, after, path=''):
    if isinstance(before, dict) and isinstance(after, dict):
        output = []
        for key in sorted(set(before) | set(after)):
            where = path + '/' + key
            if key not in before:
                output.append({'path': where, 'change': 'added', 'after': after[key]})
            elif key not in after:
                output.append({'path': where, 'change': 'removed', 'before': before[key]})
            else:
                output += nested_changes(before[key], after[key], where)
        return output
    return [] if equivalent(before, after) else [{'path': path, 'change': 'modified', 'before': before, 'after': after}]


def audit_qa_changes(tasks, documents, metadata, review):
    directory = ROOT / 'holdout/authoring'
    raw_queries = load(directory / 'queries-raw.json')
    reviewed_queries = load(directory / 'queries-reviewed.json')
    query_before, query_after = collection_rows(raw_queries), collection_rows(reviewed_queries)
    same(query_after, tasks, 'qa_changes', 'final materialized queries equal reviewed rows')
    raw_catalog = load(directory / 'evidence-catalog-raw.json')
    final_catalog = load(directory / 'evidence-catalog-reviewed.json')
    collections = [('queries', query_before, query_after, 'task_id'), ('evidence', raw_catalog['entries'], final_catalog['entries'], 'evidence_id'), ('businesses', raw_catalog['businesses'], final_catalog['businesses'], 'business_id')]
    raw_focus = directory / 'task-focus-raw.json'
    if raw_focus.exists():
        collections.append(('focus', collection_rows(load(raw_focus)), collection_rows(load(directory / 'task-focus-reviewed.json')), 'task_id'))
    actual = []
    declared = review.get('changes', [])
    for label, before_rows, after_rows, field in collections:
        before, after = {r[field]: r for r in before_rows}, {r[field]: r for r in after_rows}
        same(len(before), len(before_rows), 'qa_changes', label + ': unique original IDs')
        same(len(after), len(after_rows), 'qa_changes', label + ': unique reviewed IDs')
        for ident in sorted(set(before) | set(after)):
            if ident not in before:
                deltas = [{'path': '', 'change': 'added', 'after': after[ident]}]
            elif ident not in after:
                deltas = [{'path': '', 'change': 'removed', 'before': before[ident]}]
            else:
                deltas = nested_changes(before[ident], after[ident])
            if deltas:
                related = [record for record in declared if record.get(field) == ident or record.get('record_id') == ident or ident in record.get('record_ids', [])]
                test(bool(related), 'qa_changes', label + '/' + ident + ': actual changes have a declared change record', deltas)
                actual.append({'collection': label, 'id': ident, 'deltas': deltas, 'declared_changes': related})
                for record in related:
                    if 'before' in record and 'after' in record:
                        pairs = [(delta.get('before'), delta.get('after')) for delta in deltas]
                        if ident in before and ident in after:
                            pairs += [(before[ident].get(key), after[ident].get(key)) for key in set(before[ident]) | set(after[ident]) if before[ident].get(key) != after[ident].get(key)]
                        test(any(equivalent(a, record['before']) and equivalent(b, record['after']) for a, b in pairs), 'qa_changes', label + '/' + ident + ': declared before/after equals actual field change')
        surviving = [r[field] for r in before_rows if r[field] in after]
        same([r[field] for r in after_rows if r[field] in before], surviving, 'qa_changes', label + ': existing order retained')
    for filename, digest in raw_queries.get('source_sha256', {}).items():
        same(sha(directory / filename), digest, 'qa_changes', 'query author exact input ' + filename)
    if 'candidate_judgments' in review:
        return audit_fresh_qa(tasks, documents, metadata, review, raw_queries, raw_catalog, final_catalog, actual)
    docs = {row['doc_id']: row for row in documents}
    focus = {row['task_id']: row for row in collection_rows(load(directory / 'task-focus-reviewed.json'))}
    evidence = {row['evidence_id']: row for row in final_catalog['entries']}
    task_map, compared = {row['task_id']: row for row in tasks}, 0
    same([row['task_id'] for row in review['query_review']], [row['task_id'] for row in tasks], 'qa_review', 'all task review rows in task order')
    for row in review['query_review']:
        ident, candidates = row['task_id'], row['candidates']
        task = task_map[ident]
        compared += len(candidates)
        subset_fields({'actor': task['actor'], 'question_form': task['question_form'], 'requested_state': task['requested_state'], 'focus_business_id': focus[ident]['business_id']}, row, 'qa_review', ident + ': labels/focus match')
        same(set(row['independent_accepted_document_ids']), set(task['accepted_document_ids']), 'qa_review', ident + ': independent reviewed gold equals retained gold')
        same((row['reviewed_candidate_count'], len(candidates), {item['doc_id'] for item in candidates}), (12, 12, {doc['doc_id'] for doc in documents if doc['owner'] == task['actor']}), 'qa_review', ident + ': all 12 same-owner candidate identities')
        same({item['doc_id'] for item in candidates if item['accepted']}, set(task['accepted_document_ids']), 'qa_review', ident + ': per-candidate acceptance agrees')
        for item in candidates:
            doc = docs[item['doc_id']]
            same((item['owner'], item['family_id']), (doc['owner'], doc['family_id']), 'qa_review', ident + '/' + item['doc_id'] + ': candidate identity')
            test(all(ident in evidence and evidence[ident]['doc_id'] == item['doc_id'] and evidence[ident]['business_id'] == row['focus_business_id'] for ident in item['target_evidence_ids']), 'qa_review', ident + '/' + item['doc_id'] + ': source/business evidence IDs')
        for supporting in row.get('supporting_source_quotes', []):
            test(supporting['doc_id'] in task['accepted_document_ids'] and all(quote and quote in docs[supporting['doc_id']]['text'] for quote in supporting['quotes']), 'qa_review', ident + ': literal gold source quotations')
    same(compared, 864, 'qa_review', '72 by 12 candidate comparisons')
    same(review['candidate_comparisons'], compared, 'qa_review', 'declared candidate comparison count')
    same({row['doc_id'] for row in review['document_review']}, set(docs), 'qa_review', 'all 36 document reviews')
    for row in metadata:
        ident, grounding = row['doc_id'], row['grounding']
        local = {item['evidence_id'] for item in grounding['evidence']}
        test(all(item['quote'] and item['quote'] in docs[ident]['text'] for item in grounding['evidence']), 'metadata_grounding', ident + ': exact local metadata quotations')
        test(all(item in local for field in ('title_evidence', 'category_evidence', 'main_scope_evidence', 'related_scope_evidence') for item in grounding[field]), 'metadata_grounding', ident + ': metadata reference identity')
        same([item['tag'] for item in grounding['tag_evidence']], row['recorded_ai_response']['tags'], 'metadata_grounding', ident + ': tags in original order')
        test(all(item['evidence_ids'] and set(item['evidence_ids']).issubset(local) for item in grounding['tag_evidence']), 'metadata_grounding', ident + ': all tags grounded')
    return {'actual_changed_records': actual, 'raw_query_rows_exact': equivalent(query_before, query_after), 'raw_reference_entries': len(raw_catalog['entries']), 'reviewed_reference_entries': len(final_catalog['entries']), 'candidate_comparisons': compared, 'declared_change_counts': review.get('change_counts'), 'declared_change_types': dict(Counter(record.get('type') for record in declared))}


def audit_fresh_qa(tasks, documents, metadata, review, raw_queries, raw_catalog, final_catalog, actual_changes):
    """Read the current independently authored QA schema without changing gold.

    All candidate identities, original query rows, added annotations, source
    quotes, metadata grounding and hash links are reconciled independently.
    The author's acceptance rationale is not treated as universal semantic proof.
    """
    directory = ROOT / 'holdout/authoring'
    same(load(directory / 'queries-reviewed.json'), raw_queries, 'qa_changes', 'entire raw/reviewed query package preserved exactly')
    old_entries, new_entries = {e['evidence_id']: e for e in raw_catalog['entries']}, {e['evidence_id']: e for e in final_catalog['entries']}
    old_businesses, new_businesses = {b['business_id']: b for b in raw_catalog['businesses']}, {b['business_id']: b for b in final_catalog['businesses']}
    same(final_catalog['entries'][:len(raw_catalog['entries'])], raw_catalog['entries'], 'qa_changes', 'all original evidence facts and order unchanged')
    same(final_catalog['businesses'][:len(raw_catalog['businesses'])], raw_catalog['businesses'], 'qa_changes', 'all original canonical businesses and order unchanged')
    same({k: v for k, v in raw_catalog.items() if k not in ('entries', 'businesses')}, {k: v for k, v in final_catalog.items() if k not in ('entries', 'businesses')}, 'qa_changes', 'catalog envelope unchanged')
    extra_entry_ids, extra_business_ids = set(new_entries) - set(old_entries), set(new_businesses) - set(old_businesses)
    declarations = review['changes']
    same(Counter(row['type'] for row in declarations), Counter(business_registration=len(extra_business_ids), explicit_subclaim_annotation=len(extra_entry_ids)), 'qa_changes', 'declared additions exactly cover actual added record types')
    seen = set()
    for row in declarations:
        ident = row['record_id']
        test(ident not in seen, 'qa_changes', ident + ': one complete added-record declaration')
        seen.add(ident)
        same((row['artifact'], row['source_artifact'], row['field']), ('evidence-catalog-reviewed.json', 'evidence-catalog-raw.json', 'record'), 'qa_changes', ident + ': exact annotation source/destination')
        expected = new_businesses[ident] if row['type'] == 'business_registration' else new_entries[ident]
        same((row['before'], row['old'], row['after'], row['new']), (None, None, expected, expected), 'qa_changes', ident + ': declared added record equals actual complete record')
        same(value_at_path(final_catalog, parse_json_path(row['json_path'])), expected, 'qa_changes', ident + ': recorded JSONPath resolves exactly')
    same(seen, extra_business_ids | extra_entry_ids, 'qa_changes', 'all and only new records declared')
    raw_new_businesses = {row['business_id']: row for row in raw_queries['new_businesses']}
    same(set(raw_new_businesses), extra_business_ids, 'qa_changes', 'query-only business registrations exactly match raw author list')
    for ident in extra_business_ids:
        subset_fields(raw_new_businesses[ident], new_businesses[ident], 'qa_changes', ident + ': original name/owner/aliases preserved in new registration')
        test(new_businesses[ident]['source_facts_present'] is False and new_businesses[ident]['source_evidence_ids'] == [] and not any(e['business_id'] == ident for e in new_entries.values()), 'qa_changes', ident + ': query-only business has no invented source facts')
    docs, task_map = {d['doc_id']: d for d in documents}, {t['task_id']: t for t in tasks}
    focus_rows = collection_rows(load(directory / 'task-focus-reviewed.json'))
    focus = {row['task_id']: row for row in focus_rows}
    same([row['task_id'] for row in focus_rows], [task['task_id'] for task in tasks], 'qa_review', 'derived focus preserves all task identities and order')
    mapping = {'task_id': 'task_id', 'business_id': 'focus_business_id', 'focus_quote': 'focus_quote', 'background_quotes': 'background_quotes', 'question_form': 'question_form', 'requested_state': 'requested_state', 'requested_scope': 'requested_scope'}
    same(len(review['derived_artifacts']), 1, 'qa_review', 'one explicitly declared derived task-focus artifact')
    derived = review['derived_artifacts'][0]
    subset_fields({'path': 'task-focus-reviewed.json', 'type': 'derived_task_focus', 'source': 'queries-raw.json/rows', 'rows': len(tasks), 'field_mapping': mapping}, derived, 'qa_review', 'exact declared focus mapping')
    resolutions = Counter()
    for task in tasks:
        row, request = focus[task['task_id']], task['requested_scope']
        expected = {key: task[source] for key, source in mapping.items()}
        expected.update(target_description=task['target_description'], scope_note=task['scope_note'], review_status='independent_agent_reviewed')
        if request['extent'] in ('whole', 'part'):
            resolution, unresolved = 'explicit_' + request['extent'], []
        elif request['quantity'] is not None:
            resolution, unresolved = 'quantity_only_extent_unresolved', ['extent_without_named_or_whole_scope']
        else:
            test(not request['expression'].strip(), 'qa_review', task['task_id'] + ': no-scope reference really has no explicit expression')
            resolution, unresolved = 'no_scope_requirement', []
        expected.update(scope_resolution=resolution, unresolved=unresolved)
        same(row, expected, 'qa_review', task['task_id'] + ': derived focus contains only source fields and explicit unresolved scope marker')
        resolutions[resolution] += 1
    candidates = review['candidate_judgments']
    actual_pairs = [(row['task_id'], row['candidate_document_id']) for row in candidates]
    expected_pairs = {(task['task_id'], doc['doc_id']) for task in tasks for doc in documents if task['actor'] == doc['owner']}
    same(set(actual_pairs), expected_pairs, 'qa_review', 'exact 864 same-owner candidate comparisons')
    same(len(actual_pairs), len(expected_pairs), 'qa_review', 'no duplicated candidate judgments')
    accepted, observations = defaultdict(set), defaultdict(dict)
    for row in candidates:
        task, doc = task_map[row['task_id']], docs[row['candidate_document_id']]
        label = task['task_id'] + '/' + doc['doc_id']
        same((row['actor'], row['candidate_owner'], row['candidate_family_id'], row['focus_business_id']), (task['actor'], doc['owner'], doc['family_id'], task['focus_business_id']), 'qa_review', label + ': raw owner/family/canonical target identities')
        relevant = [e for e in new_entries.values() if e['doc_id'] == doc['doc_id'] and e['business_id'] == task['focus_business_id']]
        same(set(row['matching_business_evidence_ids']), {e['evidence_id'] for e in relevant}, 'qa_review', label + ': exact matching canonical evidence IDs')
        same(set(row['candidate_business_ids']), {e['business_id'] for e in new_entries.values() if e['doc_id'] == doc['doc_id']}, 'qa_review', label + ': source document business inventory')
        test(row['source_intro_quote'] and row['source_intro_quote'] in doc['text'] and all(quote and quote in doc['text'] for quote in row['decision_source_quotes']), 'qa_review', label + ': all decision quotations occur in their own original document')
        same(row['judgment'], 'accept' if row['accepted'] else 'reject', 'qa_review', label + ': acceptance marker consistency')
        test(set(row['accepted_support_evidence_ids']).issubset({e['evidence_id'] for e in relevant}), 'qa_review', label + ': accepted support IDs belong to own canonical business and document')
        if row['accepted']:
            accepted[task['task_id']].add(doc['doc_id'])
        same({obs['evidence_id'] for obs in row['observations']}, {e['evidence_id'] for e in relevant}, 'qa_review', label + ': observation coverage exactly matches cited references')
        for obs in row['observations']:
            entry = new_entries[obs['evidence_id']]
            subset_fields({'action': entry['action'], 'observed_state': entry['state'], 'quote': entry['quote'], 'claim_scope': entry.get('claim_scope')}, obs, 'qa_review', label + '/' + entry['evidence_id'] + ': QA observation preserves reference fact and scope')
            observations[task['task_id']][obs['evidence_id']] = {'doc_id': doc['doc_id'], **obs}
    reviews = {row['task_id']: row for row in review['task_reviews']}
    same(len(reviews), len(tasks), 'qa_review', 'one independent task review per task')
    same(set(reviews), set(task_map), 'qa_review', 'task review ID coverage')
    for task in tasks:
        ident, row = task['task_id'], reviews[task['task_id']]
        same(accepted[ident], set(task['accepted_document_ids']), 'qa_review', ident + ': per-candidate decisions equal unchanged raw gold')
        subset_fields({'candidate_count': 12, 'accepted_document_ids': task['accepted_document_ids'], 'independent_gold_matches_original': True, 'question_text_changed': False, 'business_id': task['focus_business_id'], 'question_form': task['question_form'], 'requested_state': task['requested_state'], 'requested_scope': task['requested_scope'], 'scope_resolution': focus[ident]['scope_resolution']}, row, 'qa_review', ident + ': complete task-level QA labels and gold')
        same({obs['evidence_id']: obs for obs in row['observations']}, observations[ident], 'qa_review', ident + ': task observations exactly aggregate candidate observations')
    quote_checks = {row['evidence_id']: row for row in review['evidence_quote_checks']}
    same(set(quote_checks), set(new_entries), 'qa_review', 'every original and added evidence quote audited')
    for ident, entry in new_entries.items():
        occurrences = docs[entry['doc_id']]['text'].count(entry['quote'])
        same(quote_checks[ident], {'evidence_id': ident, 'doc_id': entry['doc_id'], 'exact_source_occurrences': occurrences, 'passed': occurrences == 1}, 'qa_review', ident + ': independently counted literal original quote')
        test(occurrences == 1, 'qa_review', ident + ': unique literal original source')
    changed_counts = {'question_text': 0, 'accepted_document_ids': 0, 'question_annotations': 0, 'existing_evidence_records': 0, 'business_registration': len(extra_business_ids), 'explicit_subclaim_annotation': len(extra_entry_ids), 'packaging_normalization': 0, 'new_task_focus_rows': len(focus_rows)}
    same(review['change_counts'], changed_counts, 'qa_changes', 'all QA change counts independently derived')
    counts = {'documents': len(documents), 'tasks': len(tasks), 'candidate_pairs': len(candidates), 'businesses_raw': len(old_businesses), 'businesses_reviewed': len(new_businesses), 'evidence_raw': len(old_entries), 'evidence_reviewed': len(new_entries), 'answerability': dict(Counter(t['answerability'] for t in tasks)), 'owners': dict(Counter(t['actor'] for t in tasks)), 'question_forms': dict(Counter(t['question_form'] for t in tasks)), 'scope_resolution': dict(resolutions)}
    same(review['counts'], counts, 'qa_review', 'all current QA counts independently derived')
    quotes = []
    for row in metadata:
        ident, grounding = row['doc_id'], row['grounding']
        test(isinstance(grounding, str) and bool(grounding.strip()), 'metadata_grounding', ident + ': authored grounding explanation present')
        fragments = re.findall('「([^」]+)」', grounding)
        test(bool(fragments) and all(fragment in docs[ident]['text'] for fragment in fragments), 'metadata_grounding', ident + ': every quoted grounding fragment occurs in own original source')
        quotes += [(ident, fragment) for fragment in fragments]
    metadata_counts = {'source_documents': len(documents), 'metadata_rows': len(metadata), 'unique_document_ids': len({row['doc_id'] for row in metadata}), 'categories': {category: sum(row['recorded_ai_response']['category'] == category for row in metadata) for category in ('업무보고', '회의록', '정산내역', '미분류')}, 'tags_total': sum(len(row['recorded_ai_response']['tags']) for row in metadata), 'grounding_explanations': len(metadata), 'grounding_body_fragments_checked': len(quotes)}
    same(load(directory / 'metadata-validation.json')['counts'], metadata_counts, 'metadata_grounding', 'metadata source/grounding/category/tag counts independently derived')
    return {'actual_changed_records': actual_changes, 'raw_query_rows_exact': True, 'raw_query_package_exact': True, 'raw_reference_entries': len(old_entries), 'reviewed_reference_entries': len(new_entries), 'candidate_comparisons': len(candidates), 'declared_change_counts': changed_counts, 'metadata_grounding_fragments': len(quotes), 'scope': 'Independent hash/source/record/decision reconciliation. The recorded human-language acceptance reasons and event chronology are not universally certified.'}


def audit_fresh_authorship(directory, source_package, raw_metadata, review):
    same(set(source_package), {'dataset', 'fictional', 'documents'}, 'authorship', 'current source-only envelope has exact declared dataset/fictional/documents fields')
    test(source_package['fictional'] is True, 'authorship', 'source documents explicitly fictional')
    same(set(raw_metadata), {'dataset', 'rows'}, 'authorship', 'current metadata envelope has only dataset and authored rows')
    same(raw_metadata['dataset'], source_package['dataset'], 'authorship', 'metadata and source dataset identifiers agree')
    required = {'raw_files': {'documents-raw.json', 'evidence-catalog-raw.json', 'metadata-raw.json', 'queries-raw.json'}, 'reviewed_files': {'queries-reviewed.json', 'evidence-catalog-reviewed.json', 'task-focus-reviewed.json'}}
    for field, names in required.items():
        rows = review[field]
        same({Path(row['path']).name for row in rows}, names, 'authorship', field + ': exact independently reviewed input/output file coverage')
        same(len(rows), len(names), 'authorship', field + ': no duplicate hash records')
        for row in rows:
            path = directory / Path(row['path']).name
            same((Path(row['path']).resolve(), row['sha256'], row['bytes']), (path.resolve(), sha(path), path.stat().st_size), 'authorship', path.name + ': exact QA source bytes')
            if field == 'raw_files':
                same((row['sha256_after'], row['unchanged']), (sha(path), True), 'authorship', path.name + ': raw bytes unchanged throughout QA')
    same((review['raw_queries_sha256'], review['reviewed_queries_sha256']), (sha(directory / 'queries-raw.json'), sha(directory / 'queries-reviewed.json')), 'authorship', 'QA exact raw/reviewed query hashes')
    same(review['script_sha256'], sha(directory / 'independent-gold-review.py'), 'authorship', 'current independent QA script exact hash')
    same(review['contract_sha256'], sha(ROOT / 'EVIDENCE-CONTRACT.md'), 'authorship', 'QA uses frozen evidence contract')
    same((review['reviewed_tasks'], review['reviewed_documents'], review['reviewed_candidate_pairs']), (72, 36, 864), 'authorship', 'current QA coverage')
    test(review['passed'] is True and not review['errors'] and bool(review['checks']) and all(row.get('passed') is True for row in review['checks'].values()), 'authorship', 'current QA checks passed without errors')
    for field in ('service_code_read', 'service_tests_read', 'development_data_read', 'previous_evaluation_content_read', 'root_or_implementer_data_disclosure'):
        test(review['independence'][field] is False, 'authorship', 'QA recorded independence: ' + field)
    for field in ('search_calls', 'scoring_calls', 'service_calls'):
        same(review['independence'][field], 0, 'authorship', 'QA recorded zero ' + field)
    first = review['first_failed_check_preserved']
    same(first['sha256'], sha(Path(first['path'])), 'authorship', 'first QA failure is preserved by exact hash')
    test(load(Path(first['path']))['passed'] is False, 'authorship', 'preserved initial QA artifact records its failure')
    validation = load(directory / 'metadata-validation.json')
    same(validation['inputs_read'], [(directory / 'documents-raw.json').as_posix()], 'authorship', 'current metadata author declared documents-only read set')
    same((validation['input_sha256'], validation['input_sha256_after']), (sha(directory / 'documents-raw.json'), sha(directory / 'documents-raw.json')), 'authorship', 'metadata source before/after exact hash')
    same((validation['outputsha'], validation['output_sha256'], Path(validation['output_path']).resolve()), (sha(directory / 'metadata-raw.json'), sha(directory / 'metadata-raw.json'), (directory / 'metadata-raw.json').resolve()), 'authorship', 'metadata exact output path and bytes')
    test(validation['passed'] is True and all(value is True for value in validation['checks'].values()), 'authorship', 'recorded metadata checks passed')
    test(validation['checks']['only_designated_source_read'] is True and validation['checks']['no_external_calls'] is True, 'authorship', 'metadata recorded documents-only authorship without external calls')
    same([row['doc_id'] for row in raw_metadata['rows']], [row['doc_id'] for row in source_package['documents']], 'authorship', 'metadata source coverage and order exact')


def audit_materialization(tasks, docs):
    directory = ROOT / 'holdout/authoring'
    original_source_package = load(directory / 'documents-raw.json')
    normalized, normalization_report = audit_input_normalization() if (directory / 'input-normalization-review.json').is_file() else ({}, None)
    ownership_report = None
    if normalized and (directory / 'input-ownership-review.json').is_file():
        normalized, ownership_report = audit_owner_context(normalized)
    source_package = normalized.get('documents', original_source_package)
    source_fields = {'dataset', 'fictional', 'documents'} if 'dataset' in original_source_package else {'dataset_id', 'synthetic', 'documents'}
    same(set(original_source_package), source_fields, 'authorship', 'metadata original source package contains only source documents and named dataset/fictional provenance')
    source = source_package['documents']
    source_map = {doc['doc_id']: doc for doc in source}
    validation = load(ROOT / 'reports/holdout-input-validation.json')
    pdf_checks = {row['doc_id']: row for row in validation['pdf_checks']}
    same(set(source_map), {doc['doc_id'] for doc in docs}, 'materialization', 'authored/materialized document coverage')
    entries = []
    for doc in docs:
        original, path = source_map[doc['doc_id']], ROOT / 'holdout/bundle' / doc['path']
        pages, extracted = pdf_text(path.read_bytes())
        same((pages, extracted), (1, doc['expected_text']), 'materialization', doc['doc_id'] + ': independent PDF Unicode decode equals saved extraction')
        same(sha(path), doc['sha256'], 'materialization', doc['doc_id'] + ': PDF hash')
        same(input_tokens(original['text']), input_tokens(extracted), 'materialization', doc['doc_id'] + ': source/PDF token order')
        same(''.join(original['text'].split()), ''.join(extracted.split()), 'materialization', doc['doc_id'] + ': source/PDF nonwhitespace characters')
        wrapped = '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in original['text'].splitlines())
        same(extracted, '\n'.join(line for line in wrapped.splitlines() if line.strip()), 'materialization', doc['doc_id'] + ': exact wrapping rule')
        subset_fields({'text_exact': True, 'tokens_unchanged': True, 'bytes': path.stat().st_size}, pdf_checks[doc['doc_id']], 'materialization', doc['doc_id'] + ': saved materializer checks')
        same((original['owner'], original['family_id']), (doc['owner'], doc['family_id']), 'materialization', doc['doc_id'] + ': unchanged owner/family')
        entries.append({'doc_id': doc['doc_id'], 'pages': pages, 'sha256': doc['sha256'], 'bytes': path.stat().st_size, 'independent_text_match': extracted == doc['expected_text']})
    raw_metadata = load(directory / 'metadata-raw.json')
    metadata = normalized.get('metadata', raw_metadata)['rows']
    same(load(ROOT / 'holdout/bundle/assets/metadata.json'), [{key: row[key] for key in ('doc_id', 'version', 'recorded_ai_response')} for row in metadata], 'materialization', 'metadata content preserved exactly')
    same(tasks, collection_rows(normalized.get('queries', load(directory / 'queries-reviewed.json'))), 'materialization', 'reviewed/normalized questions and unchanged gold preserved exactly')
    same(sha(Path('C:/Windows/Fonts/malgun.ttf')), validation['font_sha256'], 'materialization', 'font bytes hash')
    same(load(ROOT / 'holdout/annotations/evidence-catalog.json'), normalized.get('catalog', load(directory / 'evidence-catalog-reviewed.json')), 'materialization', 'reviewed/normalized catalog preserved exactly')
    same(collection_rows(load(ROOT / 'holdout/annotations/task-focus.json')), collection_rows(normalized.get('focus', load(directory / 'task-focus-reviewed.json'))), 'materialization', 'all reviewed/normalized task-focus rows preserved exactly')
    review = load(directory / 'gold-review.json')
    expected_reads = [(directory / 'documents-raw.json').as_posix()]
    if 'raw_files' in review:
        audit_fresh_authorship(directory, original_source_package, raw_metadata, review)
    else:
        for field, filename in {'raw_queries_sha256': 'queries-raw.json', 'reviewed_queries_sha256': 'queries-reviewed.json', 'raw_source_sha256': 'documents-raw.json'}.items():
            same(review[field], sha(directory / filename), 'authorship', 'QA exact linked ' + filename)
        for field in ('raw_input_hashes', 'reviewed_artifact_hashes'):
            for filename, digest in review[field].items():
                same(digest, sha(directory / filename), 'authorship', 'QA linked unchanged ' + filename)
        same(sha(directory / 'qa_gold_review.py'), review['qa_script_sha256'], 'authorship', 'independent QA script bytes')
        subset_fields({'reviewed_tasks': 72, 'reviewed_documents': 36, 'reviewed_metadata_rows': 36, 'reviewed_raw_evidence_entries': len(load(directory / 'evidence-catalog-raw.json')['entries']), 'reviewed_evidence_entries': len(load(directory / 'evidence-catalog-reviewed.json')['entries'])}, review, 'authorship', 'QA actual coverage')
        test(review['passed'] is True and not review['issues'] and bool(review['checks']) and all(value is True for value in review['checks'].values()), 'authorship', 'QA recorded checks passed without issues')
        metadata_validation = load(directory / 'metadata-validation.json')
        same(raw_metadata['inputs_read'], expected_reads, 'authorship', 'metadata declared documents-only read set')
        same(metadata_validation['inputs_read'], expected_reads, 'authorship', 'metadata validation read set')
        same((raw_metadata['annotation_exposure'], metadata_validation['annotation_exposure']), ('none', 'none'), 'authorship', 'metadata declared annotation blindness')
        same(metadata_validation['source_sha256'], sha(directory / 'documents-raw.json'), 'authorship', 'metadata linked source')
        same(metadata_validation['metadata_sha256'], sha(directory / 'metadata-raw.json'), 'authorship', 'metadata linked authored file')
        test(metadata_validation['author_review']['no_query_search_development_or_external_material_used'] is True, 'authorship', 'metadata author recorded role separation')
    # Original gold review always uses its original text and metadata. A later
    # input-only mechanical normalization must not rewrite the QA reference.
    changes = audit_qa_changes(collection_rows(load(directory / 'queries-reviewed.json')), original_source_package['documents'], raw_metadata['rows'], review)
    return {'documents': len(entries), 'per_document': entries, 'service_calls': 0, 'decoder': 'stdlib zlib + bounded one-font Identity-H ToUnicode/TJ decoder', 'qa_changes': changes,
        'input_normalization': normalization_report, 'owner_context': ownership_report, 'metadata_inputs_read': expected_reads, 'recorded_QA_checks': len(review['checks']), 'provenance_limit': 'Authorship read sets and role separation are records, not OS isolation; PDF character equality does not certify semantics or page visual design.'}


def protected_paths():
    return {path.relative_to(ROOT).as_posix() for path in (ROOT / 'service/doc_service').rglob('*.py')} | {path.relative_to(ROOT).as_posix() for path in (ROOT / 'tests').glob('*.py')} | {'metrics.py', 'run_comparison.py', 'evidence_validation.py', 'scope_validation.py', 'PLAN.md', 'EVIDENCE-CONTRACT.md', 'build_holdout.py', 'seal_inputs.py', 'run_search_tests.py'}


def import_integrity():
    parsed = ast.parse(Path(__file__).read_text(encoding='utf8'))
    imports = [node.module for node in ast.walk(parsed) if isinstance(node, ast.ImportFrom)] + [alias.name for node in ast.walk(parsed) if isinstance(node, ast.Import) for alias in node.names]
    forbidden = {'metrics', 'run_comparison', 'evidence_validation', 'scope_validation', 'build_holdout', 'seal_inputs', 'analyze_saved_results'}
    test(all(name.split('.')[0] in sys.stdlib_module_names for name in imports if name), 'audit_independence', 'all imports are standard library', imports)
    test(not any(name and (name.split('.')[0] in forbidden or name.startswith('doc_service')) for name in imports), 'audit_independence', 'no evaluator/scorer/service imports')
    loaded = [name for name in sys.modules if name.split('.')[0] in forbidden or name.startswith('doc_service')]
    same(loaded, [], 'audit_independence', 'no prohibited modules loaded')
    test(sys.dont_write_bytecode, 'audit_independence', 'Python bytecode writes disabled with -B')
    return {'imports': imports, 'prohibited_modules_loaded': loaded, 'standard_library_only': True, 'sqlite_access': 'mode=ro&immutable=1, PRAGMA query_only=ON', 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0}


def preparation_history():
    paths = [ROOT / 'reports/post-run-audit-preparation.json']
    paths += sorted((ROOT / 'reports').glob('post-run-audit-preparation-[0-9][0-9].json'))
    return [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'auditor_script_sha256': load(path)['auditor_script_sha256'], 'prepared_at_utc': load(path)['prepared_at_utc']} for path in paths if path.is_file()]


def execute_audit(attempt_number=1):
    started = datetime.now(timezone.utc).isoformat()
    independent = import_integrity()
    code = load(ROOT / 'code-manifest.json')
    holdout = load(ROOT / 'holdout-manifest.json')
    raw = load(ROOT / 'reports/raw-output-manifest.json')
    code_paths = protected_paths()
    input_paths = file_set(ROOT / 'holdout/authoring') | file_set(ROOT / 'holdout/bundle') | file_set(ROOT / 'holdout/annotations')
    raw_paths, raw_folders = raw_coverage()
    prior_paths = {path.relative_to(MAIN).as_posix() for path in (MAIN / 'ai-review-runs').rglob('*') if path.is_file() and not path.is_relative_to(ROOT)}
    def integrity():
        return {'code': ledger(ROOT / 'code-manifest.json', code_paths), 'holdout': ledger(ROOT / 'holdout-manifest.json', input_paths),
            'raw_outputs': ledger(ROOT / 'reports/raw-output-manifest.json', raw_paths), 'prior_artifacts': ledger(ROOT / 'reports/prior-artifact-ledger.json', prior_paths, base=MAIN, group='prior_artifacts')}
    before = integrity()
    same(before['prior_artifacts']['files'], 9098, 'prior_artifacts', 'all 9098 original files retained')
    review = load(ROOT / 'reports/code-final-review.json')
    same(set(review['reviewed_source_sha256']), code_paths, 'code_review', 'independent review exact protected-file coverage')
    same(review['reviewed_source_sha256'], {path: sha(ROOT / path) for path in code_paths}, 'code_review', 'review source hashes equal frozen files')
    test(review['passed'] is True and not review['known_blockers'], 'code_review', 'code review recorded complete without blockers')
    same(code['code_review_sha256'], sha(ROOT / 'reports/code-final-review.json'), 'code_review', 'code seal links final review')
    tests = load(ROOT / code['new_tests_run'] / 'result.json')
    test(tests['executed'] == tests['passed'] and tests['executed'] >= 316 and not tests['failures'] and not tests['errors'], 'code_review', 'final tests meet frozen test gate')
    regression = load(ROOT / code['regression_run'] / 'result.json')
    same(regression['passed'], 61, 'code_review', '61 service regressions passed')
    same(holdout['code_manifest_sha256'], sha(ROOT / 'code-manifest.json'), 'timeline', 'input seal links frozen code')
    opened = load(ROOT / 'reports/holdout-first-open.json')
    claim = load(ROOT / 'reports/holdout-attempt.json')
    same(opened['code_manifest_sha256'], sha(ROOT / 'code-manifest.json'), 'timeline', 'root first-open links code seal')
    test(code['root_read_holdout_contents_before_seal'] is False and opened['implementation_author_read_holdout_contents_before_code_seal'] is False, 'timeline', 'recorded pre-seal root abstention')
    run_manifest = load(ROOT / 'reports/holdout-01/run-input-manifest.json')
    summary = load(ROOT / 'reports/holdout-01/summary.json')
    chronology = [('code_freeze', code['sealed_at_utc']), ('root_first_content_open', opened['opened_at_utc']), ('input_freeze', holdout['sealed_at_utc']), ('one_shot_claim', claim['claimed_at_utc']), ('run_inputs_recorded', run_manifest['created_before_search_utc']), ('run_finished', summary['executed_at_utc']), ('raw_outputs_sealed', raw['sealed_at_utc'])]
    times = [datetime.fromisoformat(value.replace('Z', '+00:00')) for _, value in chronology]
    test(all(a < b for a, b in zip(times, times[1:])), 'timeline', 'strict seal/open/inputs/claim/execute/output chronology', chronology)
    if 'reviewed_at_utc' in review:
        reviewed = datetime.fromisoformat(review['reviewed_at_utc'].replace('Z', '+00:00'))
        test(datetime.fromisoformat(tests['finished_at_utc'].replace('Z', '+00:00')) < reviewed < times[0], 'timeline', 'final tests and review precede code freeze')
    same(claim['output'], 'reports/holdout-01', 'timeline', 'one claimed held-out output')
    heldout_runs = sorted(path.parent.relative_to(ROOT).as_posix() for path in (ROOT / 'reports').rglob('run-input-manifest.json') if load(path).get('dataset') == 'holdout')
    same(heldout_runs, ['reports/holdout-01'], 'timeline', 'exactly one stored holdout trial')
    auditor_open = load(ROOT / 'reports/post-run-audit-first-open.json')
    same(auditor_open['manifest_sha256'], {path: sha(ROOT / path) for path in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json')}, 'timeline', 'auditor first-open links all input/output seals')
    test(times[-1] < datetime.fromisoformat(auditor_open['opened_at_utc']) <= datetime.fromisoformat(started), 'timeline', 'auditor opens only after completed output seal')
    test(auditor_open['parent_release_received'] is True and auditor_open['holdout_contents_opened_before_release'] is False, 'timeline', 'parent release gate recorded before holdout access')
    preparation_records = preparation_history()
    preparation = load(ROOT / preparation_records[-1]['path'])
    corrections = None
    if attempt_number == 1:
        same(preparation['auditor_script_sha256'], sha(Path(__file__)), 'audit_independence', 'auditor unchanged since preparation')
    else:
        correction_path = ROOT / f'reports/post-run-audit-schema-revision-{attempt_number:02d}.json'
        corrections = load(correction_path)
        same(corrections['script_sha256'], sha(Path(__file__)), 'audit_independence', 'post-access schema correction script exact recorded hash')
        same(corrections['pre_release_preparation_sha256'], sha(ROOT / preparation_records[-1]['path']), 'audit_independence', 'schema correction links untouched pre-release preparation')
        original_script = ROOT / 'reports/post-run-audit-code-01.py'
        same(sha(original_script), preparation['auditor_script_sha256'], 'audit_independence', 'first attempted auditor was exactly the pre-release prepared script')
        test(corrections['after_first_holdout_access'] is True and corrections['service_calls'] == corrections['search_calls'] == 0, 'audit_independence', 'schema revision is explicitly post-access and read-only')
        critical = {'response_metrics', 'aggregate', 'scope_valid', 'scope_key', 'request_key', 'scope_relation', 'reference_scope', 'reference_fit', 'reference_summary', 'request_scope_status', 'channel_occurrences', 'all_observation_fields', 'clauses_used', 'evidence_diagnostics', 'independent_polarity', 'semantic_diagnostics', 'alias_outcome', 'audit_trial'}
        def definitions(path):
            tree = ast.parse(path.read_text(encoding='utf8'))
            return {node.name: ast.dump(node, include_attributes=False) for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in critical}
        before_definitions, after_definitions = definitions(original_script), definitions(Path(__file__))
        same(set(before_definitions), critical, 'audit_independence', 'all original metric/scope criteria identified')
        same(after_definitions, before_definitions, 'audit_independence', 'retrieval, evidence, scope and fit criteria unchanged after reading results')
    test(preparation['passed'] is True and preparation['holdout_content_read'] is False, 'audit_independence', 'preparation used no new holdout')
    test(datetime.fromisoformat(preparation['prepared_at_utc']) < datetime.fromisoformat(auditor_open['opened_at_utc']), 'timeline', 'auditor prepared before first content access')
    if len(preparation_records) > 1:
        same(preparation['supersedes_preparation'], preparation_records[-2], 'audit_independence', 'new auditor preparation links unchanged prior preparation SHA')
        initial_script = ROOT / 'reports/post-run-audit-before-normalization-01.py'
        same(sha(initial_script), preparation_records[0]['auditor_script_sha256'], 'audit_independence', 'original prepared auditor script preserved')
        same(sha(ROOT / 'reports/post-run-audit-preparation-original-01.json'), preparation_records[0]['sha256'], 'audit_independence', 'original preparation bytes preserved')
    for row in preparation.get('authorized_pre_release_code_reads', []):
        same(sha(ROOT / row['path']), row['sha256'], 'audit_independence', row['path'] + ': authorized adapter source unchanged since auditor preparation')
    print('Pre-audit ledgers and timeline inspected; independently reconstructing saved responses.', flush=True)
    heldout, tasks, docs = audit_trial()
    materialization = audit_materialization(tasks, docs)
    final_dev = Path(code['development_run']).name
    development = audit_development(final_dev)
    diagnostics = audit_saved_diagnostics({'dev': development['runs'][final_dev], 'holdout': heldout}, final_dev)
    after = integrity()
    same(before, after, 'audit_independence', 'all frozen and original inputs/outputs unchanged throughout audit')
    independent_after = import_integrity()
    same(independent, independent_after, 'audit_independence', 'no prohibited module loaded during audit')
    return {'passed': not FAILURES, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'failures': list(FAILURES),
        'started_at_utc': started, 'completed_at_utc': datetime.now(timezone.utc).isoformat(), 'auditor_script_sha256': sha(Path(__file__)),
        'checks': sum(CHECKS.values()), 'checks_by_category': dict(CHECKS), 'independence': independent_after,
        'integrity_before': before, 'integrity_after': after, 'timeline': [{'event': key, 'utc': stamp} for key, stamp in chronology],
        'raw_output_directories': raw_folders, 'heldout_run_directories': heldout_runs, 'auditor_first_open': auditor_open, 'auditor_preparation_history': preparation_records, 'audit_attempt_number': attempt_number, 'post_access_schema_revision': corrections,
        'counts': {'requests': heldout['requests'], 'responses': heldout['responses'], 'search_responses': heldout['search_requests'], 'paired_queries': len(tasks), 'documents': len(docs), 'candidate_explanations': heldout['semantic_interpretation']['all_candidate_explanations'], 'prior_files': before['prior_artifacts']['files'], 'protected_code_files': before['code']['files'], 'input_files': before['holdout']['files'], 'raw_output_files': before['raw_outputs']['files']},
        'holdout': heldout, 'materialization': materialization, 'development': development, 'saved_result_diagnostics': diagnostics,
        'formulas': {'retrieval': 'First accepted rank from 216 raw search responses; all 60 positive and 12 negative query denominators retained, including failures.', 'mrr': 'Rational reciprocal-rank sum / all positive tasks, converted to float only at the end.', 'observations': 'Check literal source and annotated same-document/action/business, then independent scope references, then observed state. Every raw channel expression is inspected before semantic deduplication.', 'fit': 'Only verified actually used claims; same-scope conflicting reference states are unresolved; no used evidence makes document fit unavailable.', 'requested_scope': 'Empty unspecified/all-null means no scope constraint; nonempty unspecified/all-null remains explicit unresolved scope.'},
        'limits': ['감사 통과는 저장 자료·계산·한정된 참조의 일치이며 의미 정확성이나 검색 개선의 보증이 아니다.', '질문 대상·인용 사실·수행 범위·조건 충족·검색 적중을 서로 대신하여 성공 처리하지 않는다.', '누락 근거·missing·unavailable·참조 충돌은 성공으로 계산하지 않는다. used claim만 평가하며 주석 완전성·사건 시점·전체 자연어를 보증하지 않는다.', '사전 미열람·역할 분리·각 방식 한 번 실행은 기록에 의한 확인이며 OS 격리나 기록되지 않은 외부 실행 부재의 증명은 아니다.', 'family_id는 서비스 fixture에서 접근 가능한 값이며 검색 입력에 전달되지 않는 정답 주석과 구별한다.', 'PDF 검사는 생성기의 한 글꼴 Identity-H/ToUnicode/TJ 형태에 한정한 문자 대조이며 렌더링이나 범용 PDF 해석의 보증은 아니다.']}


def write_markdown(report, path):
    rows = ['# 저장 원결과 독립 감사', '', '**감사 ' + ('통과' if report['passed'] else '실패') + '**. 서비스·검색·점수 함수 호출은 모두 0회다. 감사 통과는 원결과·원장·참조 계산의 일치를 뜻하며 의미 정확성의 보증은 아니다.', '']
    history = report.get('prior_audit_attempts', [])
    if history:
        rows += ['감사 실행 이력:', '']
        for prior in history:
            rows.append(f"- {prior['attempt']:02d}차: {prior['checks']:,}개 검사 후 {'통과' if prior['passed'] else '실패'}. 실패 유형: " + ', '.join(prior['failure_types']) + f". 원본 보고서·스크립트·로그는 {prior['report_path']} 등에 그대로 남겼다.")
        rows += ['', '첫 감사는 이전 QA 파일명·dataset 포장·해시 키를 새 QA 형식에 적용한 감사 도구 오류로 중단됐다. 수정판은 실제 raw_files/reviewed_files, candidate_judgments/task_reviews, 문서 인용형 메타데이터 기록을 동일한 출처·정답·변경 보존 조건으로 연결했다. 검색·범위·조건 판정 산식은 최초 감사 코드와 AST(구문 트리)로 동일함을 확인했다. 저장 결과를 다시 읽은 감사 횟수와 세 방식 각 한 번의 검색 실험을 구별한다.', '']
    if 'holdout' in report:
        result, totals = report['holdout'], report['counts']
        summary, evidence = result['recomputed'], result['evidence_diagnostics']
        rows += ['| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |', '| --- | ---: | ---: | ---: | ---: | ---: |']
        for arm in ARMS:
            metrics = summary['arms'][arm]
            rows.append(f"| {arm} | {metrics['hit1_correct']}/{summary['answerable_total']} | {metrics['hit3_correct']}/{summary['answerable_total']} | {metrics['mrr']:.6f} | {metrics['false_positive']}/{summary['unanswerable_total']} | {metrics['execution_failures']} |")
        delta = summary['pairs']['metadata_to_improved']
        rows += ['', f"새 평가 {totals['documents']}문서·{totals['paired_queries']}질문·{totals['search_responses']}검색 원응답을 대조했다. 기존 메타데이터 대비 Hit@1 개선 {delta['gained']}건, 악화 {delta['lost']}건이다. 실패 응답도 분모에 포함했다.", '',
            '| 검사 축 | 독립 재계산 집계 |', '| --- | --- |']
        for field in ('focus_status_counts', 'used_evidence_counts', 'polarity_counts', 'requested_scope_status_counts', 'scope_counts', 'requirement_fit_counts', 'requirement_summary_counts', 'state_alias_counts'):
            rows.append('| ' + field + ' | `' + json.dumps(evidence[field], ensure_ascii=False) + '` |')
        extra = result['evidence_interpretation']
        rows += ['', f"관찰 채널 {extra['used_occurrences_before_deduplication']}건에서 의미상 중복 {extra['duplicates_removed_within_document']}건을 제거했다. 제거 전 모든 scope expression을 확인했으며, 원채널 범위 표현 위반 {len(extra['raw_scope_expression_violations'])}건·state 별칭 불일치 {len(extra['raw_state_alias_mismatches'])}건·observed_state 누락 {len(extra['raw_observed_state_missing'])}건을 별도로 보존했다.", '',
            f"정답 문서 내부의 다른 업무 근거 사용 질의 {evidence['gold_wrong_evidence_tasks']}개, 정답 설명은 있지만 사용 근거가 없는 질의 {evidence['gold_no_evidence_tasks']}개다. 인용·업무·속성·같은 수행 범위를 확인한 실제 사용 근거만 상태·조건 대조에 썼다. 같은 부분 범위의 상반된 참조를 선택하지 않았고, 0근거·미검증·누락을 조건 판정 성공으로 세지 않았다.", '',
            f"이전 원본 {totals['prior_files']:,}파일, 보호 코드 {totals['protected_code_files']}파일, 새 입력 {totals['input_files']}파일, 원출력 {totals['raw_output_files']}파일의 경로 집합·SHA-256·바이트 수를 검사 전후 대조했다. 직전 holdout의 41개 bundle 파일은 dev에 byte 동일하게 남아 있다. 개발 실행의 본문·기존 메타데이터 원응답도 직전 원응답과 대조했다.", '',
            '코드 동결 → 구현자 첫 열람 → 입력 동결 → 단일 시도 선점 → 실행 → 원출력 동결 → 독립 감사 순서를 확인했다. 같은 소유자·후보·원질문·limit20·v1·메타데이터·쿼터·시계·여섯 순열과 검색 전후 DB 상태를 대조했다. SQLite는 읽기 전용으로 열었고 DB 바이트 해시도 읽기 전후 확인했다.', '',
            '검토 전/후 질의·근거·업무·초점 변경을 실제 필드 차이로 기록하고 QA 변경 기록과 연결했다. PDF는 표준 라이브러리의 한정된 CMap 문자 해독으로 원문·저장 추출문·줄바꿈·토큰을 대조했다. saved-result-diagnostics.json의 출처 해시·검색 지표·상태/범위/조건 집계·질의 간 관찰 일관성도 독립 계산과 대조했다.', '']
        normalization = report['materialization'].get('input_normalization')
        if normalization:
            rows += [f"최초 입력 생성은 본문에 소유자 ID 표기가 있어 검색 전에 중단되었다. 원본·검토본·최초 실패 기록을 보존하고 허용된 사람용 텍스트 {normalization['counts']['changed_text_leaves']}개 구간의 표시명만 기계 치환한 입력 사본으로 생성을 다시 진행했다. 원래 gold QA는 원본 기준으로 따로 대조했고, 정규화는 raw/reviewed → normalized → bundle 전 단계의 필드·해시로 검증했다. 구조 ID·정답·상태·범위 수치·단위·부분 이름은 그대로다. 입력 준비 재실행은 새 검색 재실행과 구분하며, 실제 검색은 세 방식 각 한 번이다.", '']
        ownership = report['materialization'].get('owner_context')
        if ownership:
            rows += [f"오프라인 주석에는 원래 업무 {ownership['canonical_businesses']}개를 보존하면서 조회 소유자 문맥용 업무 ID {ownership['projection_businesses']}개를 추가했다. 교차 소유자 근거 {ownership['projected_evidence']}개와 질문 초점 {ownership['projected_focus_rows']}개의 lookup ID만 provenance와 함께 연결했으며, 원래 업무 ID·이름·별칭·인용·상태·범위·질의·정답은 보존했다. 864개 질문/동일 소유자 후보 조합의 원 근거 ID 연결이 변하지 않았는지 독립 대조했다. 최종 연결은 raw/reviewed → 표시명 정규화 → 소유자 문맥 주석 → bundle 순서다.", '']
    rows += ['한계:', ''] + ['- ' + item for item in report.get('limits', ['감사 실행 중 오류가 발생했으며 최초 실패 자료를 보존했다.'])]
    if report['failures']:
        rows += ['', '감사 실패 항목:', ''] + ['- ' + failure['category'] + ': ' + failure['check'] for failure in report['failures']]
    rows += ['', '상세 근거와 모든 실패는 같은 이름의 JSON에 보존했다.', '']
    with path.open('x', encoding='utf8') as stream:
        stream.write('\n'.join(rows))


def prepare():
    import importlib.util
    import io
    import unittest
    independence = import_integrity()
    suite_path = ROOT / 'reports/post-run-audit-selftest.py'
    spec = importlib.util.spec_from_file_location('auditor_synthetic_selftest', suite_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    buffer = io.StringIO()
    tested = unittest.TextTestRunner(stream=buffer, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    docs = load(ROOT / 'dev/bundle/assets/documents.json')
    pdf_results = []
    for doc in docs:
        pages, text = pdf_text((ROOT / 'dev/bundle' / doc['path']).read_bytes())
        pdf_results.append({'doc_id': doc['doc_id'], 'passed': pages == 1 and text == doc['expected_text']})
    prior = preparation_history()
    revision = len(prior) + 1
    report = {'passed': tested.wasSuccessful() and all(row['passed'] for row in pdf_results) and not FAILURES, 'service_calls': 0, 'scoring_calls': 0, 'holdout_content_read': False, 'holdout_data_content_read': False,
        'prepared_at_utc': datetime.now(timezone.utc).isoformat(), 'auditor_script_sha256': sha(Path(__file__)), 'selftest_sha256': sha(suite_path), 'selftests_executed': tested.testsRun, 'selftest_log': buffer.getvalue(),
        'development_pdf_checks': pdf_results, 'independence': independence, 'checks': dict(CHECKS), 'failures': list(FAILURES), 'revision': revision,
        'authorized_pre_release_code_reads': [], 'holdout_content_definition': 'Fresh authored source documents, metadata, questions, annotations and normalization data; explicitly authorized input-adapter code inspection is recorded separately.'}
    if prior:
        report['supersedes_preparation'] = prior[-1]
        report['revision_reason'] = 'Add provenance checks for preserved input preparation failure, strictly mechanical display-name normalization and explicit canonical business/document-owner annotation lookup contexts before the first search.'
        adapter = ROOT / 'holdout/authoring/materialize_normalized_inputs.py'
        report['authorized_pre_release_code_reads'] = [{'path': adapter.relative_to(ROOT).as_posix(), 'sha256': sha(adapter), 'authorization': 'Parent explicitly allowed this adapter source inspection while authored data remained unopened.'}]
    destination = ROOT / 'reports' / ('post-run-audit-preparation.json' if revision == 1 else f'post-run-audit-preparation-{revision:02d}.json')
    dump_new(destination, report)
    print(json.dumps({key: report[key] for key in ('passed', 'selftests_executed', 'service_calls', 'holdout_content_read', 'auditor_script_sha256')}, ensure_ascii=False), flush=True)
    return 0 if report['passed'] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare', action='store_true', help='Only invented fixtures and OLD-as-dev PDF checks; no new holdout content.')
    group.add_argument('--execute', action='store_true', help='One read-only saved-artifact audit after explicit parent release.')
    parser.add_argument('--released', action='store_true', help='Parent has released completed holdout, output seal, and diagnostics.')
    parser.add_argument('--attempt-number', type=int, default=1, help='Explicit numbered read-only correction attempt; never reexecutes searches or overwrites earlier audit reports.')
    args = parser.parse_args()
    if args.prepare:
        if (ROOT / 'reports/post-run-audit-first-open.json').exists():
            parser.error('Post-access schema corrections cannot be relabelled as blind preparation.')
        return prepare()
    if not args.released:
        parser.error('The explicit parent release is required for any holdout content access.')
    for required in ('reports/raw-output-manifest.json', 'reports/saved-result-diagnostics.json', 'reports/post-run-audit-preparation.json'):
        if not (ROOT / required).is_file():
            parser.error('Missing required sealed/prepared artifact: ' + required)
    number = args.attempt_number
    if number < 1:
        parser.error('Audit attempt numbers are positive.')
    stem = 'post-run-audit' if number == 1 else f'post-run-audit-{number:02d}'
    if (ROOT / f'reports/post-run-audit-attempt-{number:02d}-start.json').exists() or (ROOT / f'reports/{stem}.json').exists():
        parser.error('This audit attempt already exists; preserve it instead of overwriting.')
    prior_reports = []
    for prior_number in range(1, number):
        prior_stem = 'post-run-audit' if prior_number == 1 else f'post-run-audit-{prior_number:02d}'
        path = ROOT / f'reports/{prior_stem}.json'
        if not path.is_file():
            parser.error('A correction attempt must retain every prior numbered audit report.')
        prior = load(path)
        prior_reports.append({'attempt': prior_number, 'passed': prior['passed'], 'checks': prior['checks'], 'failure_types': sorted({row['category'] for row in prior['failures']}), 'failures': [{'category': row['category'], 'check': row['check']} for row in prior['failures']], 'report_path': path.relative_to(ROOT).as_posix(), 'report_sha256': sha(path), 'script_sha256': prior['auditor_script_sha256'], 'service_calls': prior['service_calls']})
    if number > 1 and not (ROOT / f'reports/post-run-audit-schema-revision-{number:02d}.json').is_file():
        parser.error('A post-access correction record is required; original search data must remain unchanged.')
    start = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'script_sha256': sha(Path(__file__)), 'service_calls': 0, 'search_reexecution': False}
    dump_new(ROOT / f'reports/post-run-audit-attempt-{number:02d}-start.json', start)
    with (ROOT / f'reports/post-run-audit-code-{number:02d}.py').open('xb') as stream:
        stream.write(Path(__file__).read_bytes())
    if number == 1:
        dump_new(ROOT / 'reports/post-run-audit-first-open.json', {'opened_at_utc': datetime.now(timezone.utc).isoformat(), 'parent_release_received': True, 'holdout_contents_opened_before_release': False,
            'manifest_sha256': {name: sha(ROOT / name) for name in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json')}, 'service_calls': 0})
    try:
        report = execute_audit(number)
        code = 0 if report['passed'] else 1
    except Exception:
        failure = traceback.format_exc()
        report = {'passed': False, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'failures': [*FAILURES, {'category': 'audit_harness_exception', 'check': 'complete actual audit', 'detail': failure}],
            'checks': sum(CHECKS.values()), 'checks_by_category': dict(CHECKS), 'auditor_script_sha256': sha(Path(__file__)), 'completed_at_utc': datetime.now(timezone.utc).isoformat()}
        code = 2
    report['audit_attempt_number'] = number
    report['prior_audit_attempts'] = prior_reports
    dump_new(ROOT / f'reports/{stem}.json', report)
    write_markdown(report, ROOT / f'reports/{stem}.md')
    dump_new(ROOT / f'reports/post-run-audit-attempt-{number:02d}.json', {**start, 'completed_at_utc': datetime.now(timezone.utc).isoformat(), 'exit_code': code, 'checks': report['checks'], 'failure_count': len(report['failures']), 'report_sha256': sha(ROOT / f'reports/{stem}.json')})
    print(json.dumps({'passed': report['passed'], 'service_calls': 0, 'checks': report['checks'], 'failures': [{'category': f['category'], 'check': f['check']} for f in report['failures']]}, ensure_ascii=False), flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
