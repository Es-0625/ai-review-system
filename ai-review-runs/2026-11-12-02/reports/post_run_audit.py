"""Independent, read-only audit of sealed saved artifacts; no search execution.

Prepared before this auditor's first access to the new holdout.  This module
does not import the trial, evaluator, evidence checker, or service.  Its rank
arithmetic, quote matching, alias matching, and SQLite inspection are local.
Run only after the parent agent releases the sealed holdout and raw ledger.
"""
from collections import Counter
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

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT.parent.parent
ARMS = ("body", "metadata", "improved")
EVIDENCE_STATES = ("correct_target", "wrong_target", "mixed_targets", "unannotated", "not_in_source", "malformed")
POLARITY_STATES = ("matched", "mismatched", "attribute_mismatch", "conflicting_reference", "unavailable", "missing", "invalid")
ATTRIBUTE = {"approved": "approval", "not_approved": "approval", "done": "completion", "not_done": "completion"}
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


def clauses_used(exp):
    raw = []
    target = exp.get("target_evidence")
    if isinstance(target, dict) and target.get("available") is True:
        observations = target.get("observations")
        if isinstance(observations, list):
            raw += [("target_observation", item) for item in observations]
        else:
            raw.append(("target_observation", {"invalid_observation_list": True}))
    state = exp.get("state", {})
    for collection in (state.get("evidence", []), state.get("requirement_fits", {}).get("state_requirement", {}).get("evidence", [])):
        raw += [("ranking_state", item) for item in collection if isinstance(item, dict)]
    unique = {}
    for channel, item in raw:
        clause = item.get("clause") if isinstance(item, dict) else None
        key = norm(clause) if isinstance(clause, str) else repr(item)
        record = unique.setdefault(key, {"clause": clause, "channels": [], "declared_states": []})
        if channel not in record["channels"]:
            record["channels"].append(channel)
        if isinstance(item, dict) and item.get("state") not in record["declared_states"]:
            record["declared_states"].append(item.get("state"))
    return list(unique.values()), len(raw), len(raw) - len(unique)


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
    for task in tasks:
        row = focus[task["task_id"]]
        same(businesses[row["business_id"]]["owner"], task["actor"], "annotations", task["task_id"] + ": focus owner")
        test(bool(row["focus_quote"]) and row["focus_quote"] in task["query"] and all(q and q in task["query"] for q in row.get("background_quotes", [])), "annotations", task["task_id"] + ": authored quotes are literal query spans")
        for key in ("question_form", "requested_state"):
            if key in row:
                same(row[key], task.get(key), "annotations", task["task_id"] + ": " + key)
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


def evidence_diagnostics(tasks, paired, catalog, documents, focus_rows):
    sources = {row["doc_id"]: row.get("expected_text", row.get("text", "")) for row in documents}
    focus = {row["task_id"]: row for row in focus_rows}
    details, occurrence_count, duplicates, excluded_count = [], 0, 0, 0
    for task in tasks:
        exps = actual_explanations(paired[task["task_id"]])
        per_doc = {}
        for doc_id, exp in exps.items():
            per_doc[doc_id], occurrences, repeated = clauses_used(exp)
            occurrence_count += occurrences
            duplicates += repeated
            observation = exp.get("target_evidence", {})
            excluded_count += len(observation.get("excluded_evidence", [])) if isinstance(observation, dict) else 0
        form = task.get("question_form", "other")
        applicable = form != "other" or any(per_doc.values())
        row = {"task_id": task["task_id"], "status": "applicable" if applicable else "not_applicable",
            "basis": "labelled_state_question" if form != "other" else "returned_state_evidence"}
        if not applicable:
            details.append(row)
            continue
        expected = focus.get(task["task_id"], {}).get("business_id")
        if not expected:
            row["status"] = "reference_unavailable"
            details.append(row)
            continue
        kinds = {exp.get("query_constraints", {}).get("state_kind") for exp in exps.values()}
        action = ("approval" if form.startswith("approval_") else "completion") if form != "other" else ("approval" if kinds == {"approved"} else "completion" if kinds == {"done"} else None)
        relevant = [entry for entry in catalog["entries"] if action is None or entry["action"] == action]
        alias_status, alias_details = alias_outcome(exps, catalog, expected, task["actor"])
        used = []
        gold = set(task["accepted_document_ids"])
        for doc_id, items in per_doc.items():
            source = norm(sources.get(doc_id, ""))
            for item in items:
                quote = norm(item["clause"]) if isinstance(item["clause"], str) else ""
                item_action = action
                if item_action is None:
                    attributes = {ATTRIBUTE[value] for value in item["declared_states"] if isinstance(value, str) and value in ATTRIBUTE}
                    if len(attributes) == 1:
                        item_action = sorted(attributes)[0]
                matches = []
                if not quote:
                    state = "malformed"
                elif quote not in source:
                    state = "not_in_source"
                else:
                    matches = [entry for entry in relevant if entry["doc_id"] == doc_id and (item_action is None or entry["action"] == item_action) and min(len(quote), len(norm(entry["quote"]))) >= 10
                        and (quote in norm(entry["quote"]) or norm(entry["quote"]) in quote)]
                    identities = {entry["business_id"] for entry in matches}
                    if not identities:
                        state = "unannotated"
                    elif identities == {expected}:
                        state = "correct_target"
                    elif expected in identities:
                        state = "mixed_targets"
                    else:
                        state = "wrong_target"
                used.append({"doc_id": doc_id, "is_gold_document": doc_id in gold, **item, "status": state,
                    "polarity": independent_polarity(state, item["declared_states"], matches, item_action),
                    "matched_evidence_ids": [entry["evidence_id"] for entry in matches],
                    "matched_business_ids": sorted({entry["business_id"] for entry in matches}),
                    "scope": "Business identity and separate declared-state/reference comparison; no universal operation/time truth."})
        on_gold = [item for item in used if item["is_gold_document"]]
        row.update(expected_business_id=expected, expected_action=action, focus_target_status=alias_status, focus_target_details=alias_details,
            explanation_documents=len(exps),
            observation_fields_missing=sum(not isinstance(exp.get("target_evidence"), dict) or exp["target_evidence"].get("available") is not True or not isinstance(exp["target_evidence"].get("observations"), list) for exp in exps.values()),
            gold_absent=not gold, gold_explanation_unavailable=bool(gold) and any(doc_id not in exps for doc_id in gold),
            gold_reference_evidence_available=any(entry["doc_id"] in gold and entry["business_id"] == expected for entry in relevant),
            gold_correct_evidence_used=any(item["status"] == "correct_target" for item in on_gold),
            gold_wrong_evidence_used=any(item["status"] in {"wrong_target", "mixed_targets"} for item in on_gold),
            gold_no_evidence_used=bool(gold.intersection(exps)) and not on_gold,
            polarity_counts={state: sum(item["polarity"]["status"] == state for item in used) for state in POLARITY_STATES},
            gold_polarity_matched=any(item["polarity"]["status"] == "matched" for item in on_gold),
            gold_polarity_mismatched=any(item["polarity"]["status"] in {"mismatched", "attribute_mismatch"} for item in on_gold),
            counts={state: sum(item["status"] == state for item in used) for state in EVIDENCE_STATES}, used_evidence=used)
        details.append(row)
    applicable = [row for row in details if row["status"] == "applicable"]
    result = {"version": "focus-evidence-2", "applicable_tasks": len(applicable),
        "applicable_by_basis": dict(Counter(row["basis"] for row in applicable)),
        "reference_unavailable_tasks": sum(row["status"] == "reference_unavailable" for row in details),
        "focus_status_counts": dict(Counter(row["focus_target_status"] for row in applicable)),
        "used_evidence_counts": {state: sum(row["counts"][state] for row in applicable) for state in EVIDENCE_STATES},
        "polarity_counts": {state: sum(row["polarity_counts"][state] for row in applicable) for state in POLARITY_STATES},
        "gold_polarity_matched_tasks": sum(row["gold_polarity_matched"] for row in applicable),
        "gold_polarity_mismatched_tasks": sum(row["gold_polarity_mismatched"] for row in applicable),
        "gold_absent_tasks": sum(row["gold_absent"] for row in applicable),
        "gold_explanation_unavailable_tasks": sum(row["gold_explanation_unavailable"] for row in applicable),
        "gold_reference_evidence_tasks": sum(row["gold_reference_evidence_available"] for row in applicable),
        "gold_correct_evidence_tasks": sum(row["gold_correct_evidence_used"] for row in applicable),
        "gold_wrong_evidence_tasks": sum(row["gold_wrong_evidence_used"] for row in applicable),
        "gold_no_evidence_tasks": sum(row["gold_no_evidence_used"] for row in applicable),
        "tasks_with_wrong_evidence": [row["task_id"] for row in applicable if row["counts"]["wrong_target"] or row["counts"]["mixed_targets"]],
        "tasks_with_unverified_evidence": [row["task_id"] for row in applicable if any(row["counts"][state] for state in ("unannotated", "not_in_source", "malformed"))],
        "details": details}
    auxiliary = {"used_occurrences_before_deduplication": occurrence_count, "duplicates_removed_within_document": duplicates,
        "excluded_observation_occurrences_not_counted_as_used": excluded_count,
        "used_unique_clauses": sum(sum(row["counts"].values()) for row in applicable),
        "wrong_inside_gold": [{"task_id": row["task_id"], **item} for row in applicable for item in row["used_evidence"] if item["is_gold_document"] and item["status"] in {"wrong_target", "mixed_targets"}],
        "by_question_form": {}, "unannotated_cross_action_context": [],
        "focus_wrong_target_ids": [row["task_id"] for row in applicable if row["focus_target_status"] == "wrong_target"],
        "scope": "Polarity is a bounded declared-state/reference comparison, not proof of full question meaning, event scope, dates, quantities, or annotation completeness.",
        "gold_polarity_both_ids": [row["task_id"] for row in applicable if row["gold_polarity_matched"] and row["gold_polarity_mismatched"]],
        "all_polarity_mismatches": [{"task_id": row["task_id"], **item} for row in applicable for item in row["used_evidence"] if item["polarity"]["status"] in {"mismatched", "attribute_mismatch"}]}
    for row in applicable:
        for item in row["used_evidence"]:
            if item["status"] != "unannotated":
                continue
            quote = norm(item["clause"])
            context = [entry for entry in catalog["entries"] if entry["doc_id"] == item["doc_id"] and min(len(quote), len(norm(entry["quote"]))) >= 10
                and (quote in norm(entry["quote"]) or norm(entry["quote"]) in quote)]
            auxiliary["unannotated_cross_action_context"].append({"task_id": row["task_id"], "doc_id": item["doc_id"], "clause": item["clause"],
                "is_gold_document": item["is_gold_document"], "declared_states": item["declared_states"], "expected_action": row["expected_action"],
                "all_action_annotation_matches": context, "automatic_status_remains": "unannotated"})
    for form in sorted({task.get("question_form", "other") for task in tasks}):
        ids = {task["task_id"] for task in tasks if task.get("question_form", "other") == form}
        selected = [row for row in applicable if row["task_id"] in ids]
        auxiliary["by_question_form"][form] = {"applicable_tasks": len(selected), "used_evidence_counts": {state: sum(row["counts"][state] for row in selected) for state in EVIDENCE_STATES},
            "polarity_counts": {state: sum(row["polarity_counts"][state] for row in selected) for state in POLARITY_STATES},
            "gold_reference_evidence_tasks": sum(row["gold_reference_evidence_available"] for row in selected),
            "gold_correct_evidence_tasks": sum(row["gold_correct_evidence_used"] for row in selected)}
    same(auxiliary["used_unique_clauses"] + duplicates, occurrence_count, "evidence_deduplication", "all channel occurrences reconcile after deduplication")
    return result, auxiliary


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


