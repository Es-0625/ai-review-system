"""Summarize the frozen v0.4 repetition; does not run or repair agents."""
from pathlib import Path
import collections
import hashlib
import json

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "2026-11-02-04"
ROLES = {"C1": "value", "C2": "workflow", "C3": "technology",
         "C4": "operations", "C5": "access_recovery", "C6": "alternatives"}
FROZEN = ["protocol-v04.json", "protocol-v04.md", "protocol-checks.mjs",
          "comparison-text.mjs", "build-run.py"]

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def shape(value):
    if value is None: return "null"
    if isinstance(value, bool): return "boolean"
    if isinstance(value, str): return "string"
    if isinstance(value, list): return "array"
    if isinstance(value, dict): return "object"
    if isinstance(value, (int, float)): return "number"
    return type(value).__name__

def counts(values):
    return dict(collections.Counter(values))

def text_normalized(path):
    return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")

def time_projection(value):
    keys = ("metric_id", "aggregation", "source_ref", "sample_size",
            "medians_seconds", "ratios", "all_participants_not_slower", "time_gate_pass")
    if not isinstance(value, dict): return value
    return {key: value.get(key) for key in keys}

def same_time(value, expected):
    if not isinstance(value, dict): return False
    if any(value.get(k) != expected[k] for k in
           ("metric_id", "aggregation", "source_ref", "sample_size",
            "all_participants_not_slower", "time_gate_pass")): return False
    try:
        return all(abs(value[k][name] - number) <= 1e-8
                   for k in ("medians_seconds", "ratios")
                   for name, number in expected[k].items())
    except (KeyError, TypeError):
        return False

