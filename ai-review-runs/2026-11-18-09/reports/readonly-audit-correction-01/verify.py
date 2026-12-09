"""Check a single post-run audit correction without executing a trial or a full audit."""
import ast
from collections import Counter
from difflib import unified_diff
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import patch

OUT = Path(__file__).resolve().parent
REPORTS = OUT.parent
ROOT = REPORTS.parent
RUN = REPORTS / "holdout-01"
DRIVER = REPORTS / "readonly-audit-correction-01.py"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def json_fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def original_files():
    paths = set(path for path in RUN.rglob("*") if path.is_file())
    for name in ("closure-code-seal.json", "closure-input-seal.json"):
        seal = REPORTS / name
        paths.add(seal)
        for entry in read(seal)["files"]:
            sealed = ROOT / entry["path"]
            if digest(sealed) != entry["sha256"]:
                raise ValueError(f"Original sealed input or code mismatch: {entry['path']}")
            paths.add(sealed)
    paths.update(REPORTS / name for name in (
        "closure-holdout-first-open.json", "closure-holdout-attempt.json", "closure-input-build.json",
        "holdout-audit-01.json", "semantic-holdout-01.json",
    ))
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(paths)}


def token_operand(source):
    node = next(n for n in ast.walk(ast.parse(source))
                if isinstance(n, ast.Compare) and ast.unparse(n.left) == "indexed['tokens']")
    return compile(ast.fix_missing_locations(ast.Expression(node.comparators[0])), "<stored-index-operand>", "eval")


def require_rejection(fn, message):
    try:
        fn()
    except audit.AuditError as err:
        assert str(err) == message, (str(err), message)
        return {"rejected": True, "reason": str(err)}
    raise AssertionError(f"Accepted invalid index; expected {message}")