def audit_trial(name="holdout-01", dataset="holdout", historical=False):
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
    code_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / "service/doc_service").rglob("*.py")} | {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("*.py")} | {"metrics.py", "run_comparison.py", "evidence_validation.py"}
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
    subset_fields(evidence, load(run / "evidence-audit.json"), "evidence", "all independently recalculated evidence details")
    subset_fields({key: value for key, value in evidence.items() if key != "details"}, summary["evidence_diagnostics"], "evidence", "summary evidence totals")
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


def audit_materialization(tasks, docs):
    import pymupdf
    source_package = load(ROOT / "holdout/authoring/documents-raw.json")
    same(set(source_package), {"dataset_id", "synthetic", "documents"}, "authorship", "metadata source package contains documents only, without catalog or queries")
    source = source_package["documents"]
    source_map = {row["doc_id"]: row for row in source}
    validation = load(ROOT / "reports/holdout-input-validation.json")
    pdf_checks = {row["doc_id"]: row for row in validation["pdf_checks"]}
    same(set(source_map), {row["doc_id"] for row in docs}, "materialization", "authored and materialized document coverage")
    entries = []
    for doc in docs:
        original = source_map[doc["doc_id"]]
        pdf_path = ROOT / "holdout/bundle" / doc["path"]
        with pymupdf.open(pdf_path) as pdf:
            extracted = "\n".join(page.get_text("text").strip() for page in pdf)
            page_count = pdf.page_count
        same(page_count, 1, "materialization", doc["doc_id"] + ": single-page PDF")
        same(doc["expected_text"], extracted, "materialization", doc["doc_id"] + ": PDF extraction equals saved expected text")
        same(sha(pdf_path), doc["sha256"], "materialization", doc["doc_id"] + ": original PDF SHA-256")
        same(input_tokens(original["text"]), input_tokens(extracted), "materialization", doc["doc_id"] + ": source and PDF token sequence conserved")
        same("".join(original["text"].split()), "".join(extracted.split()), "materialization", doc["doc_id"] + ": non-whitespace source characters conserved")
        wrapped = "\n".join("\n".join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in original["text"].splitlines())
        expected = "\n".join(line for line in wrapped.splitlines() if line.strip())
        same(extracted, expected, "materialization", doc["doc_id"] + ": exact 46-column wrapped nonblank lines")
        subset_fields({"text_exact": True, "tokens_unchanged": True, "bytes": pdf_path.stat().st_size}, pdf_checks[doc["doc_id"]], "materialization", doc["doc_id"] + ": saved PDF checks")
        for key in ("owner", "family_id"):
            if key in original:
                same(original[key], doc[key], "materialization", doc["doc_id"] + ": unchanged " + key)
        entries.append({"doc_id": doc["doc_id"], "pages": page_count, "source_tokens": len(input_tokens(original["text"])), "extracted_tokens": len(input_tokens(extracted)),
            "source_characters": len(original["text"]), "extracted_characters": len(extracted), "sha256": doc["sha256"]})
    raw_metadata = load(ROOT / "holdout/authoring/metadata-raw.json")["rows"]
    same(load(ROOT / "holdout/bundle/assets/metadata.json"), [{key: row[key] for key in ("doc_id", "version", "recorded_ai_response")} for row in raw_metadata], "materialization", "authored metadata/title/category/tags preserved")
    same(tasks, load(ROOT / "holdout/authoring/queries-reviewed.json")["rows"], "materialization", "reviewed queries/gold/labels preserved")
    same(sha(Path("C:/Windows/Fonts/malgun.ttf")), validation["font_sha256"], "materialization", "font bytes preserved")
    same(load(ROOT / "holdout/annotations/evidence-catalog.json"), load(ROOT / "holdout/authoring/evidence-catalog-reviewed.json"), "materialization", "reviewed catalog materialized unchanged")
    same(load(ROOT / "holdout/annotations/task-focus.json")["rows"], load(ROOT / "holdout/authoring/task-focus-reviewed.json")["rows"], "materialization", "all 72 reviewed focus annotation rows materialized unchanged")
    review = load(ROOT / "holdout/authoring/gold-review.json")
    links = {"raw_queries_sha256": "queries-raw.json", "reviewed_queries_sha256": "queries-reviewed.json", "raw_source_sha256": "documents-raw.json"}
    for field, filename in links.items():
        same(review[field], sha(ROOT / "holdout/authoring" / filename), "authorship", "gold review links " + filename)
    for collection in ("raw_input_hashes", "reviewed_artifact_hashes"):
        for filename, digest in review[collection].items():
            same(sha(ROOT / "holdout/authoring" / filename), digest, "authorship", "QA links unchanged " + filename)
    same(sha(ROOT / "holdout/authoring/qa_gold_review.py"), review["qa_script_sha256"], "authorship", "QA script exact bytes linked")
    same((review["reviewed_tasks"], review["reviewed_documents"], review["reviewed_metadata_rows"], review["reviewed_raw_evidence_entries"], review["reviewed_evidence_entries"]), (72, 36, 36, 197, 201), "authorship", "review declared actual input coverage")
    test(review["passed"] and not review["issues"] and len(review["checks"]) == 944 and all(value is True for value in review["checks"].values()), "authorship", "QA record contains 944 successful checks and no issues")
    metadata_header = load(ROOT / "holdout/authoring/metadata-raw.json")
    metadata_validation = load(ROOT / "holdout/authoring/metadata-validation.json")
    expected_reads = [(ROOT / "holdout/authoring/documents-raw.json").as_posix()]
    same(metadata_header["inputs_read"], expected_reads, "authorship", "metadata author read set contains only separate documents file")
    same((metadata_header["annotation_exposure"], metadata_validation["annotation_exposure"]), ("none", "none"), "authorship", "metadata author records no annotation exposure")
    same(metadata_validation["inputs_read"], expected_reads, "authorship", "metadata validation preserves documents-only read set")
    same(metadata_validation["source_sha256"], sha(ROOT / "holdout/authoring/documents-raw.json"), "authorship", "metadata author links unchanged source")
    same(metadata_validation["metadata_sha256"], sha(ROOT / "holdout/authoring/metadata-raw.json"), "authorship", "metadata author links unchanged raw metadata")
    test(metadata_validation["author_review"]["no_query_search_development_or_external_material_used"] is True, "authorship", "metadata author records no query/code/development/result access")
    changes = audit_qa_changes(tasks, source, raw_metadata, review)
    return {"documents": len(entries), "per_document": entries, "service_calls": 0, "text_token_and_metadata_preservation": True,
        "authorship": {"metadata_inputs_read": metadata_header["inputs_read"], "metadata_annotation_exposure": metadata_header["annotation_exposure"],
            "gold_review_independence": review["independence"], "gold_review_limits": review["limitations"],
            "qa_actual_changes": changes, "recorded_QA_checks": len(review["checks"]),
            "limit": "Read sets and role separation are recorded claims, not OS-enforced isolation; QA semantic conclusions are bounded by the authored material."}}