runs, frozen, optional_times, outputs, copied_tests = [], [], [], [], []
for number in (1, 2, 3):
    round_dir = ROOT / f"round-{number}"
    for filename in FROZEN:
        frozen.append({"path": (round_dir / filename).relative_to(ROOT).as_posix(),
                       "unchanged_from_baseline": sha(round_dir / filename) == sha(BASE / filename)})
    original_test = text_normalized(BASE / "protocol-checks.test.mjs")
    copied_tests.append({"round": number,
        "protocol_test_only_fixture_path_changed": text_normalized(round_dir / "protocol-checks.test.mjs")
            == original_test.replace("../2026-11-02-03/case-a/run-config.json", "./case-a/run-config.json"),
        "comparison_test_unchanged": sha(round_dir / "comparison-text.test.mjs") == sha(BASE / "comparison-text.test.mjs")})
    for case in ("A", "B"):
        folder = round_dir / f"case-{case.lower()}"
        baseline = BASE / f"case-{case.lower()}"
        plan = read(folder / "outputs/01-plan.json")
        reports = {c: read(folder / f"outputs/02-{c}.json") for c in ROLES}
        summary = read(folder / "outputs/03-synthesize.json")
        validation = read(folder / "validation-all.json")
        for filename, obj in [("01-plan.json", plan)] + [
                (f"02-{c}.json", report) for c, report in reports.items()] + [
                ("03-synthesize.json", summary)]:
            outputs.append({"path": (folder / "outputs" / filename).relative_to(ROOT).as_posix(),
                            "sha256": sha(folder / "outputs" / filename),
                            "phase": obj.get("phase"), "round": number, "case": case,
                            "criterion_id": obj.get("criterion_id"),
                            "top_level_fields": sorted(obj)})
        config = read(folder / "run-config.json")
        old_config = read(baseline / "run-config.json")
        config.pop("runDir")
        old_config.pop("runDir")
        input_names = ["01-plan.md"] + [f"02-{c}.md" for c in ROLES] + ["03-synthesize.md"]
        rules04 = config["rules04"].replace("\r\n", "\n").replace("\r", "\n")
        input_protocols = {name: rules04 in text_normalized(folder / "inputs" / name) for name in input_names}
        fixed_case = {
            "case_packet_exact": sha(folder / "case-packet.json") == sha(baseline / "case-packet.json"),
            "plan_input_exact": sha(folder / "inputs/01-plan.md") == sha(baseline / "inputs/01-plan.md"),
            "plan_payload_exact": sha(folder / "payloads/01-plan.json") == sha(baseline / "payloads/01-plan.json"),
            "config_only_runDir_changed": config == old_config,
            "validator_exact": sha(folder / "validate-run.mjs") == sha(baseline / "validate-run.mjs"),
        }
        assignments = plan["assignments"]
        reasons = [{"criterion_id": a["criterion_id"],
                    "selection_reason_valid": isinstance(a.get("selection_reason"), str)
                    and bool(a["selection_reason"].strip()),
                    "role_matches": a.get("role_id") == ROLES.get(a.get("criterion_id")),
                    "required": a.get("required") is True} for a in assignments]
        expected = validation["time_checks"]["C2"]["expected"]
        times = {c: time_projection(reports[c].get("time_calculation")) for c in ("C2", "C6")}
        times["synthesize"] = time_projection(summary.get("time_calculation"))
        for criterion, report in reports.items():
            if criterion not in ("C2", "C6") and "time_calculation" in report:
                optional_times.append({"round": number, "case": case, "criterion": criterion,
                                       "value": time_projection(report["time_calculation"]),
                                       "matches_recomputed_expected": same_time(report["time_calculation"], expected)})
        expected_status = {c: ("근거 부족" if case == "B" and c in ("C2", "C3", "C6") else "충족") for c in ROLES}
        statuses = {c: report["criterion_status"] for c, report in reports.items()}
        coverage = {v["criterion_id"]: v["criterion_status"] for v in summary["coverage"]}
        ledger = read(folder / "handoff-ledger.json")["files"]
        hashes = [{"path": f["path"], "unchanged": sha(folder / f["path"]) == f["sha256"]} for f in ledger]
        readiness = {k: v for k, v in summary.items() if "readiness" in k or "ready_for_" in k}
        runs.append({
            "round": number, "case": case, "folder": folder.relative_to(ROOT).as_posix(),
            "target_types": sorted(plan["classification"]["target_types"]),
            "selection_reason_checks": reasons,
            "criterion_status": statuses, "coverage_status": coverage,
            "all_review_status_complete": all(r["review_status"] == "완료" for r in reports.values()),
            "decision": summary["decision"], "review_completion": summary["review_completion"],
            "ready_for_implementation_prompt": summary["ready_for_implementation_prompt"],
            "readiness_fields": readiness, "decision_scope": summary.get("decision_scope"),
            "conflicts_count": len(summary["conflicts"]),
            "conflict_next_check_types": [shape(c.get("next_check")) for c in summary["conflicts"]],
            "next_action_count": len(summary["next_actions"]),
            "actual_inputs_contain_frozen_rules04": input_protocols,
            "fixed_case": fixed_case, "validation_pass": validation["pass"],
            "parsed_outputs": validation["parsed_output_files"],
            "structural_pass_counts": {"plan": int(validation["plan"]["pass"]),
                "review": sum(r["structural_pass"] for r in validation["reviews"]),
                "synthesize": int(validation["summary"]["pass"])},
            "required_time_values": times,
            "required_time_checks": {k: v["pass"] for k, v in validation["time_checks"].items()},
            "required_time_matches_recomputed": {k: same_time(v, expected) for k, v in times.items()},
            "handoff_hashes": hashes,
            "lineage": validation["lineage"],
            "predeclared_outcome_match": statuses == expected_status and coverage == expected_status
                and summary["decision"] == ("진행" if case == "A" else "추가 검증")
                and summary["review_completion"] == "전체",
            "unreviewed_count": sum(len(r["unreviewed_items"]) for r in reports.values()),
            "new_evidence_count": sum(len(r["new_evidence"]) for r in reports.values()),
        })

prior = read(ROOT / "prior-run-ledger.json")["files"]
prior_checks = [{"path": item["path"], "unchanged": (ROOT.parent / item["path"]).is_file()
                and sha(ROOT.parent / item["path"]) == item["sha256"]} for item in prior]
manifest = read(ROOT / "agent-execution-manifest.json")
manifest_entries = manifest["entries"]
manifest_outputs = [item["output"] for item in manifest_entries]
actual_outputs = [item["path"] for item in outputs]
manifest_checks = {
    "calls": len(manifest_entries),
    "completed": sum(e["status"] == "completed" for e in manifest_entries),
    "all_fresh_context": all(e["fresh_context"] is True for e in manifest_entries),
    "unique_agents": len({e["agent"] for e in manifest_entries}),
    "unique_outputs": len(set(manifest_outputs)),
    "output_paths_match": sorted(manifest_outputs) == sorted(actual_outputs),
}
per_case = {}
for case in ("A", "B"):
    selected = [r for r in runs if r["case"] == case]
    per_case[case] = {
        "new_full_pipeline_runs": len(selected),
        "decision_counts": counts(r["decision"] for r in selected),
        "review_completion_counts": counts(r["review_completion"] for r in selected),
        "readiness_counts": counts(str(r["ready_for_implementation_prompt"]).lower() for r in selected),
        "target_type_set_counts": counts("+".join(r["target_types"]) for r in selected),
        "criterion_status_counts": {c: counts(r["criterion_status"][c] for r in selected) for c in ROLES},
        "conflict_next_check_type_counts": counts(t for r in selected for t in r["conflict_next_check_types"]),
    }
