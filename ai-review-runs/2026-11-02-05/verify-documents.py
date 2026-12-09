"""Verify local report links, JSON examples, and protected historical text."""
from pathlib import Path
import difflib
import json
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / "ai-review-system-design.md"
before = (ROOT / "main-document-before.txt").read_text(encoding="utf-8-sig")
after = MAIN.read_text(encoding="utf-8-sig")
def segment(text, begin, end):
    return text[text.index(begin):text.index(end, text.index(begin))]
protected = {
    "sections_1_to_10": segment(before, "## 1. ", "## 11. ") == segment(after, "## 1. ", "## 11. "),
    "section_12": segment(before, "## 12. ", "## 13. ") == segment(after, "## 12. ", "## 13. "),
    "prompt_sections_13_1_to_13_9": segment(before, "### 13.1. ", "### 13.10. ")
        == segment(after, "### 13.1. ", "### 13.10. "),
    "revisions_13_11_to_13_13": segment(before, "### 13.11. ", "## 14. ")
        == segment(after, "### 13.11. ", "## 14. "),
    "historical_sections_14_to_17": segment(before, "## 14. ", "## 변경 이력")
        == segment(after, "## 14. ", "## 18. "),
}
files = [MAIN] + [ROOT / n for n in
    ("README.md", "manual-review.md", "test-design.md", "runtime-notes.md")]
links, json_fences = [], []
for path in files:
    text = path.read_text(encoding="utf-8-sig")
    for index, content in enumerate(re.findall(r"```json\s*\n(.*?)\n```", text, re.S), 1):
        try:
            json.loads(content)
            error = None
        except Exception as exc:
            error = str(exc)
        json_fences.append({"file": str(path), "index": index, "pass": error is None, "error": error})
    prose = re.sub(r"```.*?```", "", text, flags=re.S)
    for link in re.findall(r"\[[^\]\n]+\]\(([^)]+)\)", prose):
        target = link.strip().strip("<>")
        if re.match(r"^[a-zA-Z][a-zA-Z+.-]*://", target) or target.startswith("#"):
            continue
        target = unquote(target.split("#", 1)[0])
        resolved = (path.parent / target).resolve()
        links.append({"file": str(path), "target": link, "exists": resolved.exists()})
comparison = json.loads((ROOT / "comparison-validation.json").read_text(encoding="utf-8-sig"))
manifest = json.loads((ROOT / "agent-execution-manifest.json").read_text(encoding="utf-8-sig"))
todos_done = "- [ ]" not in (ROOT / "test-design.md").read_text(encoding="utf-8-sig")
diff = "".join(difflib.unified_diff(before.splitlines(keepends=True), after.splitlines(keepends=True),
                                   fromfile="before/ai-review-system-design.md",
                                   tofile="after/ai-review-system-design.md", n=3))
(ROOT / "main-document.diff").write_text(diff, encoding="utf-8")
checks = {
    "protected_text_preserved": all(protected.values()),
    "json_examples_parse": bool(json_fences) and all(r["pass"] for r in json_fences),
    "local_links_exist": all(r["exists"] for r in links),
    "section_18_added_once": after.count("## 18. ") == 1 and "## 18. " not in before,
    "manifest_completed_48": manifest["status"] == "completed" and manifest["completed_calls"] == 48,
    "comparison_mechanical_checks_pass": comparison["mechanical_checks_pass"],
    "test_design_checklist_complete": todos_done,
    "readiness_variation_disclosed": "true" in segment(after, "## 18. ", "## 변경 이력")
        and "false" in segment(after, "## 18. ", "## 변경 이력"),
    "classification_variation_disclosed": "work_automation" in segment(after, "## 18. ", "## 변경 이력"),
}
result = {"pass": all(checks.values()), "checks": checks, "protected_sections": protected,
          "json_fences": json_fences, "local_links": links, "diff_file": "main-document.diff",
          "note": "Existence and text preservation checks do not verify all prose semantics or remote URLs."}
(ROOT / "document-verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({"pass": result["pass"], "checks": checks, "protected_sections": protected,
                  "json_fences": len(json_fences), "local_links": len(links),
                  "missing_links": [r for r in links if not r["exists"]]}, ensure_ascii=False, indent=2))
raise SystemExit(0 if result["pass"] else 1)