def audit_qa_changes(tasks, documents, metadata, review):
    directory = ROOT / "holdout/authoring"
    raw_queries, reviewed_queries = load(directory / "queries-raw.json"), load(directory / "queries-reviewed.json")
    same(raw_queries["queries"], reviewed_queries["rows"], "qa_changes", "all 72 raw/reviewed query rows and order are exactly equal")
    same({key: value for key, value in raw_queries.items() if key != "queries"}, {key: value for key, value in reviewed_queries.items() if key != "rows"}, "qa_changes", "query envelope differs only by queries-to-rows key")
    for name, digest in raw_queries["source_sha256"].items():
        same(sha(directory / name), digest, "qa_changes", "query author links unchanged " + name)
    original, revised = load(directory / "evidence-catalog-raw.json"), load(directory / "evidence-catalog-reviewed.json")
    old = {row["evidence_id"]: row for row in original["entries"]}
    new = {row["evidence_id"]: row for row in revised["entries"]}
    same((len(old), len(new)), (197, 201), "qa_changes", "original 197 and reviewed 201 evidence records")
    test(set(old).issubset(new), "qa_changes", "no original evidence deleted")
    same([row["evidence_id"] for row in revised["entries"][:len(old)]], [row["evidence_id"] for row in original["entries"]], "qa_changes", "all original evidence positions preserved")
    changed_ids = {ident for ident in old if old[ident] != new[ident]}
    added_ids = set(new) - set(old)
    scope_changes = {row["evidence_id"]: row for row in review["changes"] if row["type"] == "narrow_operation_to_same_document_support"}
    added_changes = {row["evidence_id"]: row for row in review["changes"] if row["type"] == "add_direct_scoped_completion"}
    same(changed_ids, set(scope_changes), "qa_changes", "all actual edited evidence identifiers exactly declared")
    same(added_ids, set(added_changes), "qa_changes", "all actual added evidence identifiers exactly declared")
    actual_diffs = []
    for ident in sorted(changed_ids):
        change, before, after = scope_changes[ident], old[ident], new[ident]
        same((before["operation"], after["operation"], after["doc_id"], after["quote"]), (change["before"], change["after"], change["doc_id"], change["quote"]), "qa_changes", ident + ": operation scope edit is exactly documented")
        expected = dict(before, operation=change["after"], explanation=before["explanation"].replace(change["before"], change["after"]))
        same(after, expected, "qa_changes", ident + ": only operation and matching explanation scope changed")
        actual_diffs.append({"evidence_id": ident, "fields": {key: {"before": before[key], "after": after[key]} for key in before if before[key] != after[key]}})
    for ident in sorted(added_ids):
        entry, change = new[ident], added_changes[ident]
        same({key: entry[key] for key in ("doc_id", "operation", "quote")}, {key: change[key] for key in ("doc_id", "operation", "quote")}, "qa_changes", ident + ": added scope and quote documented")
        same((entry["action"], entry["state"], entry["explanation"]), ("completion", "done", change["reason"]), "qa_changes", ident + ": added direct completion record")
    old_businesses = {row["business_id"]: row for row in original["businesses"]}
    new_businesses = {row["business_id"]: row for row in revised["businesses"]}
    added_businesses = set(new_businesses) - set(old_businesses)
    same(revised["businesses"][:len(original["businesses"])], original["businesses"], "qa_changes", "all original businesses preserved in order")
    same(revised["businesses"][len(original["businesses"]):], raw_queries["new_businesses"], "qa_changes", "six new businesses copied from raw question author")
    same(added_businesses, {row["business_id"] for row in review["changes"] if row["type"] == "register_query_only_business"}, "qa_changes", "business registration changes exactly declared")
    test(not any(entry["business_id"] in added_businesses for entry in revised["entries"]), "qa_changes", "query-only businesses have no invented source evidence")
    expected_counts = {"annotation_scope_edits": len(changed_ids), "direct_evidence_additions": len(added_ids), "query_only_business_registrations": len(added_businesses), "package_key_normalizations": 1, "query_text_changes": 0, "gold_set_changes": 0, "metadata_changes": 0}
    same(expected_counts, review["change_counts"], "qa_changes", "all QA change counts independently derived")
    same(Counter(row["type"] for row in review["changes"]), Counter(narrow_operation_to_same_document_support=4, add_direct_scoped_completion=4, register_query_only_business=6, package_key_normalization=1), "qa_changes", "exact change record types and counts")
    same({key: value for key, value in original.items() if key not in ("businesses", "entries")}, {key: value for key, value in revised.items() if key not in ("businesses", "entries", "coverage_notes")}, "qa_changes", "catalog header preservation except added coverage notes")
    document_map = {row["doc_id"]: row for row in documents}
    task_map = {row["task_id"]: row for row in tasks}
    focus = {row["task_id"]: row for row in load(directory / "task-focus-reviewed.json")["rows"]}
    same([row["task_id"] for row in review["query_review"]], [row["task_id"] for row in tasks], "qa_review", "review covers every task in order")
    compared = 0
    for row in review["query_review"]:
        task = task_map[row["task_id"]]
        label = task["task_id"]
        same((row["actor"], row["question_form"], row["requested_state"], row["focus_business_id"]), (task["actor"], task["question_form"], task["requested_state"], focus[label]["business_id"]), "qa_review", label + ": QA labels match final query/focus")
        same(set(row["independent_accepted_document_ids"]), set(task["accepted_document_ids"]), "qa_review", label + ": independently reviewed gold agrees with retained raw gold")
        candidates = row["candidates"]
        compared += len(candidates)
        same((row["reviewed_candidate_count"], len(candidates), {item["doc_id"] for item in candidates}), (12, 12, {doc["doc_id"] for doc in documents if doc["owner"] == task["actor"]}), "qa_review", label + ": all 12 same-owner candidates actually listed")
        same({item["doc_id"] for item in candidates if item["accepted"]}, set(task["accepted_document_ids"]), "qa_review", label + ": per-candidate acceptance equals gold")
        for item in candidates:
            doc = document_map[item["doc_id"]]
            same((item["owner"], item["family_id"]), (doc["owner"], doc["family_id"]), "qa_review", label + "/" + item["doc_id"] + ": candidate identity")
            test(all(ident in new and new[ident]["doc_id"] == item["doc_id"] and new[ident]["business_id"] == row["focus_business_id"] for ident in item["target_evidence_ids"]), "qa_review", label + "/" + item["doc_id"] + ": catalog quote references have same document and focus business")
        for supporting in row["supporting_source_quotes"]:
            test(supporting["doc_id"] in task["accepted_document_ids"] and all(quote and quote in document_map[supporting["doc_id"]]["text"] for quote in supporting["quotes"]), "qa_review", label + ": all quoted gold support occurs in its own raw document")
    same(compared, review["candidate_comparisons"], "qa_review", "864 candidate records reconcile")
    same(compared, 864, "qa_review", "72 tasks each with 12 candidates")
    same({row["doc_id"] for row in review["document_review"]}, set(document_map), "qa_review", "all 36 document review records")
    for row in metadata:
        identity = row["doc_id"]
        grounding = row["grounding"]
        evidence_ids = {item["evidence_id"] for item in grounding["evidence"]}
        test(all(item["quote"] and item["quote"] in document_map[identity]["text"] for item in grounding["evidence"]), "metadata_grounding", identity + ": all metadata grounding quotations occur in same raw document")
        test(all(ident in evidence_ids for field in ("title_evidence", "category_evidence", "main_scope_evidence", "related_scope_evidence") for ident in grounding[field]), "metadata_grounding", identity + ": metadata references resolve locally")
        same([item["tag"] for item in grounding["tag_evidence"]], row["recorded_ai_response"]["tags"], "metadata_grounding", identity + ": every tag has ordered grounding")
        test(all(item["evidence_ids"] and set(item["evidence_ids"]).issubset(evidence_ids) for item in grounding["tag_evidence"]), "metadata_grounding", identity + ": tag reference identities")
    return {"counts": expected_counts, "query_rows_exact": True, "original_reference_entries": len(old), "reviewed_reference_entries": len(new), "scope_field_diffs": actual_diffs,
        "added_evidence": [new[ident] for ident in sorted(added_ids)], "added_business_ids": sorted(added_businesses), "candidate_comparisons": compared,
        "extra_catalog_header": {"coverage_notes": revised.get("coverage_notes")}, "limit": "This verifies declared versus actual changes and source identity, not universal semantic truth or a new search."}


