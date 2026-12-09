from pathlib import Path
import json, re, difflib, hashlib

root = Path(__file__).resolve().parent
main = root.parent.parent / "ai-review-system-design.md"
before = (root / "main-document-before.txt").read_text(encoding="utf-8-sig").rstrip() + "\n"
after = main.read_text(encoding="utf-8-sig").rstrip() + "\n"
diff = "".join(difflib.unified_diff(
    before.splitlines(True), after.splitlines(True),
    fromfile="ai-review-system-design.md (before evidence trial)",
    tofile="ai-review-system-design.md (after evidence trial)", n=3))
(root / "main-document.diff").write_text(diff, encoding="utf-8")
markdowns = [main, *root.rglob("*.md")]
errors = []
links = 0
for p in markdowns:
    data = p.read_text(encoding="utf-8-sig")
    if "\ufffd" in data:
        errors.append(f"replacement character: {p}")
    if sum(1 for line in data.splitlines() if line.startswith("```")) % 2:
        errors.append(f"unpaired fence: {p}")
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", data):
        target = target.strip("<>")
        if re.match(r"^(https?://|mailto:|#)", target):
            continue
        local = target.split("#", 1)[0]
        if not local:
            continue
        links += 1
        if not (p.parent / local).exists():
            errors.append(f"broken link: {p.name} => {target}")
json_files = list(root.rglob("*.json"))
for p in json_files:
    data = p.read_text(encoding="utf-8-sig")
    json.loads(data)
    if "\ufffd" in data:
        errors.append(f"replacement character: {p}")
manifest = json.loads((root / "execution-manifest.json").read_text(encoding="utf-8"))
if len(manifest["entries"]) != 16 or any(
    e["status"] not in ("completed", "completed_validator_contract_mismatch")
    for e in manifest["entries"]
):
    errors.append("manifest not complete")
for key in ("## 14.", "## 15.", "## 16.", "## 변경 이력"):
    # Anchor whole heading lines; do not count the same substring inside ### subsections.
    if len(re.findall(r"^" + re.escape(key) + r"(?:\s|$)", after, flags=re.M)) != 1:
        errors.append("missing/duplicate section " + key)

def protocol_parts(text):
    a = text.index("### 13.1.")
    b = text.index("### 13.10.")
    c = text.index("### 13.11.")
    d = text.index("## 14.")
    return text[a:b], text[c:d]

protocol_preserved = protocol_parts(before) == protocol_parts(after)
if not protocol_preserved:
    errors.append("main prompt sections changed")
hash_checks = []
for s in ("a", "b"):
    base = root / ("case-" + s)
    ledger = json.loads((base / "handoff-ledger.json").read_text(encoding="utf-8-sig"))
    for f in ledger["files"]:
        same = hashlib.sha256((base / f["path"]).read_bytes()).hexdigest() == f["sha256"]
        hash_checks.append(same)
        if not same:
            errors.append(f"original output changed: {s}/{f['path']}")
record = {
    "pass": not errors,
    "json_files_parsed": len(json_files),
    "markdown_files_checked": len(markdowns),
    "local_links_checked": links,
    "actual_agent_output_files": len(list(root.glob("case-*/outputs/*.json"))),
    "manifest_entries": len(manifest["entries"]),
    "original_prompt_sections_preserved": protocol_preserved,
    "original_handoff_hashes_unchanged": all(hash_checks),
    "original_handoff_hash_count": len(hash_checks),
    "original_main_file_sha256_before_update": "7cbab68348bf57ea97d700df90b33da8951fa72e31dd8b85c92b251a522b9375",
    "main_file_sha256_after_update": hashlib.sha256(main.read_bytes()).hexdigest(),
    "diff_file": "main-document.diff",
    "errors": errors
}
(root / "artifact-verification.json").write_text(
    json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record, ensure_ascii=False, indent=2))
raise SystemExit(0 if not errors else 1)

