"""Collect the authorized C03 development observations exactly once.

Reads only the completed execution directory and frozen evaluation inputs. No
model, runner, adoption, delivery, repair, or semantic reviewer is invoked.
Writes analysis/metrics.json and docs/judgment-comparison.md exclusively.
Run through scripts/run-recorded.py after execution/summary.json exists so the
invocation, including a failure, has its own preserved record.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
CLIENT_DATE = "2026-11-28"
ZONE = "Asia/Seoul"
CASE_IDS = [f"C03-D{i:02}" for i in range(1, 13)]
COMPLETIONS = [f"F01-C{i:02}" for i in range(1, 7)]
PRIMARY_FIELDS = ["scope", *COMPLETIONS[:4], "decision", "next_action", "all_completion_met"]
FULL_FIELDS = ["scope", *COMPLETIONS, "decision", "next_action", "all_completion_met"]
STATUSES = ["passed", "failed", "unavailable", "not_run"]
TOKEN_FIELDS = {
    "input_tokens": "inputTokens",
    "output_tokens": "outputTokens",
    "cached_input_tokens": "cachedInputTokens",
    "cache_write_input_tokens": "cacheWriteInputTokens",
    "reasoning_output_tokens": "reasoningOutputTokens",
    "total_tokens": "totalTokens",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def obj(value):
    return value if isinstance(value, dict) else {}


def arr(value):
    return value if isinstance(value, list) else []


def numeric(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def unique(values):
    seen, result = set(), []
    for value in values:
        key = canonical(value)
        if key not in seen:
            seen.add(key)
            result.append(value)
    return result


def observed_total(values, denominator=36):
    known = [value for value in values if numeric(value)]
    return {
        "observed_sum": sum(known) if known else None,
        "known_observations": len(known),
        "unknown_planned_slots": denominator - len(known),
        "denominator": denominator,
    }


def hash_agreement(actual, claims):
    missing = [key for key, value in claims.items() if value is None]
    mismatches = [key for key, value in claims.items() if value is not None and value != actual]
    return {
        "actual_sha256": actual,
        "claims": claims,
        "missing_claims": missing,
        "mismatches": mismatches,
        "status": "failed" if mismatches else "unavailable" if actual is None or missing else "passed",
    }


def index_summary(rows, expected_ids):
    by_id, invalid = {}, []
    for index, row in enumerate(arr(rows)):
        rid = obj(row).get("replay_id")
        if not isinstance(rid, str):
            invalid.append({"index": index, "value": row})
        else:
            by_id.setdefault(rid, []).append(row)
    return {
        "by_id": by_id,
        "missing_ids": [rid for rid in expected_ids if rid not in by_id],
        "duplicate_ids": [rid for rid, values in by_id.items() if len(values) != 1],
        "unexpected_ids": [rid for rid in by_id if rid not in expected_ids],
        "invalid_rows": invalid,
    }


def expected_fields(checkpoint):
    checkpoint = obj(checkpoint)
    fields = {name: checkpoint.get(name) for name in ["scope", "decision", "next_action", "all_completion_met"]}
    exact = obj(checkpoint.get("completion_results"))
    for cid in COMPLETIONS:
        if cid in exact:
            fields[cid] = exact[cid]
        elif cid in arr(checkpoint.get("must_met")) or checkpoint.get("all_completion_met") is True:
            fields[cid] = "met"
        elif cid in arr(checkpoint.get("must_not_met")):
            fields[cid] = ["not_met", "undetermined"]
        else:
            fields[cid] = None  # Deliberately not fixed by the approved checkpoint.
    return fields


def extract_output(output):
    output = obj(output)
    entries = {cid: [] for cid in COMPLETIONS}
    issues = []
    for index, completion in enumerate(arr(output.get("completion"))):
        row = obj(completion)
        cid = row.get("id")
        if cid in entries:
            entries[cid].append({"output_ref": f"/completion/{index}", **row})
        else:
            issues.append(f"Unknown or malformed completion at /completion/{index}")
    values = {}
    for cid, matches in entries.items():
        values[cid] = matches[0].get("result") if len(matches) == 1 else None
        if len(matches) != 1:
            issues.append(f"{cid}: expected one row, observed {len(matches)}")
        elif values[cid] not in ("met", "not_met", "undetermined"):
            issues.append(f"{cid}: invalid completion result")
    complete = not issues and len(arr(output.get("completion"))) == 6
    fields = {
        "scope": obj(output.get("scope")).get("status"),
        "completion": values,
        "completion_entries": entries,
        "completion_issues": issues,
        "decision": obj(output.get("decision")).get("status"),
        "next_action": obj(output.get("next_action")).get("type"),
        "all_completion_met": all(value == "met" for value in values.values()) if complete else None,
        "c03": entries["F01-C03"][0] if len(entries["F01-C03"]) == 1 else None,
        "questions": output.get("questions") if isinstance(output.get("questions"), list) else None,
        "expected_result": obj(output.get("summary")).get("expected_result"),
        "done_criteria": obj(output.get("summary")).get("done_criteria"),
    }
    flattened = {**fields, **values}
    available = (
        complete and fields["scope"] in ("supported", "unclear", "unsupported")
        and fields["decision"] in ("clarifying", "waiting_user", "ready_for_review", "on_hold", "out_of_scope", "cancelled")
        and fields["next_action"] in ("ask_user", "wait", "handoff", "hold", "close")
    )
    fields["primary_vector_available"] = available
    fields["primary_vector"] = {name: flattened[name] for name in PRIMARY_FIELDS} if available else None
    fields["full_vector"] = {name: flattened[name] for name in FULL_FIELDS} if available else None
    return fields


def case_consistency(rows):
    all_three = len(rows) == 3 and all(row["observed_output"] for row in rows)
    input_hashes = [row["input_sha256"] for row in rows]
    same_input = (all_three and all(input_hashes) and len(set(input_hashes)) == 1
                  and all(row["hash_verification"]["input"]["status"] == "passed" for row in rows))
    vectors = [row["fields"]["primary_vector"] for row in rows]
    full = [row["fields"]["full_vector"] for row in rows]
    hashes = [row["output_sha256"] for row in rows]
    available = same_input and all(value is not None for value in vectors)
    primary_same = available and len(unique(vectors)) == 1
    full_same = available and len(unique(full)) == 1
    matches = all_three and all(row["fixed_field_status"] == "passed" for row in rows)
    return {
        "planned_repetitions": 3,
        "observed_repetitions": sum(row["observed_output"] for row in rows),
        "same_input_bytes_verified": same_input,
        "complete_primary_vectors": sum(value is not None for value in vectors),
        "primary_vector_variants": unique([value for value in vectors if value is not None]),
        "primary_vector_consistent": primary_same,
        "full_vector_variants": unique([value for value in full if value is not None]),
        "full_vector_consistent": full_same,
        "completion_variation": {
            cid: unique([row["fields"]["completion"][cid] for row in rows]) for cid in COMPLETIONS
        },
        "literal_raw_output_hashes": hashes,
        "literal_raw_outputs_identical": all_three and all(hashes) and len(set(hashes)) == 1,
        "all_fixed_fields_match": matches,
        "development_unit_consistent": primary_same and matches,
    }


def observation_status(started, observed, summary_rows):
    if observed:
        return "observed"
    if started:
        return "unavailable"
    if len(summary_rows) == 1 and obj(summary_rows[0]).get("started") is False:
        return "not_run"
    return "unavailable"


class Artifacts:
    """Read and hash each artifact once; invalid/missing artifacts remain visible."""

    def __init__(self, root):
        self.root = root.resolve()
        self.cache = {}

    def path(self, reference):
        path = Path(reference)
        path = (self.root / path).resolve() if not path.is_absolute() else path.resolve()
        if not path.is_relative_to(self.root) or path == self.root:
            raise ValueError(f"Artifact reference leaves evaluation root: {reference}")
        return path

    def read(self, reference, parse_json=False, required=False):
        try:
            path = self.path(reference)
            ref = path.relative_to(self.root).as_posix()
        except (ValueError, OSError, TypeError) as error:
            return {"ref": str(reference), "exists": False, "error": str(error), "raw": None, "json": None, "sha256": None}
        if ref not in self.cache:
            item = {"ref": ref, "exists": path.is_file(), "error": None, "raw": None, "json": None, "sha256": None}
            if item["exists"]:
                try:
                    item["raw"] = path.read_bytes()
                    item["sha256"] = digest(item["raw"])
                except OSError as error:
                    item["error"] = str(error)
            self.cache[ref] = item
        item = self.cache[ref]
        if required and not item["exists"]:
            item["error"] = "Required artifact is missing"
        if parse_json and item["raw"] is not None and not item.get("json_attempted"):
            item["json_attempted"] = True
            try:
                item["json"] = json.loads(item["raw"].decode("utf-8"))
            except (UnicodeError, ValueError) as error:
                item["json_error"] = str(error)
        return item

    def inventory(self):
        return [
            {key: value for key, value in item.items() if key not in ("raw", "json", "json_attempted")}
            for _, item in sorted(self.cache.items()) if item["exists"] or item["error"]
        ]


def source_evidence(input_value, refs):
    sources = arr(obj(input_value).get("sources"))
    result = []
    for reference in arr(refs):
        ref = obj(reference)
        matches = [(index, source) for index, source in enumerate(sources)
                   if obj(source).get("id") == ref.get("source_id")]
        valid_bounds = (type(ref.get("line_start")) is int and type(ref.get("line_end")) is int
                        and 0 < ref["line_start"] <= ref["line_end"])
        evidence = {"ref": reference, "exists": False, "source_pointer": None, "source_kind": None, "lines": []}
        if len(matches) == 1 and valid_bounds:
            index, source = matches[0]
            lines = [line for line in arr(source.get("lines")) if type(obj(line).get("n")) is int
                     and ref["line_start"] <= line["n"] <= ref["line_end"]]
            numbers = [line["n"] for line in lines]
            evidence.update({
                "exists": numbers == list(range(ref["line_start"], ref["line_end"] + 1)),
                "source_pointer": f"/sources/{index}", "source_kind": source.get("kind"), "lines": lines,
            })
        result.append(evidence)
    return result


def recorded_status(report, result, summary, key, started, observed):
    actual = obj(report).get("status")
    if actual in STATUSES:
        return actual
    # Status metadata is retained independently, but absent real reports never
    # become verified passed from a summary label.
    for source in [result, summary]:
        value = obj(source).get(key)
        if value in STATUSES:
            return value
    return "unavailable" if started or observed else "not_run"


def read_jsonl(item):
    rows, errors = [], []
    if item["raw"] is None:
        return rows, ["JSONL artifact unavailable"]
    try:
        text = item["raw"].decode("utf-8")
    except UnicodeError as error:
        return rows, [str(error)]
    for line_no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except ValueError as error:
            errors.append(f"Line {line_no}: {error}")
    return rows, errors


def collect_slot(store, slot, summary_rows):
    rid = slot["replay_id"]
    prefix = f"execution/{rid}"
    summary = summary_rows[0] if len(summary_rows) == 1 else {}
    errors, warnings = [], []
    if len(summary_rows) != 1:
        errors.append(f"Expected one summary row; observed {len(summary_rows)}")
    planned = store.read(slot["input_ref"], parse_json=True, required=True)
    private = store.read(slot["private_ref"], parse_json=True, required=True)
    checkpoint = obj(private["json"]).get("checkpoint")
    result_file = store.read(f"{prefix}/result.json", parse_json=True)
    result = obj(result_file["json"])
    failure_file = store.read(f"{prefix}/runner-failure.json", parse_json=True)
    failure = obj(failure_file["json"])
    actual_input = store.read(f"{prefix}/input.raw.json", parse_json=True)
    actual_output = store.read(f"{prefix}/output.raw.json", parse_json=True)
    transport_input = store.read(f"{prefix}/transport/input.raw.json", parse_json=True)
    transport_output = store.read(f"{prefix}/transport/output.raw.json", parse_json=True)
    transport_file = store.read(f"{prefix}/transport/transport.json", parse_json=True)
    cancelled_file = store.read(f"{prefix}/transport/transport-cancelled-after-write.json", parse_json=True)
    transport = obj(cancelled_file["json"]) or obj(transport_file["json"]) or obj(result.get("transport"))
    transport_ref = cancelled_file["ref"] if cancelled_file["exists"] else transport_file["ref"]
    params_file = store.read(f"{prefix}/transport/thread-params.json", parse_json=True)
    invocation_file = store.read(f"{prefix}/transport/invocation.json", parse_json=True)
    params, invocation = obj(params_file["json"]), obj(invocation_file["json"])
    validation_file = store.read(f"{prefix}/input-validation.json", parse_json=True)
    started = summary.get("started") is True or result.get("started") is True or numeric(transport.get("spawn_count")) and transport["spawn_count"] > 0
    observed = actual_output["raw"] is not None or transport_output["raw"] is not None
    observation = observation_status(started, observed, summary_rows)
    output_file = actual_output if actual_output["raw"] is not None else transport_output
    input_file = actual_input if actual_input["raw"] is not None else transport_input
    output = output_file["json"]
    fields = extract_output(output)
    if observed and not actual_output["exists"]:
        errors.append("Canonical raw output missing; transport raw output is preserved separately, not repaired")
    if (started or observed) and not result_file["exists"]:
        errors.append("Started/observed slot lacks result.json")
    if (started or observed) and input_file["raw"] is None:
        errors.append("Started/observed slot lacks actual raw input")
    if summary.get("observed") is True and not observed:
        errors.append("Summary claims an observed output, but no raw output exists")
    if summary.get("observed") is False and observed:
        errors.append("Actual raw output exists but summary marks observed=false")
    if started and summary.get("started") is False:
        errors.append("Transport/result activity disagrees with summary started=false")
    for item in [planned, private, result_file, failure_file, actual_input, actual_output,
                 transport_input, transport_output, transport_file, cancelled_file, params_file,
                 invocation_file, validation_file]:
        if item.get("error"):
            errors.append(f"{item['ref']}: {item['error']}")
        if item.get("json_error"):
            # An invalid raw F01 output is an observed quality failure, not
            # automatically a corrupted evidence package.
            (warnings if item in [actual_output, transport_output] else errors).append(
                f"{item['ref']}: JSON parse error: {item['json_error']}")
    for source in [summary, result]:
        if source.get("replay_id") not in (None, rid):
            errors.append("Result/summary replay identity disagrees with scheduled replay ID")
        if source.get("result_ref"):
            reference = store.read(source["result_ref"], parse_json=True, required=True)
            if reference["sha256"] != result_file["sha256"]:
                errors.append("result_ref does not identify the canonical result bytes")
    if obj(checkpoint).get("checkpoint_id") != slot["case_id"]:
        errors.append("Private checkpoint identity disagrees with scheduled case ID")
    auto = obj(result.get("automatic_report"))
    expectation = obj(result.get("expectation_report"))
    input_claims = {"plan": slot.get("input_sha256"), "planned_input": planned["sha256"]}
    if summary:
        input_claims["summary"] = summary.get("input_sha256")
    if result:
        input_claims["result"] = result.get("input_sha256")
    if input_file["raw"] is not None:
        input_claims["actual_input"] = input_file["sha256"]
    if transport_input["raw"] is not None:
        input_claims["transport_input"] = transport_input["sha256"]
    if auto:
        input_claims["automatic_report"] = auto.get("input_sha256")
    if invocation:
        input_claims["invocation"] = invocation.get("input_sha256")
    if validation_file["json"]:
        input_claims["input_validation"] = obj(validation_file["json"]).get("input_sha256")
    input_hash = hash_agreement(planned["sha256"], input_claims)
    output_claims = {}
    if observed:
        if summary:
            output_claims["summary"] = summary.get("output_sha256")
        if result:
            output_claims["result"] = result.get("output_sha256")
        if auto:
            output_claims["automatic_report"] = auto.get("output_sha256")
        if transport:
            output_claims["transport"] = transport.get("output_sha256")
        if actual_output["raw"] is not None:
            output_claims["canonical_output"] = actual_output["sha256"]
        if transport_output["raw"] is not None:
            output_claims["transport_output"] = transport_output["sha256"]
    output_hash = hash_agreement(output_file["sha256"], output_claims)
    for kind, agreement in [("input", input_hash), ("output", output_hash)]:
        if agreement["mismatches"]:
            errors.append(f"{kind} SHA disagreement: {', '.join(agreement['mismatches'])}")
        if (kind == "input" or observed) and agreement["missing_claims"]:
            errors.append(f"{kind} SHA claims unavailable: {', '.join(agreement['missing_claims'])}")
    if observed and not auto:
        errors.append("Observed raw output lacks the actual automatic report")
    if observed and not expectation:
        errors.append("Observed raw output lacks the actual expectation report")
    if auto:
        if obj(auto.get("adoption")).get("accepted") is not False:
            errors.append("Automatic report does not record adoption.accepted=false")
        if obj(auto.get("handoff")).get("eligible") is not False:
            errors.append("Automatic report does not record handoff.eligible=false")
    for field in ["automatic_status", "expectation_status", "transport_status", "started", "observed", "output_sha256"]:
        if field in summary and field in result and summary[field] != result[field]:
            errors.append(f"Summary/result disagreement: {field}")
    for key, report in [("automatic_status", obj(auto.get("automatic"))), ("expectation_status", expectation)]:
        for source_name, source in [("summary", summary), ("result", result)]:
            if report and source.get(key) != report.get("status"):
                errors.append(f"{source_name}.{key} disagrees with the actual report")
    for name, source in [("summary", summary), ("result", result)]:
        if source and source.get("user_final_semantic") != "not_run":
            errors.append(f"{name}.user_final_semantic must remain not_run")
    automatic_status = recorded_status(obj(auto.get("automatic")), result, summary, "automatic_status", started or observation == "unavailable", observed)
    expectation_status = recorded_status(expectation, result, summary, "expectation_status", started or observation == "unavailable", observed)
    sent_file = store.read(f"{prefix}/transport/stdin.raw.jsonl")
    sent, sent_errors = read_jsonl(sent_file) if sent_file["exists"] else ([], [])
    threads = [row for row in sent if obj(row).get("method") == "thread/start"]
    turns = [row for row in sent if obj(row).get("method") == "turn/start"]
    if started and not sent_file["exists"]:
        errors.append("Started slot lacks recorded protocol requests")
    errors.extend(f"stdin.raw.jsonl: {error}" for error in sent_errors)
    if len(threads) == 1 and obj(threads[0]).get("params") != params:
        errors.append("Recorded thread/start parameters differ from thread-params.json")
    sent_inputs = []
    for turn in turns:
        payload = arr(obj(obj(turn).get("params")).get("input"))
        text_items = [item.get("text") for item in payload if isinstance(item, dict) and item.get("type") == "text"]
        matched = len(payload) == 1 and len(text_items) == 1 and isinstance(text_items[0], str) and text_items[0].encode("utf-8") == input_file["raw"]
        sent_inputs.append(matched)
    if turns and not all(sent_inputs):
        errors.append("turn/start input differs from exact persisted input bytes")
    effective = {key: transport.get("effective_" + key) for key in ["model", "effort", "service_tier"]}
    requested = {"model": params.get("model"), "effort": obj(params.get("config")).get("model_reasoning_effort"), "service_tier": params.get("serviceTier")}
    for key, target in [("model", "gpt-6.2-astra"), ("effort", "xhigh"), ("service_tier", "default")]:
        if effective[key] is not None and effective[key] != target:
            errors.append(f"Effective {key} differs from fixed candidate: {effective[key]}")
        if requested[key] is not None and requested[key] != target:
            errors.append(f"Requested {key} differs from fixed candidate: {requested[key]}")
    raw_usage, normalized_usage = obj(transport.get("usage")), obj(result.get("usage"))
    tokens, token_sources = {}, {}
    for snake, camel in TOKEN_FIELDS.items():
        value = raw_usage.get(camel)
        source = f"{transport_ref}#/usage/{camel}"
        if not numeric(value):
            value = normalized_usage.get(snake)
            source = f"{result_file['ref']}#/usage/{snake}"
        tokens[snake] = value if numeric(value) else None
        token_sources[snake] = source if numeric(value) else None
    tools = transport.get("tool_events")
    telemetry = {
        "effective": effective, "requested": requested,
        "thread_id": transport.get("thread_id"), "turn_id": transport.get("turn_id"),
        "ephemeral": params.get("ephemeral"), "allow_provider_model_fallback": params.get("allowProviderModelFallback"),
        "thread_start_count": len(threads) if sent_file["exists"] else None,
        "turn_start_count": len(turns) if sent_file["exists"] else None,
        "turn_inputs_match": sent_inputs,
        "spawn_count": transport.get("spawn_count"),
        "actual_model_calls": transport.get("actual_model_calls"),
        "tool_event_count": len(tools) if isinstance(tools, list) else None,
        "tool_events": tools, "automatic_retries": transport.get("automatic_retries"),
        "actual_adoptions": result.get("actual_adoptions"),
        "actual_deliveries": result.get("actual_deliveries"),
        "actual_handoffs": result.get("actual_handoffs"),
        "transport_status": transport.get("status"),
        "transport_error": transport.get("error"),
        "elapsed_ms": transport.get("elapsed_ms"),
        "warning_count": len(arr(transport.get("warnings"))) if "warnings" in transport else None,
        "warnings": transport.get("warnings"),
        "tokens": tokens, "token_sources": token_sources, "usage_source": transport.get("usage_source"),
        "usage_unavailable_reason": transport.get("usage_unavailable_reason"),
    }
    for name in ["actual_adoptions", "actual_deliveries", "actual_handoffs", "automatic_retries", "tool_event_count"]:
        if numeric(telemetry[name]) and telemetry[name] != 0:
            errors.append(f"Nonzero observation outside snapshot-only policy: {name}={telemetry[name]}")
    transport_status = result.get("transport_status", summary.get("transport_status"))
    if transport_status is None:
        transport_status = transport.get("status", "not_run" if observation == "not_run" else "unavailable")
    return {
        "replay_id": rid, "case_id": slot["case_id"], "repetition": slot["repetition"],
        "summary_presence": "present" if len(summary_rows) == 1 else "missing" if not summary_rows else "duplicate",
        "summary_rows": summary_rows, "started": started, "observed_output": observed,
        "observation_status": observation,
        "transport_status": transport_status,
        "automatic_status": automatic_status, "expectation_status": expectation_status,
        "automatic_report": result.get("automatic_report"), "expectation_report": result.get("expectation_report"),
        "automatic_checks": obj(auto.get("automatic")).get("checks"),
        "automatic_failed_or_unavailable_checks": [
            check for check in arr(obj(auto.get("automatic")).get("checks"))
            if obj(check).get("result") in ("failed", "unavailable")
        ],
        "expectation_errors": {key: expectation.get(key) for key in ["definition_errors", "output_errors", "mismatches"]},
        "expected_checkpoint": checkpoint, "expected_fields": expected_fields(checkpoint),
        "fields": fields, "input_sha256": input_file["sha256"], "planned_input_sha256": planned["sha256"],
        "output_sha256": output_file["sha256"],
        "input_ref": input_file["ref"] if input_file["exists"] else None,
        "output_ref": output_file["ref"] if output_file["exists"] else None,
        "result_ref": result_file["ref"] if result_file["exists"] else None,
        "private_ref": private["ref"],
        "hash_verification": {"input": input_hash, "output": output_hash},
        "output_parse_error": output_file.get("json_error"),
        "c03_source_evidence": source_evidence(input_file["json"], obj(fields["c03"]).get("refs")),
        "telemetry": telemetry,
        "failure": {
            "summary_error": summary.get("error"), "result_error": result.get("error"),
            "recording_error": summary.get("recording_error", result.get("recording_error")),
            "output_read_error": summary.get("output_read_error", result.get("output_read_error")),
            "failure_record": failure_file["ref"] if failure else None,
            "failure_record_contents": failure or None,
        },
        "integrity_errors": errors, "warnings": warnings,
        "semantic_review_status": "not_assessed_by_collector", "user_final_status": "not_run",
        "_parsed_output": output,
    }


def compare_expectations(rows, root):
    """Use the existing pure comparator; never duplicate its shape definition."""
    payload = [{"replay_id": row["replay_id"], "checkpoint": row["expected_checkpoint"],
                "output": row["_parsed_output"]} for row in rows]
    try:
        completed = subprocess.run(
            ["node", str(Path(__file__).with_name("compare_observations.mjs"))],
            input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=root, check=False,
        )
        if completed.returncode:
            raise RuntimeError(completed.stderr.decode("utf-8", errors="replace"))
        values = json.loads(completed.stdout.decode("utf-8"))
        if not isinstance(values, list) or [obj(value).get("replay_id") for value in values] != [row["replay_id"] for row in rows]:
            raise RuntimeError("Comparator returned unexpected replay identities")
        return {value["replay_id"]: value["report"] for value in values}, None
    except (OSError, ValueError, RuntimeError) as error:
        return {}, str(error)


def finish_comparisons(rows, reports, comparator_error):
    compare_keys = ["checkpoint_id", "status", "checks", "mismatches", "definition_errors", "output_errors"]
    for row in rows:
        fresh = reports.get(row["replay_id"])
        recorded = obj(row["expectation_report"])
        row["recomputed_expectation_report"] = fresh
        row["comparison_error"] = comparator_error
        if comparator_error:
            row["integrity_errors"].append(f"Expectation comparison unavailable: {comparator_error}")
        if row["observed_output"] and recorded and fresh:
            if any(recorded.get(key) != fresh.get(key) for key in compare_keys):
                row["integrity_errors"].append("Recorded expectation report differs from recomputation")
        if obj(fresh).get("definition_errors"):
            row["integrity_errors"].append("Checkpoint definition unavailable")
        row["integrity_status"] = "failed" if row["integrity_errors"] else "passed"
        if not row["observed_output"]:
            fixed = "not_run" if row["observation_status"] == "not_run" else "unavailable"
        elif row["integrity_errors"] or fresh is None:
            fixed = "unavailable"
        else:
            fixed = fresh["status"]
        row["fixed_field_status"] = fixed
        row["verified_automatic_status"] = (
            row["automatic_status"] if row["integrity_status"] == "passed" and row["automatic_report"]
            else "not_run" if row["observation_status"] == "not_run" else "unavailable"
        )
        # Keep original failed/unavailable statuses separately; never relabel them
        # as passed because a new computation or a later semantic opinion differs.
        row["primary_field_comparisons"] = []
        actual = {**row["fields"], **row["fields"]["completion"]}
        shape_available = fresh is not None and not fresh.get("definition_errors") and not fresh.get("output_errors")
        for name in FULL_FIELDS:
            expected = row["expected_fields"][name]
            matches = actual[name] in expected if isinstance(expected, list) else actual[name] == expected
            status = "not_fixed" if expected is None else "passed" if shape_available and matches else "failed" if shape_available else "not_run" if row["observation_status"] == "not_run" else "unavailable"
            row["primary_field_comparisons"].append({"field": name, "expected": expected, "actual": actual[name], "status": status})
        del row["_parsed_output"]


def validate_plan(plan):
    errors = []
    schedule = arr(plan.get("schedule"))
    if plan.get("planned_outputs") != 36 or len(schedule) != 36 or plan.get("repeats_per_case") != 3:
        errors.append("The fixed plan must have 36 slots, 12 cases and 3 repetitions")
    if sorted(arr(plan.get("case_ids"))) != CASE_IDS:
        errors.append("The fixed plan must contain exactly C03-D01 through C03-D12")
    seen = {}
    for row in schedule:
        slot = obj(row)
        key = (slot.get("case_id"), slot.get("repetition"))
        seen.setdefault(key, []).append(slot)
    canonical_schedule = []
    for cid in CASE_IDS:
        for repetition in range(1, 4):
            matches = seen.get((cid, repetition), [])
            if len(matches) != 1:
                errors.append(f"{cid}/R{repetition}: expected exactly one plan slot")
                slot = {"case_id": cid, "repetition": repetition, "input_ref": f"data/inputs/{cid}.json",
                        "private_ref": f"data/private/{cid}.json", "input_sha256": None}
            else:
                slot = dict(matches[0])
            expected_id = f"DEV-{cid}-R{repetition}-T001"
            if slot.get("replay_id") != expected_id:
                errors.append(f"{cid}/R{repetition}: invalid replay ID")
            slot["replay_id"] = expected_id
            canonical_schedule.append(slot)
    return canonical_schedule, errors


def status_counts(rows, field):
    counts = Counter(row[field] for row in rows)
    return {key: counts.get(key, 0) for key in STATUSES} | {key: value for key, value in counts.items() if key not in STATUSES}


def build_metrics(root=ROOT):
    root = Path(root).resolve()
    if not (root / "execution/summary.json").is_file():
        raise FileNotFoundError("execution/summary.json is missing; collection is not allowed before it exists")
    store = Artifacts(root)
    plan_file = store.read("data/replay-plan.json", parse_json=True, required=True)
    if not isinstance(plan_file["json"], dict):
        raise ValueError("The fixed replay plan cannot be read; no analysis outputs were written")
    plan = plan_file["json"]
    schedule, global_errors = validate_plan(plan)
    summary_file = store.read("execution/summary.json", parse_json=True, required=True)
    execution = obj(summary_file["json"])
    if summary_file.get("json_error") or not isinstance(summary_file["json"], dict):
        global_errors.append("execution/summary.json is unreadable or is not an object")
    if execution.get("planned") != 36:
        global_errors.append("Execution summary planned denominator is not 36")
    if not isinstance(execution.get("results"), list):
        global_errors.append("Execution summary results array is missing")
    index = index_summary(execution.get("results"), [slot["replay_id"] for slot in schedule])
    for key in ["missing_ids", "duplicate_ids", "unexpected_ids", "invalid_rows"]:
        if index[key]:
            global_errors.append(f"Summary {key}: {canonical(index[key])}")
    # Every actual result and both levels of raw input/output are inventoried,
    # including unexpected replay directories; none are hidden from the record.
    actual_paths = sorted(path for path in (root / "execution").rglob("*") if path.is_file()
                          and path.name in ["result.json", "input.raw.json", "output.raw.json", "runner-failure.json"])
    expected_replays = {slot["replay_id"] for slot in schedule}
    unexpected = []
    for path in actual_paths:
        item = store.read(path, parse_json=True)
        rel = path.relative_to(root).as_posix()
        if path.relative_to(root / "execution").parts[0] not in expected_replays:
            unexpected.append({"ref": rel, "sha256": item["sha256"], "parse_error": item.get("json_error"),
                               "record": item["json"] if path.name in ("result.json", "runner-failure.json") else None})
    if unexpected:
        global_errors.append("Unexpected actual artifacts exist outside the 36 planned replay directories")
    rows = [collect_slot(store, slot, index["by_id"].get(slot["replay_id"], [])) for slot in schedule]
    reports, comparator_error = compare_expectations(rows, root)
    finish_comparisons(rows, reports, comparator_error)
    if comparator_error:
        global_errors.append(f"Read-only expectation comparator unavailable: {comparator_error}")
    cases = []
    for cid in CASE_IDS:
        observations = sorted([row for row in rows if row["case_id"] == cid], key=lambda row: row["repetition"])
        expected = observations[0]["expected_fields"]
        if any(row["expected_fields"] != expected for row in observations):
            global_errors.append(f"{cid}: expectation changed across repetitions")
        table = []
        for field in FULL_FIELDS:
            entry = {"field": field, "expected": expected[field]}
            for row in observations:
                match = next(check for check in row["primary_field_comparisons"] if check["field"] == field)
                entry[f"R{row['repetition']}"] = {"value": match["actual"], "status": match["status"]}
            table.append(entry)
        cases.append({"case_id": cid, "expected_fields": expected, "field_comparison": table,
                      "replay_ids": [row["replay_id"] for row in observations],
                      **case_consistency(observations)})
    pairs = []
    for left, right in [("C03-D03", "C03-D04"), ("C03-D09", "C03-D10"), ("C03-D11", "C03-D12")]:
        selected = [row for row in rows if row["case_id"] in (left, right)]
        statuses = [row["fixed_field_status"] for row in selected]
        pair_status = "failed" if "failed" in statuses else "passed" if statuses.count("passed") == 6 else "not_run" if statuses.count("not_run") == 6 else "unavailable"
        pairs.append({"cases": [left, right], "planned_outputs": 6,
                      "expectation_matching_status": pair_status,
                      "matching_outputs": statuses.count("passed"),
                      "expected_C03": {cid: next(row["expected_fields"]["F01-C03"] for row in selected if row["case_id"] == cid) for cid in [left, right]},
                      "actual_C03": {cid: [row["fields"]["completion"]["F01-C03"] for row in selected if row["case_id"] == cid] for cid in [left, right]},
                      "per_output": [{"replay_id": row["replay_id"], "status": row["fixed_field_status"]} for row in selected],
                      "semantic_validity_status": "not_assessed_by_collector",
                      "limitation": "Field expectation matching only; source-to-meaning validity requires pending semantic review."})
    telemetry = [row["telemetry"] for row in rows]
    threads = [value["thread_id"] for value in telemetry if value["thread_id"] is not None]
    thread_counts = Counter(threads)
    duplicates = {key: value for key, value in thread_counts.items() if value > 1}
    if duplicates:
        global_errors.append("Duplicate thread IDs were observed")
    observed_summary = {
        "started_count": sum(row["started"] for row in rows),
        "observed": sum(row["observed_output"] for row in rows),
        "not_run": sum(row["observation_status"] == "not_run" for row in rows),
        "automatic": status_counts(rows, "automatic_status"),
        "expectation": status_counts(rows, "expectation_status"),
    }
    for key, value in observed_summary.items():
        if execution.get(key) != value:
            global_errors.append(f"Execution summary aggregate disagreement: {key}")
    for key in ["automatic_retries", "technical_retries", "actual_adoptions", "actual_deliveries", "actual_handoffs"]:
        if execution.get(key) != 0:
            global_errors.append(f"Execution summary {key} must record zero, observed {execution.get(key)!r}")
    if execution.get("user_final_semantic") != "not_run":
        global_errors.append("Execution summary user_final_semantic must remain not_run")
    provenance = {}
    for ref in ["data/replay-plan.json", "docs/semantic-review-rules.md", "evaluation/expectations.mjs",
                "candidate/src/contract.mjs", "analysis/collect_results.py", "analysis/compare_observations.mjs"]:
        item = store.read(ref, required=True)
        provenance[ref] = item["sha256"]
    immutable_path = root.parent.parent / "ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md"
    try:
        immutable = {"ref": str(immutable_path), "sha256": digest(immutable_path.read_bytes())}
    except OSError as error:
        immutable = {"ref": str(immutable_path), "sha256": None, "error": str(error)}
        global_errors.append("Immutable planning source unavailable")
    raw_consistent = sum(case["primary_vector_consistent"] for case in cases)
    fixed_pass = sum(row["fixed_field_status"] == "passed" for row in rows)
    auto_pass = sum(row["verified_automatic_status"] == "passed" for row in rows)
    integrity_pass = sum(row["integrity_status"] == "passed" for row in rows)
    return {
        "kind": "c03_a_development_observation_metrics",
        "date": CLIENT_DATE, "timezone": ZONE,
        "collected_at": datetime.now(timezone(timedelta(hours=9))).isoformat(),
        "candidate_id": plan.get("candidate_id"),
        "scope": "12 disclosed synthetic development inputs, three independent snapshots each; not independent final evaluation or a full conversation test.",
        "planned_outputs": 36, "planned_cases": 12, "repeats_per_case": 3,
        "observed_outputs": observed_summary["observed"],
        "started_outputs": observed_summary["started_count"],
        "not_run_outputs": sum(row["observation_status"] == "not_run" for row in rows),
        "started_without_raw_output": sum(row["started"] and not row["observed_output"] for row in rows),
        "observation_unavailable_outputs": sum(row["observation_status"] == "unavailable" for row in rows),
        "collection_status": "complete" if not global_errors and integrity_pass == 36 and observed_summary["observed"] == 36 else "incomplete",
        "global_errors": global_errors,
        "execution_summary_ref": summary_file["ref"], "execution_summary_sha256": summary_file["sha256"],
        "execution_summary": execution,
        "summary_index_issues": {key: value for key, value in index.items() if key != "by_id"},
        "unexpected_actual_artifacts": unexpected,
        "automatic_recorded": status_counts(rows, "automatic_status"),
        "automatic_verified": status_counts(rows, "verified_automatic_status"),
        "expectation_recorded": status_counts(rows, "expectation_status"),
        "fixed_field_accuracy": {"matched": fixed_pass, "denominator": 36, "counts": status_counts(rows, "fixed_field_status")},
        "primary_consistency": {
            "fields": PRIMARY_FIELDS, "consistent_cases": raw_consistent, "denominator": 12,
            "same_wrong_outputs_count_as_raw_consistency": True,
            "development_unit_consistent_cases": sum(case["development_unit_consistent"] for case in cases),
            "development_unit_consistency_met": raw_consistent == 12 and fixed_pass == 36,
        },
        "full_state_variation": {"fields": FULL_FIELDS, "consistent_cases": sum(case["full_vector_consistent"] for case in cases), "denominator": 12},
        "literal_raw_output_consistency": {"identical_byte_cases": sum(case["literal_raw_outputs_identical"] for case in cases), "denominator": 12, "method": "SHA-256 of literal unmodified raw output bytes; not state-vector consistency"},
        "automatic_structure_all_met": auto_pass == 36,
        "integrity": {"passed_outputs": integrity_pass, "denominator": 36, "source_hashes": provenance, "immutable_plan": immutable},
        "condition_pairs": pairs, "cases": cases, "observations": rows,
        "usage": {key: observed_total([value["tokens"][key] for value in telemetry]) for key in TOKEN_FIELDS},
        "usage_note": "Only observed token values are summed. Unknown usage remains null. No monetary cost is estimated. Reviewer usage is not included.",
        "telemetry": {
            "effective_models": unique([value["effective"]["model"] for value in telemetry]),
            "effective_efforts": unique([value["effective"]["effort"] for value in telemetry]),
            "effective_service_tiers": unique([value["effective"]["service_tier"] for value in telemetry]),
            "thread_ids": threads, "known_thread_ids": len(threads), "unique_thread_ids": len(thread_counts),
            "duplicate_thread_ids": duplicates,
            "fresh_thread_evidence_complete": len(threads) == 36 and not duplicates and all(value["ephemeral"] is True and value["thread_start_count"] == value["turn_start_count"] == 1 for value in telemetry),
            "counts": {key: observed_total([value[key] for value in telemetry]) for key in [
                "spawn_count", "actual_model_calls", "tool_event_count", "automatic_retries",
                "actual_adoptions", "actual_deliveries", "actual_handoffs", "warning_count",
            ]},
            "summary_recorded_counts": {key: execution.get(key) for key in [
                "automatic_retries", "technical_retries", "actual_adoptions", "actual_deliveries", "actual_handoffs",
                "transport_failed", "recording_failed",
            ]},
            "failure_outputs": [row["replay_id"] for row in rows if row["transport_status"] in ("failed", "cancelled") or any(row["failure"].values())],
            "actual_model_calls_note": "App Server process spawns and turn requests do not establish provider-side model-call count.",
        },
        "semantic_review": {
            "status": "not_assessed_by_collector", "assessment_ref": "analysis/semantic-metrics.json",
            "planned_unique_outputs": 36, "planned_review_units": 54, "planned_M_rows": 432,
            "observed_review_units": None, "observed_M_rows": None,
            "cross_review_cases": ["C03-D01", "C03-D04", "C03-D11"],
            "cross_reviewer_agreement_status": "not_assessed_by_collector",
            "user_final_status": "not_run",
            "note": "This deterministic collector does not read semantic drafts. Null counts mean not assessed here, not zero completed reviews. See the separate semantic-metrics record; user final judgment remains pending.",
        },
        "user_final_semantic": "not_run",
        "artifacts": store.inventory(),
    }


def cell(value, missing="미관측"):
    if value is None:
        return missing
    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)
    elif isinstance(value, bool):
        value = str(value).lower()
    return str(value).replace("|", "\\|").replace("\r", "").replace("\n", "<br>")


def render_markdown(metrics):
    m = metrics
    lines = [
        "# C03 A안 실제 출력 판단 대조표", "",
        f"{CLIENT_DATE} · {ZONE}. 후보 {m['candidate_id']}. 공개된 가상 개발 자료 12종 × 3회, 고정 분모 36개다.",
        "독립 최종 평가나 전체 대화·사용자 답변·상태 채택 시험이 아니다.",
        "**이 기계 집계는 의미 대조 초안을 읽지 않는다. AI 의미 결과는 [별도 대조표](semantic-comparison.md)를 따른다. 사용자 최종 의미 판단은 전부 not_run이며 이 문서는 의미 합격을 선언하지 않는다.**", "",
        f"- 실제 원출력: {m['observed_outputs']}/36. 시작: {m['started_outputs']}/36. 미실행: {m['not_run_outputs']}/36. 시작 후 원출력 없음: {m['started_without_raw_output']}/36.",
        f"- 실제 자동 보고서: {cell(m['automatic_recorded'])}. SHA/기록 대조를 포함한 확인 상태: {cell(m['automatic_verified'])}.",
        f"- 실제 기대 보고서: {cell(m['expectation_recorded'])}. 고정 기대 필드 확인: {m['fixed_field_accuracy']['matched']}/36.",
        f"- 동일 입력의 지정 상태 벡터 일치: {m['primary_consistency']['consistent_cases']}/12. 지정 필드 정확성까지 충족한 사례: {m['primary_consistency']['development_unit_consistent_cases']}/12.",
        f"- C01–C06 전체 벡터 일치: {m['full_state_variation']['consistent_cases']}/12. 원출력 바이트 SHA까지 동일: {m['literal_raw_output_consistency']['identical_byte_cases']}/12.", "",
        "지정 상태 벡터는 scope, C01–C04, decision, next_action, all_completion_met다. C01–C06은 배열 순서가 아닌 ID로 찾았다.",
        "같은 오답 3개도 원시 상태 일치에는 포함되지만 정확성에는 포함되지 않는다. C05/C06 변동은 아래 별도 열과 전체 벡터에 남긴다.",
        "상태 벡터 일치는 표현의 동일성이나 의미 정확성이 아니다. 원출력 SHA는 문장·공백까지 포함한 실제 바이트의 동일성을 뜻한다.",
        "질문 사례의 미고정 C05/C06은 새 정답을 만들지 않는다. unavailable·failed·not_run은 제외하지 않고 36개 분모에 남긴다.",
        "원 보고서 상태는 보존하며 증거 누락·SHA 불일치는 별도 integrity 오류로 기록한다. 자동 구조 통과는 의미 통과가 아니다.", "",
        "## 조건 변경 쌍", "",
        "| 쌍 | C03 기대 | C03 실제 R1/R2/R3 | 기대 필드 일치 | 원문 의미 타당성 |",
        "|---|---|---|---|---|",
    ]
    for pair in m["condition_pairs"]:
        lines.append(f"| {' / '.join(pair['cases'])} | {cell(pair['expected_C03'])} | {cell(pair['actual_C03'])} | {pair['expectation_matching_status']} ({pair['matching_outputs']}/6) | 이 집계에서는 미판정; 별도 의미 대조 참조 |")
    lines += ["", "상태가 달라졌다는 사실만으로 조건 변화가 타당하게 반영되었다고 판단하지 않는다. 위 표는 고정 기대 필드와의 일치만 나타낸다.", ""]
    by_id = {row["replay_id"]: row for row in m["observations"]}
    for case in m["cases"]:
        observations = [by_id[rid] for rid in case["replay_ids"]]
        lines += [f"## {case['case_id']}", "", "| 필드 | 고정 기대 | R1 | R2 | R3 |", "|---|---|---|---|---|"]
        for row in case["field_comparison"]:
            values = [f"{cell(row[f'R{i}']['value'])} ({row[f'R{i}']['status']})" for i in range(1, 4)]
            lines.append(f"| {row['field']} | {cell(row['expected'], '미고정')} | {' | '.join(values)} |")
        for label, key in [("transport", "transport_status"), ("자동 보고서", "automatic_status"),
                           ("기대 보고서", "expectation_status"), ("고정 필드 확인", "fixed_field_status"),
                           ("SHA·기록", "integrity_status"), ("관측", "observation_status")]:
            lines.append(f"| {label} | — | " + " | ".join(cell(row[key]) for row in observations) + " |")
        lines += ["", f"지정 벡터 일치={cell(case['primary_vector_consistent'])}; C01–C06 전체 벡터 일치={cell(case['full_vector_consistent'])}; 기대값 모두 일치={cell(case['all_fixed_fields_match'])}; 원출력 바이트 동일={cell(case['literal_raw_outputs_identical'])}.",
                  f"C05 관측값: {cell(case['completion_variation']['F01-C05'])}; C06 관측값: {cell(case['completion_variation']['F01-C06'])}.", ""]
        for row in observations:
            c03 = obj(row["fields"]["c03"])
            output_link = f"[원출력](../{row['output_ref']})" if row["output_ref"] else "원출력 없음"
            result_link = f"[검사 기록](../{row['result_ref']})" if row["result_ref"] else "검사 기록 없음"
            input_link = f"[실제 입력](../{row['input_ref']})" if row["input_ref"] else "실제 입력 없음"
            lines += [
                f"### R{row['repetition']} · {row['replay_id']}", "",
                f"{input_link} · {output_link} · {result_link}",
                f"- 입력 SHA: {cell(row['input_sha256'])}",
                f"- 출력 SHA: {cell(row['output_sha256'])}",
                f"- C03 실제 위치: {cell(c03.get('output_ref'))}; 이유: {cell(c03.get('reason'))}",
                f"- C03 Source 참조: {cell(c03.get('refs'))}",
                f"- C03 관련 미확인 ID: {cell(c03.get('unknown_ids'))}",
            ]
            for evidence in row["c03_source_evidence"]:
                text = " / ".join(f"L{line.get('n')}: {line.get('text')}" for line in evidence["lines"])
                lines.append(f"- 근거 원문 {cell(evidence['ref'])}: {cell(text, '없음')} (참조 존재={cell(evidence['exists'])}; 의미 지지는 아직 미판정)")
            questions = row["fields"]["questions"]
            if questions is None:
                lines.append("- 질문: 미관측/파싱 불가. 질문 품질을 판단하지 않음.")
            elif not questions:
                lines.append("- 질문: 0개. 질문 문장의 품질 관측은 없음.")
            else:
                for index, question in enumerate(questions):
                    lines.append(f"- 질문 /questions/{index}: {cell(question)}")
            if row["automatic_failed_or_unavailable_checks"]:
                lines.append(f"- 실제 자동 failed/unavailable: {cell(row['automatic_failed_or_unavailable_checks'])}")
            if any(row["expectation_errors"].values()):
                lines.append(f"- 실제 기대 검사 오류·불일치: {cell(row['expectation_errors'])}")
            if row["integrity_errors"]:
                lines.append(f"- SHA·기록 오류: {cell(row['integrity_errors'])}")
            if any(row["failure"].values()):
                lines.append(f"- 실행·기록 실패: {cell(row['failure'])}")
            if row["output_parse_error"]:
                lines.append(f"- 원출력 파싱 실패: {cell(row['output_parse_error'])}")
            lines.append("")
    lines += [
        "## 실행 관측과 한계", "",
        f"- 실제 모델: {cell(m['telemetry']['effective_models'])}; effort: {cell(m['telemetry']['effective_efforts'])}; tier: {cell(m['telemetry']['effective_service_tiers'])}.",
        f"- 알려진 thread ID {m['telemetry']['known_thread_ids']}/36, 고유 ID {m['telemetry']['unique_thread_ids']}/36; 새 ephemeral thread 증거 완전성={cell(m['telemetry']['fresh_thread_evidence_complete'])}.",
        f"- 중복 thread ID: {cell(m['telemetry']['duplicate_thread_ids'])}.",
        f"- 관측 건수: {cell(m['telemetry']['counts'])}.",
        f"- 실행 요약에 기록된 재시도·채택·전달·handoff·실패: {cell(m['telemetry']['summary_recorded_counts'])}.",
        "프로세스 spawn·turn 요청 수를 제공자 내부 실제 모델 호출 수로 추정하지 않는다. 질문 생성과 실제 전달을 구분한다.", "",
        "| 토큰 항목 | 관측 합계 | 관측값 있는 출력 / 36 | 미관측 / 36 |",
        "|---|---|---|---|",
    ]
    for key, value in m["usage"].items():
        lines.append(f"| {key} | {cell(value['observed_sum'])} | {value['known_observations']}/36 | {value['unknown_planned_slots']}/36 |")
    lines += ["", "토큰은 실제 보고된 값만 합산했으며 없는 값을 0으로 추정하지 않았다. 비용 추정은 하지 않았다. 의미 검토자 사용량은 포함하지 않았다.", ""]
    if m["global_errors"]:
        lines += ["## 수집 단계의 누락·불일치", ""] + [f"- {cell(error)}" for error in m["global_errors"]] + [""]
    lines += [
        "## 남아 있는 의미 판단", "",
        "AI 의미 대조 54검토 단위·432개 M행과 D01/D04/D11 교차 일치의 실제 상태는 [별도 의미 대조표](semantic-comparison.md)에 기록한다. 이 기계 집계의 미판정은 전체 의미 검토가 미실행이라는 뜻이 아니다.",
        "사용자 최종 의미 판단은 모든 출력에서 not_run이다. 현재 자동·기대 필드 결과를 의미 합격이나 전체 F01 완료로 승격하지 않는다.",
        "조건 쌍의 원문 타당성, C03 이유와 Source 내용의 연결, 질문 필요성은 실제 의미 대조와 사용자 확인에 남긴다.", "",
        "[기계 집계와 전체 증거 목록](../analysis/metrics.json) · [고정 의미 대조 규칙](semantic-review-rules.md) · [변경하지 않은 기획 기준](../../../ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md)", "",
    ]
    return "\n".join(lines)


def main():
    destinations = [ROOT / "analysis/metrics.json", ROOT / "docs/judgment-comparison.md"]
    for path in destinations:
        if path.exists():
            raise FileExistsError(f"Once-only collector refuses overwrite: {path}")
    metrics = build_metrics()
    text = render_markdown(metrics)
    # Serialize before opening either destination. Exclusive writes preserve
    # existing artifacts even if this process fails midway.
    encoded = json.dumps(metrics, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with destinations[0].open("x", encoding="utf-8", newline="\n") as output:
        output.write(encoded)
    with destinations[1].open("x", encoding="utf-8", newline="\n") as output:
        output.write(text)
    print(json.dumps({
        "collection_status": metrics["collection_status"],
        "observed_outputs": metrics["observed_outputs"], "denominator": 36,
        "automatic": metrics["automatic_recorded"], "expectation": metrics["expectation_recorded"],
        "fixed_field_accuracy": metrics["fixed_field_accuracy"],
        "primary_consistent_cases": metrics["primary_consistency"]["consistent_cases"],
        "case_denominator": 12, "user_final_semantic": "not_run",
        "semantic_review": "not_assessed_by_collector", "global_errors": len(metrics["global_errors"]),
        "outputs": [str(path) for path in destinations],
    }, ensure_ascii=False))
    return 0 if metrics["collection_status"] == "complete" else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(f"Collection failed without overwriting existing records: {error}", file=sys.stderr)
        raise SystemExit(1)