def audit_development():
    previous_root = ROOT.parent / "2026-11-12-01"
    previous = {row["task_id"]: row for row in lines(previous_root / "reports/holdout-01/paired-results.jsonl")}
    development_runs = {}
    for run_name in ("dev-01", "dev-02"):
        current = lines(ROOT / "reports" / run_name / "paired-results.jsonl")
        same({row["task_id"] for row in current}, set(previous), "development", run_name + ": task coverage equals former heldout")
        for row in current:
            for arm in ("body", "metadata"):
                same(row[arm]["response"], previous[row["task_id"]][arm]["response"], "development", run_name + "/" + row["task_id"] + "/" + arm + ": exact structured baseline response")
        development_runs[run_name], _, _ = audit_trial(run_name, "dev", historical=(run_name == "dev-01"))
    old_bundle = previous_root / "holdout/bundle"
    old_paths = {path.relative_to(old_bundle).as_posix() for path in old_bundle.rglob("*") if path.is_file()}
    new_bundle = ROOT / "dev/bundle"
    new_paths = {path.relative_to(new_bundle).as_posix() for path in new_bundle.rglob("*") if path.is_file()}
    same(old_paths, new_paths, "development", "all previous bundle paths preserved")
    same(len(new_paths), 41, "development", "41 preserved development input files")
    for path in sorted(old_paths):
        same(sha(old_bundle / path), sha(new_bundle / path), "development", path + ": byte identical")
    old_annotations, new_annotations = previous_root / "holdout/annotations", ROOT / "dev/annotations-original"
    old_annotation_paths = {p.relative_to(old_annotations).as_posix() for p in old_annotations.rglob("*") if p.is_file()}
    same(old_annotation_paths, {p.relative_to(new_annotations).as_posix() for p in new_annotations.rglob("*") if p.is_file()}, "development", "original annotation path coverage preserved")
    for path in sorted(old_annotation_paths):
        same(sha(old_annotations / path), sha(new_annotations / path), "development", "original annotation bytes " + path)
    docs = load(new_bundle / "assets/documents.json")
    catalog = load(ROOT / "dev/annotations/evidence-catalog.json")
    focus = load(ROOT / "dev/annotations/task-focus.json")["rows"]
    tasks = load(new_bundle / "tasks.json")
    historical, historical_extra = evidence_diagnostics(tasks, previous, catalog, docs, focus)
    historical_saved = load(ROOT / "reports/historical-state-audit.json")
    subset_fields(historical, historical_saved, "development", "all prior original responses independently checked with enriched references")
    history_paths = [previous_root / "reports/holdout-01/paired-results.jsonl", ROOT / "evidence_validation.py", ROOT / "dev/annotations/evidence-catalog.json", ROOT / "dev/annotations/task-focus.json"]
    same(historical_saved["source_sha256"], {str(path): sha(path) for path in history_paths}, "development", "historical diagnostic links exact old raw responses and reference inputs")
    final = development_runs["dev-02"]
    case_task = next(task for task in tasks if task["task_id"] == "X016")
    case = next(row for row in final["evidence_diagnostics"]["details"] if row["task_id"] == "X016")
    references = [item for item in case["used_evidence"] if item["doc_id"] == "W031"]
    same(final["semantic_diagnostics"]["wrong_target_supported"], 1, "development", "legacy non-gold document flag remains one")
    same([(item["status"], item["polarity"]["status"], item["is_gold_document"]) for item in references], [("correct_target", "matched", False)], "development", "X016/W031 verifies same business and negative completion despite non-gold date")
    test("9월 16일" in case_task["query"] and any("9월 9일" in item["clause"] for item in references), "development", "X016/W031 preserves different question/source dates")
    return {"baseline_response_pairs": len(tasks) * 2 * len(development_runs), "byte_identical_bundle_files": len(new_paths),
        "original_annotation_files": len(old_annotation_paths), "runs": development_runs,
        "historical_original_output": {"evidence_diagnostics": historical, "evidence_interpretation": historical_extra},
        "legacy_non_gold_counterexample": {"task_id": "X016", "doc_id": "W031", "query": case_task["query"],
            "accepted_document_ids": case_task["accepted_document_ids"], "legacy_wrong_target_document_ids": case_task["wrong_target_document_ids"],
            "used_evidence": references, "actual_wrong_target_count": final["evidence_diagnostics"]["used_evidence_counts"]["wrong_target"],
            "interpretation": "The legacy list names a non-gold document. Its 9 September sentence concerns the actual requested business and says not_done; it does not meet the 16 September source request. Supported is not a guarantee of complete temporal or retrieval correctness."},
        "scope": "Both original development runs and their code snapshots are retained; earlier semantic failures are not erased by the final development result. All calculations use saved responses only."}


