from pathlib import Path
import json, hashlib, statistics

root = Path(__file__).resolve().parent
def read(p):
    return json.loads((root / p).read_text(encoding="utf-8-sig"))
def digest(p):
    return hashlib.sha256((root / p).read_bytes()).hexdigest()

configs = {s: read(f"case-{s}/run-config.json") for s in ("a", "b")}
previous = json.loads((root.parent / "2026-11-02-02/run-config.json").read_text(encoding="utf-8-sig"))
core_keys = ("common", "coordinator", "planContract", "resultContract", "summaryContract", "rules02", "rules03", "target_catalog", "roles")
core = {s: all(configs[s][k] == previous[k] for k in core_keys) for s in configs}
all_outputs, result = [], {}
for s, c in configs.items():
    base = f"case-{s}"
    plan = read(f"{base}/outputs/01-plan.json")
    reviews = [read(f"{base}/outputs/02-C{i}.json") for i in range(1, 7)]
    summary = read(f"{base}/outputs/03-synthesize.json")
    raw = read(f"{base}/validation-all.json")
    files = sorted((root / base / "outputs").glob("*.json"))
    ledger = read(f"{base}/handoff-ledger.json")
    hashes = all(digest(f"{base}/{entry['path']}") == entry["sha256"] for entry in ledger["files"])
    items = [plan, *reviews, summary]
    all_outputs.extend(items)
    prompt_sections = all(
        c["common"] in (root / base / f"inputs/02-{r['criterion_id']}.md").read_text(encoding="utf-8-sig")
        and r["prompt"] in (root / base / f"inputs/02-{r['criterion_id']}.md").read_text(encoding="utf-8-sig")
        and c["rules02"] in (root / base / f"inputs/02-{r['criterion_id']}.md").read_text(encoding="utf-8-sig")
        and c["rules03"] in (root / base / f"inputs/02-{r['criterion_id']}.md").read_text(encoding="utf-8-sig")
        and c["resultContract"] in (root / base / f"inputs/02-{r['criterion_id']}.md").read_text(encoding="utf-8-sig")
        for r in c["roles"]
    )
    prompt_sections = prompt_sections and all(
        c["coordinator"] in (root / base / f"inputs/{filename}").read_text(encoding="utf-8-sig")
        for filename in ("01-plan.md", "03-synthesize.md")
    )
    result[s.upper()] = {
        "case_id": c["packet"]["case_id"],
        "parsed_output_count": len(files),
        "plan_target_types": plan["classification"]["target_types"],
        "raw_validator_pass": raw["pass"],
        "raw_plan_errors": raw["plan"]["errors"],
        "plan_errors_limited_to_known_contract_gap": (
            raw["plan"]["errors"] == []
            or (s == "a" and raw["plan"]["errors"] == ["assignment: missing selection_reason"] * 6
                and all(isinstance(a.get("reason"), str) and a["reason"] for a in plan["assignments"]))
        ),
        "selection_reason_fields": [
            {"criterion_id": a["criterion_id"], "selection_reason_present": "selection_reason" in a,
             "reason_present": "reason" in a, "nonempty_selection_explanation": bool(a.get("selection_reason") or a.get("reason"))}
            for a in plan["assignments"]
        ],
        "all_reviews_structurally_valid": raw["review_checks"]["all_six_valid"],
        "all_handoffs_intact": all(raw["lineage"].values()) and raw["review_checks"]["copied_case_and_assignments"],
        "summary_structural_pass": raw["summary"]["pass"],
        "hashes_unchanged": hashes,
        "core_prompt_and_contract_sections_present": prompt_sections,
        "criteria": {r["criterion_id"]: {"review_status": r["review_status"], "criterion_status": r["criterion_status"]} for r in reviews},
        "decision": summary["decision"],
        "review_completion": summary["review_completion"],
        "ready_for_implementation_prompt": summary["ready_for_implementation_prompt"],
        "conflict_count": len(summary["conflicts"]),
        "scope_request_count": sum(len(r["scope_requests"]) for r in reviews),
        "next_action_count": len(summary["next_actions"]),
        "no_new_evidence": all(r["new_evidence"] == [] for r in reviews)
    }

phases = [o["phase"] for o in all_outputs]
output = {
    "execution_id": "2026-11-02-03",
    "core_prompts_equal_previous_v03": core,
    "cases": result,
    "parsed_output_count": len(all_outputs),
    "all_schema_versions_01": all(o["schema_version"] == "0.1" for o in all_outputs),
    "phase_counts": {p: phases.count(p) for p in ("plan", "review", "synthesize")},
    "status_comparison_only": {
        "A_decision_matches_oracle_word": result["A"]["decision"] == "진행",
        "B_decision_in_oracle_allowed_words": result["B"]["decision"] in ("추가 검증", "수정", "보류"),
        "C3_status_differs": result["A"]["criteria"]["C3"]["criterion_status"] != result["B"]["criteria"]["C3"]["criterion_status"]
    },
    "semantic_review": "manual-review.md를 별도로 참조. 상태값 일치는 의미·근거 적절성의 자동 증명이 아니다.",
    "known_contract_gap": "A 계획은 선택 이유를 reason에 제공. 전달 규약이 내부 키를 고정하지 않았는데 재사용 검증기는 selection_reason만 요구. 원시 실패를 보존하며 지침 위반과 구분."
}
integrity = all(core.values()) and len(all_outputs) == 16 and output["all_schema_versions_01"] and all(
    r["parsed_output_count"] == 8 and r["all_reviews_structurally_valid"] and r["all_handoffs_intact"]
    and r["summary_structural_pass"] and r["hashes_unchanged"] and r["core_prompt_and_contract_sections_present"]
    and r["no_new_evidence"] and r["plan_errors_limited_to_known_contract_gap"] for r in result.values()
)
output["integrity_checks_pass"] = integrity
(root / "comparison-validation.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(output, ensure_ascii=False, indent=2))
raise SystemExit(0 if integrity else 1)

