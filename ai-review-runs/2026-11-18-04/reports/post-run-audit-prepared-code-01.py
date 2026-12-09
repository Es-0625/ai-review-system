"""Independent saved-artifact audit. Standard library only; no service/search calls.
Prepared without opening NEW holdout. Execute only after explicit parent release.
The response/evidence core is adapted from the prior independent audit; no legacy
normalization or owner projection adapters are included.
An audit pass reconciles bounded references and ledgers, not universal meaning.
"""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fractions import Fraction
from itertools import permutations
from pathlib import Path, PurePosixPath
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
OLD = ROOT.parent / "2026-11-18-03"
ARMS = ("body", "metadata", "improved")
EVIDENCE_STATES = ("correct_target", "wrong_target", "mixed_targets", "unannotated", "not_in_source", "malformed")
POLARITY_STATES = ("matched", "mismatched", "attribute_mismatch", "conflicting_reference", "unavailable", "missing", "invalid")
SCOPE_STATES = ("matched", "mismatched", "conflicting_reference", "unavailable", "missing", "invalid", "not_applicable")
ATTRIBUTE = {"approved": "approval", "not_approved": "approval", "done": "completion", "not_done": "completion"}
SCOPE_FIELDS = ("extent", "quantity", "total", "unit", "part_label", "expression")
CHECKS = Counter()
FAILURES = []
AUDIT_PROGRESS = {}
SELFTEST = ROOT / 'reports/post-run-audit-selftest.py'
BASELINE_TEST_FLOOR = 853
BASELINE_RUN = 'baseline-02'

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
            [(owner, datetime.fromtimestamp(clock, timezone.utc).strftime("%Y-%m"), len(candidates[owner]), usage[arm][owner]["monthly_queries"]) for owner in owners], "sqlite", arm + ": usage rows")
        receipts = set(connection.execute("SELECT owner_id,request_id FROM query_receipts"))
        same(receipts, {(task["actor"], "query-" + task["task_id"]) for task in tasks if paired[task["task_id"]][arm]["execution_ok"]}, "sqlite", arm + ": successful query receipts")
        records = connection.execute("SELECT owner_id,request_id,operation,succeeded,response,receipt,payload_hash FROM requests").fetchall()
        same(len(records), len(docs) * 2 + len(tasks), "sqlite", arm + ": complete setup and query request records")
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