baseline_observations = {}
for case in ("A", "B"):
    b = BASE / f"case-{case.lower()}"
    p, s = read(b / "outputs/01-plan.json"), read(b / "outputs/03-synthesize.json")
    baseline_observations[case] = {
        "included_in_new_sample": False, "target_types": sorted(p["classification"]["target_types"]),
        "decision": s["decision"], "ready_for_implementation_prompt": s["ready_for_implementation_prompt"],
        "readiness_fields": {k: v for k, v in s.items() if "readiness" in k or "ready_for_" in k},
        "conflict_next_check_types": [shape(c.get("next_check")) for c in s["conflicts"]],
    }
mechanical = {
    "six_pipelines_pass": len(runs) == 6 and all(r["validation_pass"] for r in runs),
    "48_outputs_pass": len(outputs) == 48 and sum(r["parsed_outputs"] for r in runs) == 48
        and sum(sum(r["structural_pass_counts"].values()) for r in runs) == 48,
    "36_selection_reasons_pass": sum(len(r["selection_reason_checks"]) for r in runs) == 36
        and all(all(c["selection_reason_valid"] and c["role_matches"] and c["required"]
                    for c in r["selection_reason_checks"]) for r in runs),
    "18_required_time_checks_pass": sum(len(r["required_time_values"]) for r in runs) == 18
        and all(all(r["required_time_checks"].values()) and all(r["required_time_matches_recomputed"].values())
                for r in runs),
    "optional_time_checks_pass": all(r["matches_recomputed_expected"] for r in optional_times),
    "42_handoff_hashes_match": sum(len(r["handoff_hashes"]) for r in runs) == 42
        and all(all(h["unchanged"] for h in r["handoff_hashes"]) for r in runs),
    "all_lineage_checks_pass": all(all(r["lineage"].values()) for r in runs),
    "frozen_conditions_preserved": all(f["unchanged_from_baseline"] for f in frozen)
        and all(all(r["fixed_case"].values()) for r in runs),
    "48_actual_inputs_contain_frozen_rules04": sum(len(r["actual_inputs_contain_frozen_rules04"]) for r in runs) == 48
        and all(all(r["actual_inputs_contain_frozen_rules04"].values()) for r in runs),
    "copied_tests_only_documented_change": all(t["protocol_test_only_fixture_path_changed"]
        and t["comparison_test_unchanged"] for t in copied_tests),
    "prior_records_preserved": len(prior_checks) == 241 and all(r["unchanged"] for r in prior_checks),
    "manifest_matches_actual": manifest_checks["calls"] == manifest_checks["completed"]
        == manifest_checks["unique_agents"] == manifest_checks["unique_outputs"] == 48
        and manifest_checks["all_fresh_context"] and manifest_checks["output_paths_match"],
}
result = {
    "prompt_revision": "0.4", "repeats_per_case": 3,
    "mechanical_checks_pass": all(mechanical.values()), "mechanical_checks": mechanical,
    "predeclared_outcomes_match": all(r["predeclared_outcome_match"] for r in runs),
    "scope_note": "Mechanical pass does not mean full semantic consistency or real service validation. Readiness is observed, not forced to an oracle; manual-review.md interprets evidence and scope.",
    "per_case": per_case, "runs": runs, "optional_time_calculations": optional_times,
    "baseline_excluded_from_counts": baseline_observations,
    "manifest_checks": manifest_checks, "frozen_files": frozen,
    "copied_test_checks": copied_tests,
    "prior_file_count": len(prior_checks), "prior_file_checks": prior_checks,
    "output_files": outputs,
}
(ROOT / "comparison-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"mechanical_checks": mechanical, "predeclared_outcomes_match": result["predeclared_outcomes_match"],
                  "per_case": per_case, "optional_time_count": len(optional_times)}, ensure_ascii=False, indent=2))
raise SystemExit(0 if result["mechanical_checks_pass"] else 1)
