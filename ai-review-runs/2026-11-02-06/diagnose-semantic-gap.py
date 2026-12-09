"""Post-hoc diagnosis of the observed 2A C1 factual error; not a frozen v0.5 validator."""
from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
p=read(r/"round-2/case-a/case-packet.json")
source=next(e for e in p["evidence"] if e["id"]=="E2-A")["records"]["success_masks"]
report=read(r/"round-2/case-a/outputs/02-C1.json");s=read(r/"round-2/case-a/outputs/03-synthesize.json")
f=next(x for x in report["findings"] if x["finding_id"]=="DOC-201-C1-F03")
v=read(r/"round-2/case-a/validation-all.json")
assert "현재 56개" in f["statement"] and source["current"].count("1")==58
assert any(c["resolution_status"]=="resolved" and "56" in c["issue"] and "58" in c["resolution_reason"] for c in s["conflicts"])
result={"audit_kind":"post_hoc_semantic_diagnosis_not_frozen_validator","confirmed_gap":True,"source_counts":{k:{"total":len(mask),"correct":mask.count("1")} for k,mask in source.items()},"affected_output":"round-2/case-a/outputs/02-C1.json","finding_id":f["finding_id"],"reported_current_correct":56,"expected_current_correct":58,"raw_finding":f,"frozen_validator_pass":v["pass"],"coordinator_explicitly_resolved":True,"final_decision":s["decision"],"implementation_prompt_ready":s["ready_for_implementation_prompt"],"raw_output_edited":False,"explanation":"0.5 automatically validates structure/references/readiness and time arithmetic, but does not count search masks or compare arbitrary natural-language quality counts. The coordinator rejected the bad claim using supplied input, without rewriting the source report. The model's internal cause of miscounting is not established.","scope_limit":"Confirms this observed error only; not an exhaustive validator of all natural-language numerical claims."}
(r/"semantic-gap-validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"confirmed_gap":True,"source_current":58,"reported_current":56,"frozen_validator_pass":v["pass"],"coordinator_resolved":True}))