if __name__ == "__main__":
    if not sys.dont_write_bytecode:
        raise SystemExit("Run with the -B Python flag to preserve original directories")
    protected_before = original_files()
    spec = importlib.util.spec_from_file_location("post_run_token_audit", DRIVER)
    correction = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(correction)
    audit, corrected_setup, old_source, new_source = correction.build_audit()
    assert (ROOT / "closure_audit.py").read_text(encoding="utf8").count(old_source) == 1
    assert new_source.replace(correction.NEW, correction.OLD) == old_source
    diff = list(unified_diff(old_source.splitlines(True), new_source.splitlines(True),
                             fromfile="sealed/closure_audit.py:verify_setup",
                             tofile="post-run/closure_audit.py:verify_setup"))
    assert sum(line.startswith("-") and not line.startswith("---") for line in diff) == 1
    assert sum(line.startswith("+") and not line.startswith("+++") for line in diff) == 1
    # Only import a pure token function. No dispatcher, index rebuild or search request is called.
    sys.path.insert(0, str(ROOT / "service"))
    from doc_service import search as service_search
    assert Path(service_search.__file__).resolve() == ROOT / "service/doc_service/search.py"
    test_operands = {k: token_operand(s) for k, s in [("original", old_source), ("corrected", new_source)]}
    token_tests = []
    for name, content, want in (
            ("compatibility_and_case", "ＡＢＣ　AbC ①", {"abc": 2, "1": 1}),
            ("exclude_normalized_standalone_only", "문서 문서 문서화 문서. 문서1", {"문서화": 1, "문서.": 1, "문서1": 1}),
            ("ordinary_counts", "A\tb a", {"a": 2, "b": 1})):
        oracle = dict(Counter(service_search.tokens(content)))
        actual = {key: eval(code, {**vars(audit), "content": content}) for key, code in test_operands.items()}
        assert actual["corrected"] == oracle == want
        token_tests.append({"label": name, "input": content, "expected": want, "service": oracle, **actual})
    assets = ROOT / "holdout/bundle/assets"
    docs = audit.keyed(read(assets / "documents.json"), "doc_id", "documents")
    tasks = audit.keyed(read(assets.parent / "tasks.json"), "task_id", "tasks")
    metadata = {row["doc_id"]: row["recorded_ai_response"] for row in read(assets / "metadata.json")}
    args = RUN, docs, tasks, metadata
    original_reader = audit.read_json
    original_failure = require_rejection(lambda: audit.verify_setup(*args), "Index tokens mismatch: body/BA006")
    assert original_failure["reason"] == read(REPORTS / "holdout-audit-01.json")["gates"]["saved_trial_consistency"]["reason"]
    candidates = corrected_setup(*args)
    assert len(candidates) == 3 and all(len(items) == 12 for items in candidates.values())
    counts = {}
    for arm in audit.ARMS:
        index = read(RUN / f"{arm}-before.json")["index"]
        assert len(index) == 36
        for item in index:
            doc_id = item["doc_id"]
            text = docs[doc_id]["expected_text"]
            md = metadata[doc_id]
            content = text if arm == "body" else " ".join([text, md["title"], md["category"], *md["tags"]])
            assert item["tokens"] == dict(Counter(service_search.tokens(content)))
        counts[arm] = len(index)
    corruption = []
    for arm, operation in (("body", "reinsert-excluded-token"), ("metadata", "drop-real-token"), ("improved", "change-count")):
        def injected_reader(path):
            value = original_reader(path)
            if path in (RUN / f"{arm}-before.json", RUN / f"{arm}-after.json"):
                row = next(r for r in value["index"] if r["doc_id"] == "BA006")
                token = sorted(row["tokens"])[0]
                if operation == "reinsert-excluded-token":
                    assert "문서" not in row["tokens"]
                    row["tokens"]["문서"] = 1
                elif operation == "drop-real-token":
                    del row["tokens"][token]
                else:
                    row["tokens"][token] += 1
            return value
        # Change both reads equally so snapshot parity cannot mask the index check.
        with patch.object(audit, "read_json", injected_reader):
            rejection = require_rejection(lambda: corrected_setup(*args), f"Index tokens mismatch: {arm}/BA006")
        corruption.append({"arm": arm, "in_memory_change_to_both_before_and_after": operation, **rejection})
    protected_after = original_files()
    assert protected_before == protected_after
    assert digest(REPORTS / "holdout-audit-01.json") == "3736d236eeac518ae0c18b268653a8596977ac7075de56841b2300e9d611bfae"
    with (OUT / "verify_setup.diff").open("x", encoding="utf8", newline="\n") as f:
        f.writelines(diff)
    report = {
        "kind": "09 post-run, read-only saved-index auditor correction",
        "completed_checks": True, "full_final_audit_run": False, "service_or_trial_executed": False,
        "scope": "Original CLI, gates, data, metrics, test provenance, sealing checks and pass/fail logic. One expected token multiset expression is replaced in verify_setup for this audit process.",
        "driver_sha256": digest(DRIVER), "selftest_sha256": digest(Path(__file__)),
        "sealed_source_hashes_matched_current_and_saved_snapshot": correction.EXPECTED,
        "original_setup_source_utf8_sha256": hashlib.sha256(old_source.encode()).hexdigest(),
        "corrected_setup_source_utf8_sha256": hashlib.sha256(new_source.encode()).hexdigest(),
        "single_line_diff_sha256": digest(OUT / "verify_setup.diff"),
        "original_saved_setup_failure": original_failure, "original_failed_audit_sha256": digest(REPORTS / "holdout-audit-01.json"),
        "normal_saved_exact_token_indices_checked": counts, "negative_checks": corruption, "tokenizer_checks": token_tests,
        "sealed_and_original_run_files_before_after": {"unique_files": len(protected_before),
            "same_sha256": protected_before == protected_after,"aggregate_sha256": json_fingerprint(protected_before)},
        "run_manifest_sha256": digest(RUN / "run-input-manifest.json"), "paired_results_sha256": digest(RUN / "paired-results.jsonl"),
        "preserved_seals": {name:digest(REPORTS / name) for name in ("closure-code-seal.json", "closure-input-seal.json")},
        "actual_final_gate_outcomes": "Not assessed here; run the original CLI through the report-only driver."
    }
    with (OUT / "checks.json").open("x", encoding="utf8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("Token correction verified:", counts, "negative controls", len(corruption), "files unchanged", len(protected_before))

