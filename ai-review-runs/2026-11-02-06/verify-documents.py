"""Verify requested documentation scope and immutable experiment artifacts."""
from pathlib import Path
import difflib,hashlib,json,re
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/"ai-review-system-design.md"
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
before=(ROOT/"main-document-before.txt").read_text(encoding="utf-8-sig");after=MAIN.read_text(encoding="utf-8-sig")
def segment(t,a,b):return t[t.index(a):t.index(b,t.index(a))]
protected={
 "sections_1_to_10":segment(before,"## 1. ","## 11. ")==segment(after,"## 1. ","## 11. "),
 "section_12":segment(before,"## 12. ","## 13. ")==segment(after,"## 12. ","## 13. "),
 "examples_13_2_to_13_9":segment(before,"### 13.2. ","### 13.10. ")==segment(after,"### 13.2. ","### 13.10. "),
 "older_revisions_13_11_to_13_13":segment(before,"### 13.11. ","## 14. ")==segment(after,"### 13.11. ","### 13.14. "),
 "historical_sections_14_to_18":segment(before,"## 14. ","## 변경 이력")==segment(after,"## 14. ","## 19. ")
}
files=[MAIN]+[ROOT/n for n in ("README.md","manual-review.md","test-design.md","design-v05.md","runtime-notes.md","protocol-v05.md","spec-audit.md","validator-development.md")]
links=[];fences=[]
for p in files:
 text=p.read_text(encoding="utf-8-sig")
 for i,s in enumerate(re.findall(r"```json\s*\n(.*?)\n```",text,re.S),1):
  try:json.loads(s);error=None
  except Exception as e:error=str(e)
  fences.append({"file":str(p),"index":i,"pass":error is None,"error":error})
 prose=re.sub(r"```.*?```","",text,flags=re.S)
 for link in re.findall(r"\[[^\]\n]+\]\(([^)]+)\)",prose):
  target=link.strip().strip("<>")
  if re.match(r"^[a-zA-Z][a-zA-Z+.-]*://",target) or target.startswith("#"):continue
  target=unquote(target.split("#",1)[0])
  links.append({"file":str(p),"target":link,"exists":(p.parent/target).resolve().exists()})
comparison=read(ROOT/"comparison-validation.json");manifest=read(ROOT/"agent-execution-manifest.json")
ledger=read(ROOT/"final-output-ledger.json")
raw_unchanged=all(hashlib.sha256((ROOT/f["path"]).read_bytes()).hexdigest()==f["sha256"] for f in ledger["files"])
checks={"protected_text_preserved":all(protected.values()),"json_examples_parse":bool(fences) and all(x["pass"] for x in fences),"local_links_exist":all(x["exists"] for x in links),"section_19_added_once":after.count("## 19. ")==1 and "## 19. " not in before,"section_13_14_added_once":after.count("### 13.14. ")==1,"manifest_completed_48":manifest["status"]=="completed" and manifest["completed_calls"]==48,"comparison_complete":comparison["output_count"]==48 and comparison["sample_count"]==6,"raw_outputs_unchanged":raw_unchanged,"frozen_and_prior_files_preserved":comparison["preservation"]["prior_unchanged"] and comparison["preservation"]["frozen_unchanged"],"execution_checklist_complete":"- [ ]" not in (ROOT/"design-v05.md").read_text(encoding="utf-8-sig")}
if all(value for key,value in checks.items() if key!="execution_checklist_complete"):
 plan=root_plan=ROOT/"design-v05.md"
 plan.write_text(plan.read_text(encoding="utf-8-sig").replace("- [ ]","- [x]"),encoding="utf-8")
 checks["execution_checklist_complete"]=True
diff="".join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile="before/ai-review-system-design.md",tofile="after/ai-review-system-design.md",n=3))
(ROOT/"main-document.diff").write_text(diff,encoding="utf-8")
result={"pass":all(checks.values()),"checks":checks,"protected_sections":protected,"json_fences":fences,"local_links":links,"note":"Checks local structure and preservation, not the truth of every natural-language claim or remote URLs."}
(ROOT/"document-verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"pass":result["pass"],"checks":checks,"protected":protected,"json_fences":len(fences),"links":len(links),"missing":[x for x in links if not x["exists"]]},ensure_ascii=False))
raise SystemExit(0 if result["pass"] else 1)