def raw_coverage():
    # Independent directory inventory, rather than inferring coverage solely
    # from the ledger's own list.  Include each saved trial/regression folder.
    folders = [path for path in (ROOT / "reports").iterdir() if path.is_dir() and re.fullmatch(r"(?:dev|holdout|regression)-\d+", path.name)]
    return set().union(*(file_set(folder) for folder in folders)), [folder.name for folder in sorted(folders)]


def self_checks():
    """Synthetic checks of this auditor only; no fixture or evaluator access."""
    positive = [{"action": "completion", "state": "done"}]
    examples = [
        ("correct_target", [None, "done"], positive, "completion", "matched"),
        ("correct_target", ["not_done"], positive, "completion", "mismatched"),
        ("correct_target", ["approved"], positive, "completion", "attribute_mismatch"),
        ("correct_target", ["done"], positive + [{"action": "completion", "state": "not_done"}], "completion", "conflicting_reference"),
        ("wrong_target", ["done"], positive, "completion", "unavailable"),
        ("correct_target", [None], positive, "completion", "missing"),
        ("correct_target", ["bogus"], positive, "completion", "invalid"),
        ("correct_target", ["uncertain"], positive, "completion", "mismatched"),
        ("correct_target", ["done", "not_done"], positive, "completion", "mismatched"),
        ("correct_target", ["uncertain"], positive, None, "unavailable"),
    ]
    for index, (identity, declared, refs, action, expected) in enumerate(examples):
        same(independent_polarity(identity, declared, refs, action)["status"], expected, "audit_self_checks", "polarity decision " + str(index))
    quote = "Primary installation completion verified"
    exp = {"query_constraints": {"target_terms": ["Primary"], "focus_text": "Secondary Primary"},
        "target_evidence": {"available": True, "observations": [{"clause": quote, "state": "done"}]},
        "state": {"evidence": [{"clause": quote, "state": None}], "requirement_fits": {"state_requirement": {"evidence": [{"clause": quote, "state": "not_done"}]}}}}
    clauses, occurrences, removed = clauses_used(exp)
    same((occurrences, removed, len(clauses), clauses[0]["declared_states"]), (3, 2, 1, ["done", None, "not_done"]), "audit_self_checks", "dedup retains distinct and missing declarations across all three paths")
    catalog = {"businesses": [{"business_id": "B", "owner": "A", "aliases": ["Primary"]}, {"business_id": "C", "owner": "A", "aliases": ["Secondary"]}, {"business_id": "D", "owner": "Other", "aliases": ["Primary"]}],
        "entries": [{"evidence_id": "E1", "doc_id": "D1", "business_id": "B", "action": "completion", "state": "done", "quote": quote},
                    {"evidence_id": "E2", "doc_id": "D1", "business_id": "C", "action": "approval", "state": "approved", "quote": quote}]}
    task = {"task_id": "T", "actor": "A", "question_form": "other", "accepted_document_ids": ["D1"]}
    paired = {"T": {"improved": {"execution_ok": True, "candidate_explanations": {"D1": exp}}}}
    result, _ = evidence_diagnostics([task], paired, catalog, [{"doc_id": "D1", "text": quote}], [{"task_id": "T", "business_id": "B"}])
    row = result["details"][0]
    same((row["counts"]["correct_target"], row["counts"]["mixed_targets"], row["polarity_counts"]["mismatched"]), (1, 0, 1), "audit_self_checks", "single declared attribute limits business matching before polarity")
    same(row["focus_target_status"], "matched", "audit_self_checks", "actual target_terms exclude background and other owner")
    exp["query_constraints"]["target_terms"] = ["Secondary"]
    same(alias_outcome({"D1": exp}, catalog, "B", "A")[0], "wrong_target", "audit_self_checks", "broad focus text does not repair actual wrong terms")
    failed = {"ok": False}
    measured = response_metrics({"task_id": "FAILED", "answerability": "answerable", "accepted_document_ids": ["D1"]}, failed)
    records = [{"task_id": "FAILED", "answerability": "answerable", **{arm: measured for arm in ARMS}}]
    same((aggregate(records)["answerable_total"], aggregate(records)["arms"]["improved"]["mrr"], aggregate(records)["arms"]["improved"]["execution_failures"]), (1, 0.0, 1), "audit_self_checks", "failed responses remain in positive denominator")
    return {"checks": CHECKS["audit_self_checks"], "passed": not FAILURES, "failures": list(FAILURES), "service_calls": 0, "scoring_calls": 0, "holdout_content_read": False}