def expected_schedule(documents, tasks):
    schedule = [(arm, operation, operation + '-' + doc['doc_id']) for arm in ARMS for doc in documents for operation in ('ingest', 'process')]
    orders = list(permutations(ARMS))
    schedule.extend((arm, 'search', 'query-' + task['task_id']) for index, task in enumerate(tasks) for arm in orders[index % 6])
    return schedule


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
    expected_request_count = len(expected_schedule(docs, tasks))
    same([row["sequence"] for row in requests], list(range(1, expected_request_count + 1)), "transcripts", name + ": request sequence")
    same([row["sequence"] for row in responses], list(range(1, expected_request_count + 1)), "transcripts", name + ": response sequence")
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
    same(operations, Counter(ingest=len(ARMS) * len(docs), process=len(ARMS) * len(docs), search=len(ARMS) * len(tasks)), "transcripts", name + ": operation counts")
    same([(row['arm'], row['request']['op'], row['request']['request_id']) for row in requests], expected_schedule(docs, tasks),
         'transcripts', name + ': exact setup then task-order cyclic arm schedule')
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
    same(Counter(orders), Counter(tuple(permutations(ARMS))[index % math.factorial(len(ARMS))] for index in range(len(tasks))), "controls", name + ": balanced cyclic permutations")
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
    test(len(setup) == len(ARMS) * len(docs) and all(row["ready_text_metadata_blob_index_match"] is True for row in setup), "setup", name + ": setup assertions")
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
            expected_usage = {"monthly_documents": len(candidates[owner]), "monthly_queries": sum(row["actor"] == owner and row[arm]["execution_ok"] for row in rows),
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
    same(interpretation["all_candidate_explanations"], sum(len(candidates[row['actor']]) for row in rows if row['improved']['execution_ok']), "semantics", "complete successful candidate state distribution")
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
    folders = [path for path in (ROOT / "reports").iterdir() if path.is_dir() and path.name.startswith(("dev-", "holdout-", "regression-"))]
    seal = load(ROOT / 'code-manifest.json')
    selected = (ROOT / seal['regression_run']).resolve()
    test(selected.is_relative_to(ROOT / 'reports'), 'raw_coverage', 'selected regression remains under reports')
    if selected not in [folder.resolve() for folder in folders]:
        folders.append(selected)
    return {p.relative_to(ROOT).as_posix() for folder in folders for p in folder.rglob('*') if p.is_file()}, [folder.name for folder in sorted(folders)]


def audit_test_result(value, stdout, label, baseline_ids=(), minimum=0):
    """Reconcile preserved unittest records, without running any test suite."""
    group = 'test_provenance'
    ids = value.get('successful_tests', [])
    valid_ids = isinstance(ids, list) and all(isinstance(item, str) and item for item in ids)
    test(valid_ids, group, label + ': successful test identifiers are strings')
    ids = ids if valid_ids else []
    executed, passed = value.get('executed'), value.get('passed')
    test(type(executed) is int and type(passed) is int and executed >= minimum and executed == passed,
         group, label + ': dynamic executed/passed count and declared minimum')
    same((len(ids), len(set(ids))), (executed, executed), group, label + ': unique successful test IDs cover every execution')
    test(value.get('success') is True and all(value.get(key) == [] for key in ('failures', 'errors', 'skipped')),
         group, label + ': no failed, errored or skipped tests')
    test(set(baseline_ids).issubset(ids), group, label + ': baseline test IDs preserved', sorted(set(baseline_ids) - set(ids)))
    reported = [int(number) for number in re.findall(r'^Ran (\d+) tests? in ', stdout, re.M)]
    same(reported, [executed], group, label + ': stdout executed count')
    test(re.search(r'^OK\s*$', stdout, re.M) is not None and re.search(r'^(FAILED|ERROR|FAIL):?', stdout, re.M) is None,
         group, label + ': stdout reports successful completion')
    logged = []
    for method, identity in re.findall(r'^(test\S+)\s+\(([^)\r\n]+)\)', stdout, re.M):
        logged.append(identity if identity.endswith('.' + method) else identity + '.' + method)
    same(Counter(logged), Counter(ids), group, label + ': stdout test IDs match structured result exactly')
    return {'executed': executed, 'passed': passed, 'successful_test_ids': ids, 'stdout_test_ids': logged,
            'baseline_preserved': set(baseline_ids).issubset(ids)}


def resolve_review_reference(record, root, code_hashes, *, allow_legacy=True):
    """Resolve one preserved review and verify its identity and full source scope.

    An explicit path is authoritative, including when invalid. Hash-only legacy
    records may resolve exactly one JSON file recursively within reports.
    """
    root = Path(root).resolve()
    boundary = root / 'reports'
    if not boundary.is_dir() or boundary.resolve() != boundary:
        raise ValueError('Review reports directory is missing or resolves outside its declared location')
    digest = record.get('spec_review_sha256')
    if not isinstance(digest, str) or re.fullmatch(r'[0-9a-f]{64}', digest) is None:
        raise ValueError('Review SHA-256 must be an exact lowercase digest')
    if 'spec_review_path' in record:
        relative = record['spec_review_path']
        if not isinstance(relative, str) or not relative or '\\' in relative or ':' in relative:
            raise ValueError('Explicit review path must be a canonical root-relative reports JSON path')
        parsed = PurePosixPath(relative)
        if (parsed.is_absolute() or parsed.as_posix() != relative or '..' in parsed.parts
                or parsed.parts[0] != 'reports' or len(parsed.parts) < 2 or parsed.suffix != '.json'):
            raise ValueError('Explicit review path must be a canonical root-relative reports JSON path')
        path = root / relative
        resolved = path.resolve()
        if not resolved.is_relative_to(boundary) or not path.is_file():
            raise ValueError('Explicit review path is missing or resolves outside reports')
        if sha(path) != digest:
            raise ValueError('Explicit review SHA-256 differs from the selected reference')
    else:
        if not allow_legacy:
            raise ValueError('New test selections require an explicit spec_review_path')
        matches = [path for path in sorted(boundary.rglob('*.json'))
                   if path.is_file() and path.resolve().is_relative_to(boundary) and sha(path) == digest]
        if len(matches) != 1:
            raise ValueError('Legacy review SHA-256 must identify exactly one reports JSON file; matches=' + str(len(matches)))
        path = matches[0]
    try:
        review = load(path)
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError('Selected review is not readable JSON: ' + str(exc)) from exc
    if not isinstance(review, dict) or review.get('passed') is not True or review.get('known_blockers') != []:
        raise ValueError('Selected review must record passed=true and known_blockers=[]')
    if review.get('reviewed_source_sha256') != code_hashes:
        raise ValueError('Selected review must cover the exact full frozen-source hash map')
    return path, review


def audit_selection_record(record, selected, root, code_hashes):
    """Validate byte-exact source selection and independently frozen code links."""
    group = 'test_provenance'
    source = (root / record['source_run']).resolve()
    selected = selected.resolve()
    boundary = (root / 'reports').resolve()
    inside = source.is_relative_to(boundary) and selected.is_relative_to(boundary)
    test(inside and source != selected, group, 'selected and actual test runs are distinct reports directories')
    same(record.get('new_test_executions'), 0, group, 'test selection records zero new executions')
    same(set(record['files']), {'result.json', 'stdout.txt'}, group, 'selection lists exact result and stdout artifacts')
    same(record['reviewed_source_sha256'], code_hashes, group, 'selected tests link exact independently inventoried frozen source hashes')
    review_path, review_mode = None, 'explicit' if 'spec_review_path' in record else 'legacy_unique_hash'
    try:
        reference, _ = resolve_review_reference(record, root, code_hashes)
        review_path = reference.relative_to(root.resolve()).as_posix()
        test(True, group, 'selection resolves one valid preserved review with exact frozen source coverage')
    except (OSError, ValueError) as exc:
        test(False, group, 'selection resolves one valid preserved review with exact frozen source coverage',
             {'mode': review_mode, 'explicit_path': record.get('spec_review_path'), 'error': str(exc)})
    if inside:
        same({p.name for p in source.iterdir() if p.is_file()}, set(record['files']), group, 'actual source test artifact coverage')
        same({p.name for p in selected.iterdir() if p.is_file()} - {'selection.json'}, set(record['files']), group, 'selected test artifact coverage')
        for name, digest in record['files'].items():
            safe = Path(name).name == name and name in {'result.json', 'stdout.txt'}
            test(safe, group, 'selection artifact is a bounded filename: ' + name)
            if safe:
                same(sha(source / name), digest, group, 'source test artifact hash: ' + name)
                same(sha(selected / name), digest, group, 'selected test artifact hash: ' + name)
    return {'source_run': record['source_run'], 'selected_run': selected.relative_to(root.resolve()).as_posix(),
            'selected_files': record['files'], 'new_test_executions': record.get('new_test_executions'),
            'review_path': review_path, 'review_reference_mode': review_mode,
            'review_sha256': record.get('spec_review_sha256'), 'source_files_read_only': True}


def audit_selected_tests(code):
    baseline_path, selected_path = ROOT / 'reports' / BASELINE_RUN, (ROOT / code['new_tests_run']).resolve()
    test(selected_path.is_relative_to((ROOT / 'reports').resolve()), 'test_provenance', 'selected tests remain under reports')
    baseline = load(baseline_path / 'result.json')
    final = load(selected_path / 'result.json')
    baseline_checked = audit_test_result(baseline, (baseline_path / 'stdout.txt').read_text(encoding='utf8'), 'baseline', minimum=BASELINE_TEST_FLOOR)
    final_checked = audit_test_result(final, (selected_path / 'stdout.txt').read_text(encoding='utf8'), 'selected final',
                                      baseline_checked['successful_test_ids'], minimum=baseline_checked['executed'])
    selection = load(selected_path / 'selection.json')
    code_hashes = {name: sha(ROOT / name) for name in protected_paths()}
    selected = audit_selection_record(selection, selected_path, ROOT, code_hashes)
    matching_reviews = [selected['review_path']] if selected['review_path'] is not None else []
    chronology = [baseline['finished_at_utc'], final['finished_at_utc'], selection['selected_at_utc'], code['sealed_at_utc']]
    dates = [datetime.fromisoformat(value.replace('Z', '+00:00')) for value in chronology]
    test(all(first < last for first, last in zip(dates, dates[1:])), 'test_provenance', 'baseline/final/selection/code-seal chronology', chronology)
    return {'baseline_run': baseline_path.relative_to(ROOT).as_posix(),
            'baseline_selection': 'Explicit BASELINE_RUN; never discover or choose a run by pass status.',
            'baseline': baseline_checked, 'selected_final': final_checked, 'selection': selected,
            'matching_review_files': matching_reviews,
            'baseline_result_sha256': sha(baseline_path / 'result.json'), 'baseline_stdout_sha256': sha(baseline_path / 'stdout.txt'),
            'selection_sha256': sha(selected_path / 'selection.json'), 'chronology': chronology,
            'scope': 'Preserved test executions and byte-exact selection provenance, not a new test execution or a guarantee of semantic accuracy.'}


def saved_file_snapshot():
    """Hash all NEW saved artifacts except the auditor's own append-only output."""
    rows = []
    for path in sorted(ROOT.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative.startswith('reports/post-run-audit-') or relative == 'POST-RUN-AUDIT.md':
            continue
        rows.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': sha(path)})
    return {'files': rows, 'file_count': len(rows), 'total_bytes': sum(row['bytes'] for row in rows)}


def gold_coverage(details):
    """Exhaustive task partition; lack of emitted evidence cannot pass."""
    buckets = {name: [] for name in ('correct_used', 'wrong_only', 'unverified_only', 'no_evidence', 'explanation_unavailable')}
    eligible = [row for row in details if row.get('status') == 'applicable' and row.get('gold_reference_evidence_available')]
    for row in eligible:
        used = [item for item in row['used_evidence'] if item['is_gold_document']]
        states = {item['status'] for item in used}
        if 'correct_target' in states:
            bucket = 'correct_used'
        elif states.intersection({'wrong_target', 'mixed_targets'}):
            bucket = 'wrong_only'
        elif used:
            bucket = 'unverified_only'
        elif row.get('gold_explanation_unavailable'):
            bucket = 'explanation_unavailable'
        else:
            bucket = 'no_evidence'
        buckets[bucket].append(row['task_id'])
    return {'reference_tasks': len(eligible), 'partition_counts': {key: len(ids) for key, ids in buckets.items()},
            'partition_ids': buckets, 'correct_used_rate': len(buckets['correct_used']) / len(eligible) if eligible else None,
            'meaning': 'Task-level same-business/source evidence use; state, scope and fit correctness remain separate. Wrong-only means no correct-target evidence; unresolved evidence may also be present.'}


def prohibited_imports(source):
    tree = ast.parse(source)
    names = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    names += [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
    return sorted({name for name in names if name and name.split('.')[0] not in sys.stdlib_module_names})


def state_reference_recall(tasks, focus_rows, catalog, details):
    """Reference denominator fixed by authored labels, independent of emissions."""
    focus = {row['task_id']: row for row in focus_rows}
    audited = {row['task_id']: row for row in details}
    rows = []
    for task in tasks:
        form = task.get('question_form', 'other')
        if form == 'other':
            continue
        action = 'approval' if form.startswith('approval_') else 'completion'
        business = focus[task['task_id']]['business_id']
        references = {entry['evidence_id'] for entry in catalog['entries'] if entry['doc_id'] in task['accepted_document_ids'] and entry['business_id'] == business and entry['action'] == action}
        if not references:
            continue
        used, states, scopes, fits = set(), set(), set(), set()
        detail = audited.get(task['task_id'], {})
        for item in detail.get('used_evidence', []):
            if not item['is_gold_document'] or item['status'] != 'correct_target':
                continue
            matched = set(item['matched_evidence_ids']) & references
            if action == 'completion':
                matched &= set(item['claim_scope_check']['reference_ids']) if item['claim_scope_check']['status'] == 'matched' else set()
                scopes |= matched
            used |= matched
            if item['polarity']['status'] == 'matched':
                states |= matched
            if item['requirement_check']['status'] == 'matched':
                fits |= matched
        rows.append({'task_id': task['task_id'], 'action': action, 'reference_ids': sorted(references),
            'recalled_reference_ids': sorted(used), 'missing_reference_ids': sorted(references - used),
            'state_verified_ids': sorted(states), 'scope_verified_ids': sorted(scopes), 'fit_verified_ids': sorted(fits),
            'all_references_recalled': references == used})
    reference_count = sum(len(row['reference_ids']) for row in rows)
    recalled_count = sum(len(row['recalled_reference_ids']) for row in rows)
    return {'reference_tasks': len(rows), 'reference_claims': reference_count, 'recalled_claims': recalled_count,
            'missing_claims': reference_count - recalled_count,
            'claim_recall': recalled_count / reference_count if reference_count else None,
            'tasks_with_any_recalled': sum(bool(row['recalled_reference_ids']) for row in rows),
            'tasks_with_all_recalled': sum(row['all_references_recalled'] for row in rows),
            'state_verified_claims': sum(len(row['state_verified_ids']) for row in rows),
            'scope_verified_claims': sum(len(row['scope_verified_ids']) for row in rows),
            'fit_verified_claims': sum(len(row['fit_verified_ids']) for row in rows), 'details': rows,
            'scope': 'All independently labelled state questions with same-business/action references inside accepted documents, including no emitted evidence. Completion reference identity also requires independently matching explicit scope. Counts are task/reference pairs, not universal annotation completeness.'}


def audit_gold_matrix(tasks, documents, review):
    by_task = {task['task_id']: task for task in tasks}
    expected = {(task['task_id'], doc['doc_id']) for task in tasks for doc in documents if doc['owner'] == task['actor']}
    judgments = review['candidate_judgments']
    pairs = [(row['task_id'], row['doc_id']) for row in judgments]
    same((len(tasks), len(documents), len(expected)), (72, 36, 864), 'gold_qa', '72 tasks x 12 same-owner candidates')
    same(Counter(pairs), Counter({pair: 1 for pair in expected}), 'gold_qa', 'exactly one judgment for every same-owner task/candidate pair')
    for row in judgments:
        ident = row['task_id'] + '/' + row['doc_id']
        test(type(row['accepted']) is bool, 'gold_qa', ident + ': accepted is boolean')
        test(isinstance(row.get('rationale'), str) and bool(row['rationale'].strip()), 'gold_qa', ident + ': nonempty independent rationale')
        if row['task_id'] in by_task:
            same(row['accepted'], row['doc_id'] in by_task[row['task_id']]['accepted_document_ids'], 'gold_qa', ident + ': reviewed gold agrees with independent decision')
    task_reviews = review['task_reviews']
    same(Counter(row['task_id'] for row in task_reviews), Counter({key: 1 for key in by_task}), 'gold_qa', 'one independent review per task')
    same((review['passed'], review['reviewed_tasks'], review['errors']), (True, len(tasks), []), 'gold_qa', 'QA recorded pass for all tasks without errors')
    return {'tasks': len(tasks), 'candidate_decisions': len(judgments), 'distinct_candidate_pairs': len(set(pairs)),
            'task_reviews': len(task_reviews), 'accepted_decisions': sum(row['accepted'] is True for row in judgments),
            'limits': 'Coverage and recorded judgments are independently reconciled; author rationale is not a second human adjudication.'}


def nested_changes(before, after, path=''):
    if isinstance(before, dict) and isinstance(after, dict):
        result = []
        for key in sorted(before.keys() | after.keys()):
            pointer = path + '/' + str(key).replace('~', '~0').replace('/', '~1')
            if key not in before or key not in after:
                result.append({'path': pointer, 'before_present': key in before, 'after_present': key in after,
                               'before': before.get(key), 'after': after.get(key)})
            else:
                result.extend(nested_changes(before[key], after[key], pointer))
        return result
    if isinstance(before, list) and isinstance(after, list):
        result = []
        for index in range(max(len(before), len(after))):
            pointer = path + '/' + str(index)
            if index >= min(len(before), len(after)):
                result.append({'path': pointer, 'before_present': index < len(before), 'after_present': index < len(after),
                               'before': before[index] if index < len(before) else None,
                               'after': after[index] if index < len(after) else None})
            else:
                result.extend(nested_changes(before[index], after[index], pointer))
        return result
    return [] if before == after and type(before) is type(after) else [{'path': path, 'before_present': True, 'after_present': True, 'before': before, 'after': after}]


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


def protected_paths(root=None):
    root = ROOT if root is None else Path(root)
    return {path.relative_to(root).as_posix() for path in (root / 'service/doc_service').rglob('*.py')} | {path.relative_to(root).as_posix() for path in (root / 'tests').glob('*.py')} | {
        'metrics.py', 'run_comparison.py', 'evidence_validation.py', 'scope_validation.py', 'PLAN.md', 'EVIDENCE-CONTRACT.md', 'AUTHORING-CONTRACT.md', 'build_holdout.py', 'seal_inputs.py', 'run_search_tests.py', 'preflight_inputs.py',
        'post_run_audit.py', 'select_test_evidence.py', 'verify_change_boundaries.py', 'reports/post-run-audit-selftest.py'}


def import_integrity():
    blocked = prohibited_imports(Path(__file__).read_text(encoding='utf8'))
    same(blocked, [], 'audit_independence', 'all auditor imports are standard library')
    forbidden = {'metrics', 'run_comparison', 'evidence_validation', 'scope_validation', 'build_holdout', 'seal_inputs', 'preflight_inputs', 'record_results', 'analyze_saved_results', 'select_test_evidence', 'run_search_tests', 'bootstrap'}
    loaded = sorted(name for name in sys.modules if name.split('.')[0] in forbidden or name.startswith('doc_service'))
    same(loaded, [], 'audit_independence', 'no service, evaluator, builder or scorer modules loaded')
    test(sys.dont_write_bytecode, 'audit_independence', 'bytecode writing disabled')
    return {'standard_library_only': not blocked, 'prohibited_modules_loaded': loaded, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0,
            'sqlite_access': 'mode=ro&immutable=1 and PRAGMA query_only=ON'}


def audit_blind_queries(blind, source_tasks):
    """Check the saved QA view without accepting labels or fixed family blocks."""
    fields = ('task_id', 'actor', 'query')
    valid_wrapper = isinstance(blind, dict) and set(blind) == {'rows'} and isinstance(blind.get('rows'), list)
    test(valid_wrapper, 'gold_qa_blind', 'blind query wrapper contains only rows')
    rows = blind['rows'] if valid_wrapper else []
    test(all(isinstance(row, dict) and set(row) == set(fields) for row in rows), 'gold_qa_blind',
         'every blind query exposes exactly task_id, actor and query; kind, family and gold are hidden')
    expected = [{key: row[key] for key in fields} for row in source_tasks]
    same(rows, expected, 'gold_qa_blind', 'blind query order and source identity/actor/query projection are exact')
    ids = [row.get('task_id') for row in rows if isinstance(row, dict)]
    same(Counter(ids), Counter(row['task_id'] for row in source_tasks), 'gold_qa_blind',
         'blind rows cover every original query exactly once')
    return {'rows': len(rows), 'visible_fields': list(fields),
            'scope': 'Saved projection and coverage verified; author/QA access separation is a recorded workflow claim, not OS isolation.'}


def audit_qa_provenance(directory, source_tasks, source_documents):
    """Reconcile the preserved blind first pass separately from adjudicated gold."""
    manifest = load(directory / 'qa-blind-manifest.json')
    first_pass = load(directory / 'qa-independent-decisions.json')
    fields = ['task_id', 'actor', 'query']
    expected_raw = {name: sha(directory / name) for name in ('documents-raw.json', 'metadata-raw.json',
        'queries-raw.json', 'evidence-catalog-raw.json', 'task-focus-raw.json')}
    blind_hash = sha(directory / 'queries-blind.json')
    same(manifest.get('visible_fields'), fields, 'gold_qa_blind', 'blind manifest exposes only the permitted three query fields')
    same(first_pass.get('permitted_query_fields'), fields, 'gold_qa_blind', 'first pass records the same three-field query boundary')
    for label, record in (('manifest', manifest), ('first pass', first_pass)):
        same(record.get('raw_files'), expected_raw, 'gold_qa_blind', label + ': exact preserved original source hash map')
        same(record.get('blind_sha256'), blind_hash, 'gold_qa_blind', label + ': exact blind query bytes')
    times = [datetime.fromisoformat(record[key].replace('Z', '+00:00')) for record, key in
             ((manifest, 'created_utc'), (first_pass, 'saved_utc'))]
    test(times[0] < times[1], 'gold_qa_blind', 'blind manifest precedes saved independent first-pass decisions')
    source_by_id = {row['task_id']: row for row in source_tasks}
    reviews = first_pass['task_reviews']
    same(Counter(row['task_id'] for row in reviews), Counter(source_by_id.keys()), 'gold_qa_blind',
         'first-pass task judgments cover each source query exactly once')
    for row in reviews:
        if row['task_id'] in source_by_id:
            same({key: row.get(key) for key in fields}, {key: source_by_id[row['task_id']][key] for key in fields},
                 'gold_qa_blind', row['task_id'] + ': first-pass query identity is unchanged')
    # Only the first pass's own accepted IDs are reconciled here. Differences
    # from authored labels are not failures; final adjudication is checked later.
    matrix = audit_gold_matrix(reviews, source_documents, {
        **first_pass,
        'reviewed_tasks': first_pass.get('reviewed_tasks', len(reviews)),
        'passed': first_pass.get('errors') == [],
    })
    return {**matrix, 'blind_manifest_sha256': sha(directory / 'qa-blind-manifest.json'),
            'first_pass_sha256': sha(directory / 'qa-independent-decisions.json'), 'blind_sha256': blind_hash,
            'visible_fields': fields, 'manifest_created_utc': manifest['created_utc'], 'decisions_saved_utc': first_pass['saved_utc'],
            'limits': 'Saved first-pass hash links, chronology and complete same-owner judgments are verified. Unrecorded access and rationale truth are not proven.'}


def audit_materialization(tasks, documents):
    directory = ROOT / 'holdout/authoring'
    packages = {name: load(directory / name) for name in ('documents-raw.json', 'metadata-raw.json', 'queries-raw.json', 'queries-reviewed.json',
        'evidence-catalog-raw.json', 'evidence-catalog-reviewed.json', 'task-focus-raw.json', 'task-focus-reviewed.json', 'gold-review.json')}
    source, metadata, review = packages['documents-raw.json']['documents'], packages['metadata-raw.json']['rows'], packages['gold-review.json']
    blind = audit_blind_queries(load(directory / 'queries-blind.json'), packages['queries-raw.json']['rows'])
    first_pass = audit_qa_provenance(directory, packages['queries-raw.json']['rows'], source)
    same(packages['documents-raw.json']['fictional'], True, 'materialization', 'source wrapper explicitly fictional')
    same(packages['queries-reviewed.json']['rows'], tasks, 'materialization', 'reviewed query rows copied unchanged to runtime tasks')
    same(packages['evidence-catalog-reviewed.json'], load(ROOT / 'holdout/annotations/evidence-catalog.json'), 'materialization', 'reviewed evidence catalog copied unchanged')
    same(packages['task-focus-reviewed.json']['rows'], load(ROOT / 'holdout/annotations/task-focus.json')['rows'], 'materialization', 'reviewed focus rows copied unchanged')
    same([{key: row[key] for key in ('doc_id', 'version', 'recorded_ai_response')} for row in metadata], load(ROOT / 'holdout/bundle/assets/metadata.json'), 'materialization', 'metadata fields copied unchanged')
    raw_expected = {'documents-raw.json', 'metadata-raw.json', 'queries-raw.json', 'evidence-catalog-raw.json', 'task-focus-raw.json'}
    reviewed_expected = {'queries-reviewed.json', 'evidence-catalog-reviewed.json', 'task-focus-reviewed.json'}
    for field, expected in (('raw_files', raw_expected), ('reviewed_files', reviewed_expected)):
        values = review[field]
        same(set(values), expected, 'gold_qa', field + ': exact original/reviewed filename coverage')
        for name in expected:
            same(values.get(name), sha(directory / name), 'gold_qa', field + ': preserved bytes ' + name)
    matrix = audit_gold_matrix(tasks, source, review)
    changes = {kind: nested_changes(packages[kind + '-raw.json'], packages[kind + '-reviewed.json']) for kind in ('queries', 'evidence-catalog', 'task-focus')}
    sources = {row['doc_id']: row for row in source}
    same(len(sources), 36, 'materialization', '36 unique original document identifiers')
    same(set(sources), {row['doc_id'] for row in documents}, 'materialization', 'exact source/runtime document coverage')
    same(Counter(row['owner'] for row in source), Counter({owner: 12 for owner in {row['owner'] for row in documents}}), 'materialization', 'contract owner distribution preserved without hardcoded identifiers')
    pdfs = []
    for doc in documents:
        original = sources[doc['doc_id']]
        same((doc['owner'], doc['family_id'], doc['version']), (original['owner'], original['family_id'], 1), 'materialization', doc['doc_id'] + ': source owner/family/version retained')
        test('가상' in original['text'] and original['doc_id'] not in original['text'] and original['owner'] not in original['text'], 'materialization', doc['doc_id'] + ': fictional marker and no internal identifiers')
        wrapped = '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in original['text'].splitlines())
        expected = '\n'.join(line for line in wrapped.splitlines() if line.strip())
        same(expected, doc['expected_text'], 'materialization', doc['doc_id'] + ': exact documented wrapping')
        pdf = ROOT / 'holdout/bundle' / doc['path']
        same(sha(pdf), doc['sha256'], 'materialization', doc['doc_id'] + ': original PDF hash')
        pages, extracted = pdf_text(pdf.read_bytes())
        same((pages, extracted), (1, expected), 'materialization', doc['doc_id'] + ': independent bounded PDF decoding')
        same(input_tokens(original['text']), input_tokens(extracted), 'materialization', doc['doc_id'] + ': source token order preserved')
        pdfs.append({'doc_id': doc['doc_id'], 'pages': pages, 'sha256': sha(pdf), 'text_exact': extracted == expected})
    test(all(row.get('grounding') for row in metadata), 'materialization', 'all raw metadata has an authored grounding record')
    annotation_integrity(tasks, source, packages['evidence-catalog-reviewed.json'], packages['task-focus-reviewed.json']['rows'])
    return {'source_documents': len(source), 'metadata_rows': len(metadata), 'gold_review': matrix,
            'blind_queries': blind, 'independent_first_pass': first_pass,
            'review_changes': changes, 'review_change_counts': {key: len(value) for key, value in changes.items()}, 'pdfs': pdfs,
            'frozen_preflight_sha256': sha(ROOT / 'preflight_inputs.py'),
            'limits': 'Current authoring wrappers and source/runtime copies checked without importing preflight. Every raw/reviewed field difference is reported. Metadata natural-language quality and QA rationale correctness are not automatically certified.'}


def audit_development(code):
    run_name = Path(code['development_run']).name
    result, tasks, documents = audit_trial(run_name, 'dev')
    final = {row['task_id']: row for row in lines(ROOT / 'reports' / run_name / 'paired-results.jsonl')}
    old = {row['task_id']: row for row in lines(OLD / 'reports/holdout-01/paired-results.jsonl')}
    same(set(final), set(old), 'development', 'old holdout and new development task identifiers identical')
    for task_id, row in final.items():
        for arm in ('body', 'metadata'):
            same(row[arm]['response'], old[task_id][arm]['response'], 'development', task_id + '/' + arm + ': baseline responses preserved exactly')
    original_files = {path.relative_to(OLD / 'holdout/bundle').as_posix(): sha(path) for path in (OLD / 'holdout/bundle').rglob('*') if path.is_file()}
    copied_files = {path.relative_to(ROOT / 'dev/bundle').as_posix(): sha(path) for path in (ROOT / 'dev/bundle').rglob('*') if path.is_file()}
    same(original_files, copied_files, 'development', 'all old holdout bundle bytes retained as development inputs')
    original_annotations = {path.relative_to(OLD / 'holdout/annotations').as_posix(): sha(path) for path in (OLD / 'holdout/annotations').rglob('*') if path.is_file()}
    preserved_annotations = {path.relative_to(ROOT / 'dev/annotations-original').as_posix(): sha(path) for path in (ROOT / 'dev/annotations-original').rglob('*') if path.is_file()}
    same(original_annotations, preserved_annotations, 'development', 'old annotations separately preserved unchanged')
    active_annotations = {path.relative_to(ROOT / 'dev/annotations').as_posix(): sha(path) for path in (ROOT / 'dev/annotations').rglob('*') if path.is_file()}
    same(original_annotations, active_annotations, 'development', 'promoted development annotations remain byte-exact with old holdout')
    result['original_bundle_files'] = len(original_files)
    result['original_annotation_files'] = len(original_annotations)
    result['gold_evidence_coverage'] = gold_coverage(result['evidence_diagnostics']['details'])
    result['state_reference_recall'] = state_reference_recall(tasks, load(ROOT / 'dev/annotations/task-focus.json')['rows'], load(ROOT / 'dev/annotations/evidence-catalog.json'), result['evidence_diagnostics']['details'])
    return result


def integrity_snapshot():
    raw_paths, folders = raw_coverage()
    prior_paths = {path.relative_to(MAIN).as_posix() for path in (MAIN / 'ai-review-runs').rglob('*') if path.is_file() and not path.is_relative_to(ROOT)}
    inputs = file_set(ROOT / 'holdout/authoring') | file_set(ROOT / 'holdout/bundle') | file_set(ROOT / 'holdout/annotations')
    values = {'code': ledger(ROOT / 'code-manifest.json', protected_paths()), 'holdout': ledger(ROOT / 'holdout-manifest.json', inputs),
        'raw_outputs': ledger(ROOT / 'reports/raw-output-manifest.json', raw_paths),
        'prior_artifacts': ledger(ROOT / 'reports/prior-artifact-ledger.json', prior_paths, base=MAIN, group='prior_artifacts')}
    return values, folders


def execute_audit(attempt, preparation):
    started = datetime.now(timezone.utc).isoformat()
    independence = import_integrity()
    before, raw_folders = integrity_snapshot()
    AUDIT_PROGRESS.update(independence=independence, integrity_before=before, raw_output_directories=raw_folders)
    code, inputs, raw = (load(ROOT / name) for name in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json'))
    same(before['prior_artifacts']['files'], load(ROOT / 'reports/bootstrap.json')['prior_files'], 'prior_artifacts', 'full original count equals bootstrap inventory')
    review = load(ROOT / 'reports/code-final-review.json')
    same(set(review['reviewed_source_sha256']), protected_paths(), 'code_review', 'review covers exact protected paths')
    same(review['reviewed_source_sha256'], {name: sha(ROOT / name) for name in protected_paths()}, 'code_review', 'review hashes equal frozen sources')
    test(review['passed'] is True and not review['known_blockers'], 'code_review', 'independent code review passed without blockers')
    same(code['code_review_sha256'], sha(ROOT / 'reports/code-final-review.json'), 'code_review', 'seal links final review')
    test_provenance = audit_selected_tests(code)
    AUDIT_PROGRESS['test_provenance'] = test_provenance
    same(load(ROOT / code['regression_run'] / 'result.json')['passed'], 61, 'code_review', '61 service regressions passed')
    opened, claim = load(ROOT / 'reports/holdout-first-open.json'), load(ROOT / 'reports/holdout-attempt.json')
    same(inputs['code_manifest_sha256'], sha(ROOT / 'code-manifest.json'), 'chronology', 'input seal links code seal')
    same(opened['code_manifest_sha256'], sha(ROOT / 'code-manifest.json'), 'chronology', 'first-open links code seal')
    test(code['root_read_holdout_contents_before_seal'] is False and opened['implementation_author_read_holdout_contents_before_code_seal'] is False, 'chronology', 'recorded pre-freeze abstention')
    run_inputs = load(ROOT / 'reports/holdout-01/run-input-manifest.json')
    summary = load(ROOT / 'reports/holdout-01/summary.json')
    auditor_open = load(ROOT / 'reports/post-run-audit-first-open.json')
    chronology = [('code_seal', code['sealed_at_utc']), ('root_first_open', opened['opened_at_utc']), ('input_seal', inputs['sealed_at_utc']),
        ('attempt_claimed', claim['claimed_at_utc']), ('run_inputs_recorded', run_inputs['created_before_search_utc']),
        ('run_finished', summary['executed_at_utc']), ('raw_outputs_sealed', raw['sealed_at_utc']), ('auditor_first_open', auditor_open['opened_at_utc'])]
    dates = [datetime.fromisoformat(value.replace('Z', '+00:00')) for _, value in chronology]
    test(all(a < b for a, b in zip(dates, dates[1:])), 'chronology', 'strict code/open/input/claim/run/output/auditor chronology', chronology)
    test(datetime.fromisoformat(preparation['prepared_at_utc']) < dates[3], 'chronology', 'auditor prepared before evaluation claim')
    same(claim['output'], 'reports/holdout-01', 'chronology', 'one held-out output claimed')
    heldout_runs = sorted(path.parent.relative_to(ROOT).as_posix() for path in (ROOT / 'reports').rglob('run-input-manifest.json') if load(path).get('dataset') == 'holdout')
    same(heldout_runs, ['reports/holdout-01'], 'chronology', 'exactly one stored held-out trial')
    same(auditor_open['manifest_sha256'], {name: sha(ROOT / name) for name in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json')}, 'audit_independence', 'auditor first-open binds frozen ledgers')
    if attempt == 1:
        same(preparation['auditor_script_sha256'], sha(Path(__file__)), 'audit_independence', 'first audit code equals blind preparation')
    same(preparation['selftest_sha256'], sha(SELFTEST), 'audit_independence', 'synthetic criteria preserved')
    selftest_sources = {'reports/post-run-audit-selftest.py', 'tests/test_audit_review_reference.py', 'tests/test_audit_baseline_selection.py'}
    same(preparation.get('selftest_sources_sha256'), {name: sha(ROOT / name) for name in selftest_sources},
         'audit_independence', 'inherited, review-reference and baseline-boundary synthetic suites preserved')
    test(preparation['passed'] is True and preparation['holdout_content_read'] is False, 'audit_independence', 'preparation passed without holdout access')
    print('Ledgers and chronology checked; reconstructing stored response/evidence records.', flush=True)
    heldout, tasks, documents = audit_trial()
    heldout['gold_evidence_coverage'] = gold_coverage(heldout['evidence_diagnostics']['details'])
    heldout['state_reference_recall'] = state_reference_recall(tasks, load(ROOT / 'holdout/annotations/task-focus.json')['rows'], load(ROOT / 'holdout/annotations/evidence-catalog.json'), heldout['evidence_diagnostics']['details'])
    AUDIT_PROGRESS['holdout'] = heldout
    materialization = audit_materialization(tasks, documents)
    AUDIT_PROGRESS['materialization'] = materialization
    development = audit_development(code)
    AUDIT_PROGRESS['development'] = development
    after, after_folders = integrity_snapshot()
    same(before, after, 'audit_independence', 'frozen code/input/raw/original artifacts unchanged throughout audit')
    same(raw_folders, after_folders, 'audit_independence', 'raw directory coverage unchanged')
    same(independence, import_integrity(), 'audit_independence', 'no prohibited imports added')
    return {'passed': not FAILURES, 'checks': sum(CHECKS.values()), 'checks_by_category': dict(CHECKS), 'failures': list(FAILURES),
        'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'auditor_script_sha256': sha(Path(__file__)),
        'started_at_utc': started, 'completed_at_utc': datetime.now(timezone.utc).isoformat(), 'independence': independence,
        'integrity_before': before, 'integrity_after': after, 'timeline': [{'event': event, 'utc': value} for event, value in chronology],
        'raw_output_directories': raw_folders, 'heldout_run_directories': heldout_runs,
        'counts': {'prior_files': before['prior_artifacts']['files'], 'protected_code_files': before['code']['files'], 'input_files': before['holdout']['files'],
            'raw_output_files': before['raw_outputs']['files'], 'requests': heldout['requests'], 'responses': heldout['responses'],
            'search_requests': heldout['search_requests'], 'paired_queries': len(tasks), 'documents': len(documents)},
        'holdout': heldout, 'development': development, 'materialization': materialization, 'test_provenance': test_provenance, 'limits': LIMITS}


LIMITS = [
    'Audit pass means stored records, bounded annotation checks and independent calculations agree; it does not mean search or semantic accuracy is perfect.',
    'Source/business/action, observed state, completion scope, requirement fit, target selection and retrieval are separate axes. Missing, conflicting, unavailable and zero evidence never count as semantic success.',
    'Reference recall covers authored labelled-state task/reference pairs. It does not certify reference completeness, unrestricted natural language, chronology or arithmetic entailment.',
    'Pre-freeze abstention, role separation and single execution are established by preserved records, not OS isolation or proof against unrecorded external activity.',
    'PDF decoding supports only the generated one-font Identity-H/ToUnicode/TJ subset; it is not a general renderer.',
    'No service/evaluator/scoring imports, network calls or search reruns. SQLite opens read-only with immutable mode and query_only.']


def write_markdown(report, path):
    output = ['# 저장 결과 독립 감사', '', '**감사 ' + ('통과' if report['passed'] else '실패') + '** — 저장 자료와 독립 계산의 대조 결과다. 의미 정확성을 보증하지 않는다.',
              '', '서비스·검색·점수 함수 호출: 각각 0회.', '']
    if 'holdout' in report and 'materialization' in report and 'counts' in report:
        heldout, metrics = report['holdout'], report['holdout']['recomputed']
        output += ['| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | 실행 실패 |', '| --- | ---: | ---: | ---: | ---: | ---: |']
        for arm in ARMS:
            value = metrics['arms'][arm]
            output.append(f"| {arm} | {value['hit1_correct']}/{metrics['answerable_total']} | {value['hit3_correct']}/{metrics['answerable_total']} | {value['mrr']:.6f} | {value['false_positive']}/{metrics['unanswerable_total']} | {value['execution_failures']} |")
        output += ['', '정답 근거가 있는 질문의 누락을 포함한 분류:', '', '```json', json.dumps(heldout['gold_evidence_coverage'], ensure_ascii=False, indent=2), '```', '',
            '독립 상태 질문 라벨로 고정한 참조 분모:', '', '```json', json.dumps({key: value for key, value in heldout['state_reference_recall'].items() if key != 'details'}, ensure_ascii=False, indent=2), '```', '',
            '| 검사 축 | 독립 집계 |', '| --- | --- |']
        for key in ('focus_status_counts', 'used_evidence_counts', 'polarity_counts', 'requested_scope_status_counts', 'scope_counts', 'requirement_fit_counts', 'requirement_summary_counts', 'state_alias_counts'):
            output.append('| ' + key + ' | `' + json.dumps(heldout['evidence_diagnostics'][key], ensure_ascii=False) + '` |')
        output += ['', f"원요청 {heldout['requests']}개(검색 {heldout['search_requests']}개), 원응답 {heldout['responses']}개, 정답 검토 {report['materialization']['gold_review']['candidate_decisions']}개 판단을 대조했다.",
            f"이전 원본 {report['counts']['prior_files']}개·보호 코드 {report['counts']['protected_code_files']}개·새 입력 {report['counts']['input_files']}개·원출력 {report['counts']['raw_output_files']}개의 경로·해시·바이트를 검사 전후 확인했다.", '']
    if report.get('test_provenance'):
        provenance = report['test_provenance']
        output += [f"명시 기준 실행 {provenance['baseline_run']}의 기존 시험 {provenance['baseline']['executed']}개와 선택한 최종 시험 {provenance['selected_final']['executed']}개의 ID·원본 로그·선택본 해시·코드 검토 연결을 대조했다. 시험을 새로 실행하지 않았다.", '']
    if report.get('saved_file_snapshot'):
        snapshot = report['saved_file_snapshot']
        output += [f"실제 감사 전후 별도 저장 파일 스냅샷: {snapshot['before_count']}개 → {snapshot['after_count']}개, 동일 여부 {snapshot['unchanged']}. 감사 자체 산출물은 이 분모에서 제외했다.", '']
    if report['failures']:
        output += ['감사 실패 항목:', ''] + ['- ' + item['category'] + ': ' + item['check'] for item in report['failures']] + ['']
    output += ['한계:', ''] + ['- ' + limit for limit in report.get('limits', LIMITS)] + ['', '세부 계산·원문 대응·실패 이력은 같은 이름의 JSON에 보존했다.', '']
    with path.open('x', encoding='utf8') as stream:
        stream.write('\n'.join(output))


def prepare():
    import importlib.util
    import io
    import unittest
    if (ROOT / 'reports/post-run-audit-first-open.json').exists():
        raise RuntimeError('Post-access work cannot be relabelled blind preparation')
    independence = import_integrity()
    critical = {'response_metrics', 'aggregate', 'scope_relation', 'reference_scope', 'reference_fit', 'reference_summary', 'request_scope_status',
        'scope_valid', 'scope_key', 'request_key', 'channel_occurrences', 'all_observation_fields', 'clauses_used', 'evidence_diagnostics',
        'independent_polarity', 'alias_outcome', 'semantic_diagnostics', 'gold_coverage', 'state_reference_recall'}
    def definitions(path):
        tree = ast.parse(path.read_text(encoding='utf8'))
        return {node.name: ast.dump(node, include_attributes=False) for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in critical}
    original_criteria, prepared_criteria = definitions(OLD / 'post_run_audit.py'), definitions(Path(__file__))
    same(set(original_criteria), critical, 'preparation', 'all inherited independent inference and metric criteria identified')
    same(original_criteria, prepared_criteria, 'preparation', 'independent inference and metric criteria unchanged from prior auditor')
    suite_paths = [SELFTEST, ROOT / 'tests/test_audit_review_reference.py', ROOT / 'tests/test_audit_baseline_selection.py']
    suites, suite_counts = [], {}
    for index, suite_path in enumerate(suite_paths):
        spec = importlib.util.spec_from_file_location('audit_synthetic_tests_' + str(index), suite_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite = unittest.defaultTestLoader.loadTestsFromModule(module)
        suites.append(suite)
        suite_counts[suite_path.relative_to(ROOT).as_posix()] = suite.countTestCases()
    output = io.StringIO()
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(unittest.TestSuite(suites))
    existing = sorted((ROOT / 'reports').glob('post-run-audit-preparation-[0-9][0-9].json'))
    revision = len(existing) + 1
    report = {'passed': result.wasSuccessful() and not FAILURES, 'prepared_at_utc': datetime.now(timezone.utc).isoformat(),
        'revision': revision, 'auditor_script_sha256': sha(Path(__file__)), 'selftest_sha256': sha(SELFTEST),
        'selftest_sources_sha256': {path.relative_to(ROOT).as_posix(): sha(path) for path in suite_paths},
        'selftests_by_suite': suite_counts, 'selftests_executed': result.testsRun, 'selftest_log': output.getvalue(), 'holdout_content_read': False,
        'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'independence': independence,
        'prior_preparations': [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)} for path in existing],
        'preparation_checks': dict(CHECKS), 'preparation_failures': list(FAILURES),
        'core_criteria_unchanged': original_criteria == prepared_criteria,
        'core_criteria_sha256': hashlib.sha256(json.dumps(prepared_criteria, sort_keys=True).encode('utf8')).hexdigest(),
        'core_provenance': {'source': '../2026-11-18-03/post_run_audit.py', 'sha256': sha(OLD / 'post_run_audit.py'),
                            'reuse': 'Independent saved-response, source/reference and generated-PDF core; no OLD normalization/projection adapters.'}}
    target = ROOT / f'reports/post-run-audit-preparation-{revision:02d}.json'
    dump_new(target, report)
    with (ROOT / f'reports/post-run-audit-prepared-code-{revision:02d}.py').open('xb') as stream:
        stream.write(Path(__file__).read_bytes())
    print(json.dumps({key: report[key] for key in ('passed', 'revision', 'selftests_executed', 'holdout_content_read', 'auditor_script_sha256')}), flush=True)
    return 0 if report['passed'] else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--execute', action='store_true')
    parser.add_argument('--released', action='store_true', help='Explicit parent release after raw-output seal')
    parser.add_argument('--attempt', type=int, default=1, help='Must be 1: the actual saved-artifact audit is once-only')
    args = parser.parse_args(argv)
    if args.execute and not args.released:
        parser.error('Explicit --released is required before any NEW holdout content access')
    if args.attempt != 1:
        parser.error('The actual saved-artifact audit is once-only; attempt must equal 1')
    if args.prepare:
        return prepare()
    number = args.attempt
    stem = f'post-run-audit-{number:02d}'
    report_path = ROOT / f'reports/{stem}.json'
    start_path = ROOT / f'reports/{stem}-start.json'
    if any(path.exists() for path in (report_path, start_path, ROOT / f'reports/{stem}.md', ROOT / f'reports/{stem}-code.py')):
        parser.error('Attempt artifacts already exist and must be preserved')
    for name in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json'):
        if not (ROOT / name).is_file():
            parser.error('Required seal missing: ' + name)
    preparations = sorted((ROOT / 'reports').glob('post-run-audit-preparation-[0-9][0-9].json'))
    if not preparations:
        parser.error('Blind synthetic preparation is required')
    preparation_path = preparations[-1]
    preparation = load(preparation_path)
    prior = []
    start = {'attempt': number, 'started_at_utc': datetime.now(timezone.utc).isoformat(), 'script_sha256': sha(Path(__file__)),
             'preparation_path': preparation_path.relative_to(ROOT).as_posix(), 'preparation_sha256': sha(preparation_path),
             'parent_release_received': True, 'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0}
    dump_new(start_path, start)
    with (ROOT / f'reports/{stem}-code.py').open('xb') as stream:
        stream.write(Path(__file__).read_bytes())
    if number == 1:
        dump_new(ROOT / 'reports/post-run-audit-first-open.json', {'opened_at_utc': datetime.now(timezone.utc).isoformat(), 'parent_release_received': True,
            'holdout_contents_opened_before_release': False,
            'manifest_sha256': {name: sha(ROOT / name) for name in ('code-manifest.json', 'holdout-manifest.json', 'reports/raw-output-manifest.json')}})
    before_snapshot = None
    try:
        before_snapshot = saved_file_snapshot()
        dump_new(ROOT / f'reports/{stem}-before-files.json', before_snapshot)
        report = execute_audit(number, preparation)
        code = 0 if report['passed'] else 1
    except Exception:
        FAILURES.append({'category': 'audit_exception', 'check': 'complete saved-artifact audit', 'detail': traceback.format_exc()})
        report = {**AUDIT_PROGRESS, 'passed': False, 'checks': sum(CHECKS.values()), 'checks_by_category': dict(CHECKS), 'failures': list(FAILURES),
            'service_calls': 0, 'search_calls': 0, 'scoring_calls': 0, 'auditor_script_sha256': sha(Path(__file__)), 'limits': LIMITS,
            'completed_at_utc': datetime.now(timezone.utc).isoformat()}
        code = 2
    try:
        after_snapshot = saved_file_snapshot()
        dump_new(ROOT / f'reports/{stem}-after-files.json', after_snapshot)
        same(before_snapshot, after_snapshot, 'audit_independence', 'all saved non-audit artifact paths, bytes and hashes unchanged during actual audit')
        report['saved_file_snapshot'] = {'before_count': before_snapshot['file_count'] if before_snapshot else None,
            'after_count': after_snapshot['file_count'], 'unchanged': before_snapshot == after_snapshot,
            'before_sha256': sha(ROOT / f'reports/{stem}-before-files.json') if before_snapshot else None,
            'after_sha256': sha(ROOT / f'reports/{stem}-after-files.json')}
        if code == 2 and 'integrity_before' in report:
            report['integrity_after'], _ = integrity_snapshot()
            same(report['integrity_before'], report['integrity_after'], 'audit_independence', 'frozen ledgers unchanged after partial audit failure')
    except Exception:
        FAILURES.append({'category': 'audit_exception', 'check': 'post-audit file snapshot', 'detail': traceback.format_exc()})
        code = 2
    report.update(passed=not FAILURES, checks=sum(CHECKS.values()), checks_by_category=dict(CHECKS), failures=list(FAILURES))
    if code != 2:
        code = 0 if report['passed'] else 1
    report.update(audit_attempt_number=number, prior_audit_attempts=prior, preparation_path=preparation_path.relative_to(ROOT).as_posix(), preparation_sha256=sha(preparation_path))
    dump_new(report_path, report)
    write_markdown(report, ROOT / f'reports/{stem}.md')
    dump_new(ROOT / f'reports/{stem}-completion.json', {**start, 'completed_at_utc': datetime.now(timezone.utc).isoformat(),
        'exit_code': code, 'report_sha256': sha(report_path), 'checks': report['checks'], 'failure_count': len(report['failures'])})
    print(json.dumps({'passed': report['passed'], 'checks': report['checks'], 'failure_count': len(report['failures']), 'service_calls': 0,
        'failures': [{'category': item['category'], 'check': item['check']} for item in report['failures']]}, ensure_ascii=False), flush=True)
    return code


if __name__ == '__main__':
    raise SystemExit(main())