def main():
    started = datetime.now(timezone.utc).isoformat()
    self_checks()
    test(os.environ.get("PYTHONDONTWRITEBYTECODE") == "1" and sys.dont_write_bytecode, "audit_independence", "bytecode writes disabled")
    parsed = ast.parse(Path(__file__).read_text(encoding="utf8"))
    imports = [node.module for node in ast.walk(parsed) if isinstance(node, ast.ImportFrom)] + [alias.name for node in ast.walk(parsed) if isinstance(node, ast.Import) for alias in node.names]
    prohibited = {"metrics", "run_comparison", "evidence_validation", "build_holdout", "seal_inputs"}
    test(not any(name and (name.startswith("doc_service") or name in prohibited) for name in imports), "audit_independence", "no evaluator/service/scorer imports")
    code_paths = {p.relative_to(ROOT).as_posix() for p in (ROOT / "service/doc_service").rglob("*.py")} | {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("*.py")} | {"metrics.py", "run_comparison.py", "evidence_validation.py", "PLAN.md", "EVIDENCE-CONTRACT.md", "build_holdout.py", "seal_inputs.py", "run_search_tests.py"}
    holdout_paths = file_set(ROOT / "holdout/authoring") | file_set(ROOT / "holdout/bundle") | file_set(ROOT / "holdout/annotations")
    raw_paths, raw_folders = raw_coverage()
    prior_roots = sorted(path for path in ROOT.parent.iterdir() if path.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{2}", path.name) and path.name < ROOT.name)
    prior_paths = {path.relative_to(MAIN).as_posix() for folder in prior_roots for path in folder.rglob("*") if path.is_file()}
    integrity = {"code": ledger(ROOT / "code-manifest.json", code_paths), "holdout": ledger(ROOT / "holdout-manifest.json", holdout_paths),
        "raw_outputs": ledger(ROOT / "reports/raw-output-manifest.json", raw_paths),
        "prior_artifacts": ledger(ROOT / "reports/prior-artifact-ledger.json", prior_paths, base=MAIN, group="prior_artifacts")}
    same(integrity["code"]["files"], 36, "hashes", "all 36 protected code/contract files")
    same((integrity["holdout"]["files"], integrity["raw_outputs"]["files"]), (61, 677), "hashes", "all 61 sealed inputs and 677 raw outputs")
    same(integrity["prior_artifacts"]["files"], 7844, "prior_artifacts", "all 7844 prior files preserved")
    same(raw_folders, ["dev-01", "dev-02", "holdout-01", "regression-01", "regression-02"], "hashes", "all five original trial/regression output directories preserved")
    code, holdout, raw = load(ROOT / "code-manifest.json"), load(ROOT / "holdout-manifest.json"), load(ROOT / "reports/raw-output-manifest.json")
    review = load(ROOT / "reports/code-final-review.json")
    test(review["passed"] and not review["known_blockers"], "code_review", "independent code review passed without blockers")
    same(review["reviewed_source_sha256"], {entry["path"]: entry["sha256"] for entry in code["files"]}, "hashes", "independent final review matches frozen code exactly")
    same(code["code_review_sha256"], sha(ROOT / "reports/code-final-review.json"), "hashes", "code seal links independent final review")
    same((code["development_run"], code["regression_run"], code["new_tests_run"]), ("reports/dev-02", "reports/regression-02", "reports/new-tests-final"), "code_review", "code seal identifies final development and tests")
    tests = load(ROOT / "reports/new-tests-final/result.json")
    same((tests["executed"], tests["passed"], tests["failures"], tests["errors"]), (243, 243, [], []), "code_review", "saved final search/evidence tests 243/243")
    same((review["final_tests"]["path"], review["final_tests"]["executed"], review["final_tests"]["passed"]), ("reports/new-tests-final/result.json", 243, 243), "code_review", "hash-linked review cites exact final test artifact")
    regression = load(ROOT / "reports/regression-02/result.json")
    same(regression["passed"], 61, "code_review", "saved service regression tests 61 passed")
    same(holdout["code_manifest_sha256"], sha(ROOT / "code-manifest.json"), "hashes", "input seal links exact code seal")
    opened, claim = load(ROOT / "reports/holdout-first-open.json"), load(ROOT / "reports/holdout-attempt.json")
    same(opened["code_manifest_sha256"], sha(ROOT / "code-manifest.json"), "timeline", "first-open record links code seal")
    run_manifest, run_summary = load(ROOT / "reports/holdout-01/run-input-manifest.json"), load(ROOT / "reports/holdout-01/summary.json")
    chronology = [("code_freeze", code["sealed_at_utc"]), ("root_first_content_open", opened["opened_at_utc"]),
        ("input_seal", holdout["sealed_at_utc"]), ("one_shot_claim", claim["claimed_at_utc"]),
        ("run_inputs_recorded", run_manifest["created_before_search_utc"]), ("run_finished", run_summary["executed_at_utc"]),
        ("raw_outputs_sealed", raw["sealed_at_utc"])]
    timestamps = [datetime.fromisoformat(stamp.replace("Z", "+00:00")) for _, stamp in chronology]
    test(datetime.fromisoformat(tests["finished_at_utc"]) < datetime.fromisoformat(review["reviewed_at_utc"]) < timestamps[0], "timeline", "final tests and independent code review precede code freeze")
    test(all(earlier < later for earlier, later in zip(timestamps, timestamps[1:])), "timeline", "strict code freeze < first open < input seal < one-shot claim < run < raw seal")
    auditor_open = load(ROOT / "reports/post-run-audit-first-open.json")
    same(auditor_open["manifest_sha256"], {name: sha(ROOT / name) for name in ("code-manifest.json", "holdout-manifest.json", "reports/raw-output-manifest.json")}, "timeline", "independent auditor first-open links all sealed manifests")
    test(timestamps[-1] < datetime.fromisoformat(auditor_open["opened_at_utc"]) <= datetime.fromisoformat(started), "timeline", "auditor first content access follows final raw-output seal")
    test(auditor_open["parent_release_received"] is True and auditor_open["holdout_contents_opened_before_release"] is False, "timeline", "independent auditor records release before first content access")
    same(claim["output"], "reports/holdout-01", "timeline", "single attempt selected run")
    heldout_runs = [path.parent.relative_to(ROOT).as_posix() for path in (ROOT / "reports").rglob("run-input-manifest.json") if load(path).get("dataset") == "holdout"]
    same(heldout_runs, ["reports/holdout-01"], "timeline", "exactly one stored held-out run")
    print("Verified pre-audit hashes and chronology", flush=True)
    result, tasks, documents = audit_trial()
    print("Recalculated raw response metrics, all candidate diagnostics, and evidence identity", flush=True)
    materialization = audit_materialization(tasks, documents)
    development = audit_development()
    final_integrity = {"code": ledger(ROOT / "code-manifest.json", code_paths), "holdout": ledger(ROOT / "holdout-manifest.json", holdout_paths),
        "raw_outputs": ledger(ROOT / "reports/raw-output-manifest.json", raw_paths),
        "prior_artifacts": ledger(ROOT / "reports/prior-artifact-ledger.json", prior_paths, base=MAIN, group="prior_artifacts")}
    same(final_integrity, integrity, "audit_independence", "all experiment and prior artifacts unchanged throughout audit")
    loaded_prohibited = [name for name in sys.modules if name.split(".")[0] in prohibited or name.startswith("doc_service")]
    same(loaded_prohibited, [], "audit_independence", "no service/evaluator/scorer module loaded at runtime")
    report = {"passed": not FAILURES, "failures": FAILURES, "service_calls": 0, "scoring_calls": 0,
        "started_at_utc": started, "completed_at_utc": datetime.now(timezone.utc).isoformat(), "auditor_script_sha256": sha(Path(__file__)),
        "checks": sum(CHECKS.values()), "checks_by_category": dict(CHECKS), "counts": {"requests": result["requests"], "responses": result["responses"], "search_requests": result["search_requests"],
        "candidate_explanations": result["semantic_interpretation"]["all_candidate_explanations"],
        "code_files": integrity["code"]["files"], "input_files": integrity["holdout"]["files"], "raw_files": integrity["raw_outputs"]["files"],
        "prior_files": integrity["prior_artifacts"]["files"], "reference_entries": result["annotation_integrity"]["catalog_entries"]},
        "independence": {"imports": imports, "loaded_prohibited_modules": loaded_prohibited, "new_searches": False, "saved_responses_only": True, "no_evaluator_imports": True, "sqlite_access": "mode=ro&immutable=1; PRAGMA query_only=ON"},
        "integrity_before": integrity, "integrity_after": final_integrity, "raw_output_directories": raw_folders,
        "timeline": [{"event": event, "utc": timestamp} for event, timestamp in chronology], "heldout_run_directories": heldout_runs,
        "auditor_first_open": auditor_open,
        "holdout": result, "materialization": materialization, "development": development,
        "audit_attempt_history": [load(path) for path in sorted((ROOT / "reports").glob("post-run-audit-attempt-*.json"))],
        "provenance_limits": [
            "family_id is available in the loaded service fixture; the contract records that retrieval does not use it. It must not be described as absent from service inputs.",
            "Metadata authorship is checked against the recorded documents-only read set; role records are not OS isolation evidence.",
            "Reference and gold review do not certify every operation, event date, quantity, or scope interpretation.",
            "Read abstention and one-shot execution are supported by records, not OS isolation or proof against an unrecorded/deleted external run."],
        "formulas": {"Hit@k": "First accepted-document rank at most k / all 60 answerable tasks; missing ranks and failed responses contribute zero.",
            "MRR": "Exact rational sum of reciprocal first accepted ranks divided by all answerable tasks, then converted to float.",
            "unanswerable": "Successful empty/nonempty responses counted separately from execution failure across 12 tasks.",
            "focus": "Use actual target_terms; same-owner aliases only; longest normalized contained alias wins; ties ambiguous, no alias unresolved, no field unavailable.",
            "evidence": "Deduplicate within document across observation, ranking and nested channels by normalized clause, retaining every distinct declaration. Verify literal source containment and same-document/action annotation containment of at least ten normalized characters before business-ID comparison.",
            "polarity": "Resolve action from question form, other-query state_kind, or single declared attribute before business matching. For verified same-business quotes only, compare all explicit declarations with same-action reference state set; preserve disagreement, missing, invalid and conflicting states."},
        "limits": ["An audit pass means saved artifacts reconcile; it is not a guarantee of search accuracy or improved retrieval.",
            "Source/business identity and bounded reference polarity do not certify operation scope, event times, quantities, or complete annotation coverage.",
            "Unknown, zero wrong-target matches, or zero evidence used does not establish question understanding.",
            "Gold absence, missing gold explanations, and no evidence in available gold explanations are distinct; the latter two can overlap.",
            "No search function, service, scorer, or experiment evaluator was called by this audit."]}
    dump_new(ROOT / "reports/post-run-audit.json", report)
    write_markdown(report)
    print(json.dumps({"passed": report["passed"], "failures": FAILURES, "checks": report["checks"], "service_calls": 0,
        "hit1": {arm: result["recomputed"]["arms"][arm]["hit1_correct"] for arm in ARMS},
        "focus": result["evidence_diagnostics"]["focus_status_counts"], "evidence": result["evidence_diagnostics"]["used_evidence_counts"]}, ensure_ascii=False, default=lambda item: sorted(item) if isinstance(item, set) else repr(item)), flush=True)
    return 0 if report["passed"] else 1


def write_markdown(report):
    heldout = report["holdout"]
    summary, evidence = heldout["recomputed"], heldout["evidence_diagnostics"]
    semantics, interpretation = heldout["semantic_diagnostics"], heldout["semantic_interpretation"]
    pairs = summary["pairs"]["metadata_to_improved"]
    counts = report["counts"]
    development = report["development"]["runs"]
    rows = ["# 저장 결과 독립 감사", "", "**감사 " + ("통과" if report["passed"] else "실패") + "**. 저장 원응답·설명·원문·원장의 일치 판정이며 검색 개선 성공을 뜻하지 않는다. 서비스 호출 0회, 검색 점수 재계산 0회다.", "",
        "| 방식 | Hit@1 | Hit@3 | MRR | 무정답 오탐 | p95(ms) |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for arm in ARMS:
        item = summary["arms"][arm]
        rows.append(f"| {arm} | {item['hit1_correct']}/60 | {item['hit3_correct']}/60 | {item['mrr']:.6f} | {item['false_positive']}/12 | {summary['latency'][arm]['p95_ms']:.4f} |")
    rows += ["", f"기존 메타데이터 방식 대비 Hit@1 개선 {pairs['gained']}건·악화 {pairs['lost']}건이다. 원응답에서 유형별·소유자별·세 쌍의 변화·동점·MRR·무정답·실패·지연을 독립 산식으로 재계산했다. 요청 {heldout['requests']}건·응답 {heldout['responses']}건·검색 {heldout['search_requests']}건이 대조 대상이다.", "",
        f"질문 성격/상태 조건은 {semantics['form_correct']}/{semantics['form_total']}이다. 전체 후보 설명 {interpretation['all_candidate_explanations']}개의 상태 분포는 `{json.dumps(interpretation['all_candidate_state_counts'], ensure_ascii=False)}`이다. 필터의 정답 문서 없음 {semantics['filter_gold_absent']}건과 정답 설명 누락 {semantics['filter_gold_unavailable']}건을 구분했다.", "",
        f"근거 검사 적용 질의는 {evidence['applicable_tasks']}개이며 적용 이유는 `{json.dumps(evidence['applicable_by_basis'], ensure_ascii=False)}`이다. 실제 추출 target_terms의 같은 소유자 최장 별칭 대조는 `{json.dumps(evidence['focus_status_counts'], ensure_ascii=False)}`이다. 넓은 focus_text나 정답 적중으로 잘못 추출한 target_terms를 보정하지 않는다.", "",
        f"실제 사용 근거 상태는 `{json.dumps(evidence['used_evidence_counts'], ensure_ascii=False)}`이다. 정답 문서 내부 다른 업무 근거를 사용한 질의는 {evidence['gold_wrong_evidence_tasks']}개다. 정답 참조 근거가 존재하는 질의 {evidence['gold_reference_evidence_tasks']}개 중 맞는 대상 근거를 사용한 질의는 {evidence['gold_correct_evidence_tasks']}개다.", "",
        f"상태 방향 대조는 `{json.dumps(evidence['polarity_counts'], ensure_ascii=False)}`이다. 정답 근거의 선언 상태 일치 질의 {evidence['gold_polarity_matched_tasks']}개·불일치 질의 {evidence['gold_polarity_mismatched_tasks']}개이며 같은 질의가 두 집계에 들어갈 수 있다. 원문·같은 속성·업무가 확인된 인용에서만 선언값과 참조 상태를 대조했다.", "",
        f"정답 문서 없음 {evidence['gold_absent_tasks']}개, 정답 설명 누락 {evidence['gold_explanation_unavailable_tasks']}개, 가용 정답 설명에서 사용 근거 없음 {evidence['gold_no_evidence_tasks']}개다. 설명 누락과 근거 없음은 복수 정답에서 겹칠 수 있으므로 분할 합계로 해석하지 않는다. 근거 미사용은 성공으로 세지 않는다.", "",
        f"채널 중복 {heldout['evidence_interpretation']['duplicates_removed_within_document']}개를 같은 문서의 정규화 인용 기준으로 제거했다. 제외 근거는 사용 근거로 집계하지 않았다. 승인/완료 확인 질문과 조건 질문, 다른 유형에서 실제 상태 근거가 나온 경우까지 검사했다.", "",
        "여섯 호출 순열·각 소유자 12개 후보·원질문/limit=20·v1·동일 메타데이터/추출문·고정 시계·사용량과 SQLite를 대조했다. SQLite는 mode=ro&immutable=1, query_only로 읽었으며 DB 해시는 읽기 전후 동일한지 검사했다. PDF 추출·토큰 순서·원문 비공백 문자·메타데이터·검토 질의 보존도 검사했다.", "",
        f"코드 {counts['code_files']}개·입력(authoring/bundle/annotations) {counts['input_files']}개·원출력 {counts['raw_files']}개·이전 자료 {counts['prior_files']:,}개의 경로 집합·SHA-256·바이트 수를 대조했다. 코드 동결 → 첫 열람 기록 → 입력 동결 → 단일 시도 선점 → 실행 → 원출력 동결의 엄격한 시각 순서를 검사하고 감사 뒤 원장을 다시 대조했다.", "",
        "task-focus는 JSON 포장이 아니라 전체 rows를 대조했다. raw 질의의 queries 포장과 reviewed의 rows 포장은 내용 변경과 구분했다. 원질의와 검토본의 실제 변경은 기록된 gold QA 변경과 대조했다.", "",
        f"개발 dev-01과 dev-02 원출력은 모두 남겨 대조했다. form 정확도는 {development['dev-01']['semantic_diagnostics']['form_correct']}/30 → {development['dev-02']['semantic_diagnostics']['form_correct']}/30, 업무 오연결 근거는 {development['dev-01']['evidence_diagnostics']['used_evidence_counts']['wrong_target']} → {development['dev-02']['evidence_diagnostics']['used_evidence_counts']['wrong_target']}개다. 두 개발 실행의 본문·기존 메타데이터 원응답은 이전 01 holdout과 같다.", "",
        "dev-02의 legacy wrong_target_supported=1(X016/W031)은 실제 다른 업무 오연결 수가 아니다. W031의 9월 9일 문장은 같은 출하대 조명 업무의 미완료 근거지만 9월 16일 자료 요구를 충족하지 않는 non-gold다. 업무·상태 근거의 일치와 날짜·문서 정답을 구분했다.", "",
        "family_id는 service fixture에 적재되며 검색 계산에는 사용하지 않는 것으로 기록되어 있다. 메타데이터 작성자의 documents 파일만 열람하고 catalog·질의·코드·결과를 열람하지 않았다는 기록을 대조했다. 역할 분리·사전 미열람·단 한 번 실행은 기록에 의한 확인이며 OS 격리 증명이 아니다.", "",
        f"참조 {counts['reference_entries']}개·질문 72개의 검토와 자동 대조는 모든 의미의 보증이 아니다. 독립 감사 통과, 검색 적중, 질문 대상 이해, 원문 근거의 업무 일치, 선언 상태와 참조의 일치는 각각 다른 결론이다. 생략·전체/부분 범위·시간·수량·주석 완전성은 제한으로 남는다.", "",
        f"저장된 이전 감사 시도는 {len(report['audit_attempt_history'])}회이며, 실패한 감사 시도가 있으면 최초 스크립트·로그·JSON·MD를 보존했다. 감사에서 검색/서비스/점수 함수는 호출하지 않았다.", "",
        "상세 검사·모든 근거 판정·실제 추출 대상·오연결·정답 내부 근거는 post-run-audit.json에 보존했다.", ""]
    if report["failures"]:
        rows += ["검사 실패:", ""] + ["- " + item["category"] + ": " + item["check"] for item in report["failures"]] + [""]
    with (ROOT / "reports/post-run-audit.md").open("x", encoding="utf8") as stream:
        stream.write("\n".join(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="Explicit release gate: audit sealed saved holdout only; does not run searches.")
    parser.add_argument("--self-check", action="store_true", help="Check only this auditor with invented examples; never read held-out content.")
    args = parser.parse_args()
    if args.self_check:
        if args.execute:
            parser.error("Self-check and released audit are separate invocations.")
        test(os.environ.get("PYTHONDONTWRITEBYTECODE") == "1" and sys.dont_write_bytecode, "audit_independence", "self-check bytecode writes disabled")
        prepared = self_checks()
        prepared.update(prepared_at_utc=datetime.now(timezone.utc).isoformat(), auditor_script_sha256=sha(Path(__file__)))
        dump_new(ROOT / "reports/post-run-audit-preparation.json", prepared)
        print(json.dumps(prepared, ensure_ascii=False), flush=True)
        raise SystemExit(0 if prepared["passed"] else 1)
    if not args.execute:
        parser.error("Preparation only. Pass --execute only after parent release and raw-output sealing.")
    if not (ROOT / "reports/raw-output-manifest.json").is_file():
        raise SystemExit("No sealed raw-output manifest; audit is not released.")
    for output_name in ("post-run-audit.json", "post-run-audit.md"):
        if (ROOT / "reports" / output_name).exists():
            raise SystemExit("Refusing to overwrite " + output_name)
    initial = ROOT / "reports/post-run-audit-initial.py"
    if not initial.exists():
        with initial.open("xb") as stream:
            stream.write(Path(__file__).read_bytes())
    attempts = sorted((ROOT / "reports").glob("post-run-audit-attempt-*.json"))
    attempt_path = ROOT / "reports" / f"post-run-audit-attempt-{len(attempts) + 1:02d}.json"
    attempt = {"started_at_utc": datetime.now(timezone.utc).isoformat(), "script_sha256": sha(Path(__file__)), "service_calls": 0, "search_reexecution": False}
    try:
        exit_code = main()
        attempt.update(exit_code=exit_code, failures=len(FAILURES))
    except Exception:
        attempt.update(exit_code=2, traceback=traceback.format_exc(), checks_by_category=dict(CHECKS), failures=FAILURES)
        exception_report = {"passed": False, "failures": [*FAILURES, {"category": "audit_harness_exception", "check": "audit execution completed", "detail": attempt["traceback"]}],
            "service_calls": 0, "scoring_calls": 0, "checks": sum(CHECKS.values()), "checks_by_category": dict(CHECKS),
            "counts": {}, "auditor_script_sha256": sha(Path(__file__)), "completed_at_utc": datetime.now(timezone.utc).isoformat()}
        if not (ROOT / "reports/post-run-audit.json").exists():
            dump_new(ROOT / "reports/post-run-audit.json", exception_report)
        if not (ROOT / "reports/post-run-audit.md").exists():
            with (ROOT / "reports/post-run-audit.md").open("x", encoding="utf8") as stream:
                stream.write("# 저장 결과 독립 감사\n\n감사 스크립트 실행 중 오류로 완료하지 못했다. 서비스·검색·점수 호출은 0회다. 최초 스크립트·실패 JSON·시도 로그를 보존한다.\n\n```text\n" + attempt["traceback"] + "```\n")
        traceback.print_exc()
        exit_code = 2
    attempt["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
    dump_new(attempt_path, attempt)
    raise SystemExit(exit_code)
