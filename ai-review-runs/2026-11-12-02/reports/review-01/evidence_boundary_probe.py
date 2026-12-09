"""Reviewer-authored synthetic evidence probes. No source, query, or holdout data reads."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys,traceback
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from evidence_validation import audit_evidence,summarize_evidence
quote="예담 게시판 교체는 승인이 났으나 아직 설치하지 않아 미완료 상태다"
task={"task_id":"SYNTH","actor":"S","question_form":"approval_inquiry","accepted_document_ids":["D"]}
focus={"business_id":"B"}
catalog={"businesses":[{"business_id":"B","owner":"S","aliases":["예담 게시판"]},{"business_id":"C","owner":"S","aliases":["지음 환기"]}],
"entries":[{"evidence_id":"a","doc_id":"D","business_id":"B","action":"approval","state":"approved","quote":quote},
{"evidence_id":"c","doc_id":"D","business_id":"B","action":"completion","state":"not_done","quote":quote}]}
documents={"D":quote}
def fixture(state="approved"):
    return {"D":{"query_constraints":{"target_terms":["예담","게시판"],"state_kind":"approved"},"state":{"evidence":[]},
    "target_evidence":{"available":True,"observations":[{"clause":quote,"state":state}]}}}
results=[]
def case(name,callback,expected):
    try:
        actual=callback()
        results.append({"name":name,"expected":expected,"actual":actual,"passed":actual==expected})
    except Exception:
        results.append({"name":name,"expected":expected,"exception":traceback.format_exc(),"passed":False})
def audit(exp=None,cat=None,tsk=None,docs=None):
    return audit_evidence(task if tsk is None else tsk,fixture() if exp is None else exp,catalog if cat is None else cat,
    documents if docs is None else docs,focus)
def states(r):
    e=r["used_evidence"][0]
    return [e["status"],e["polarity"]["status"]]
case("approval_and_completion_same_sentence",lambda:states(audit()),["correct_target","matched"])
case("same_business_wrong_approval",lambda:states(audit(fixture("not_approved"))),["correct_target","mismatched"])
case("cross_attribute_declaration",lambda:states(audit(fixture("not_done"))),["correct_target","attribute_mismatch"])
case("completion_same_sentence",lambda:states(audit(fixture("not_done"),tsk={**task,"question_form":"completion_inquiry"})),["correct_target","matched"])
case("uncertain_vs_decisive",lambda:states(audit(fixture("uncertain"))),["correct_target","mismatched"])
cat=copy.deepcopy(catalog);cat["entries"][0]["state"]="uncertain"
case("uncertain_vs_uncertain",lambda:states(audit(fixture("uncertain"),cat)),["correct_target","matched"])
case("missing_declaration",lambda:states(audit(fixture(None))),["correct_target","missing"])
case("invalid_list_declaration",lambda:states(audit(fixture(["approved"]))),["correct_target","invalid"])
case("invalid_dict_declaration",lambda:states(audit(fixture({"state":"approved"}))),["correct_target","invalid"])
cat2=copy.deepcopy(catalog);cat2["entries"].append({**cat2["entries"][0],"evidence_id":"a2","state":"not_approved"})
case("same_attribute_reference_conflict",lambda:states(audit(cat=cat2)),["correct_target","conflicting_reference"])
cat3=copy.deepcopy(catalog);cat3["entries"].append({**cat3["entries"][0],"evidence_id":"a2"})
case("same_reference_duplicate",lambda:states(audit(cat=cat3)),["correct_target","matched"])
exp=fixture(None);exp["D"]["state"]["evidence"]=[{"clause":quote,"state":"approved"}]
case("missing_observation_preserves_ranking_state",lambda:states(audit(exp)),["correct_target","matched"])
exp2=fixture();exp2["D"]["state"]["evidence"]=[{"clause":quote,"state":None}]
case("missing_ranking_state_preserves_observation",lambda:states(audit(exp2)),["correct_target","matched"])
exp3=fixture();exp3["D"]["state"]["evidence"]=[{"clause":quote,"state":"not_approved"}]
exp3["D"]["state"]["requirement_fits"]={"state_requirement":{"evidence":[{"clause":quote,"state":"approved"}]}}
case("three_channels_conflict_not_erased",lambda:[len(audit(exp3)["used_evidence"]),*states(audit(exp3))],[1,"correct_target","mismatched"])
exp4=fixture();exp4["D"]["state"]["evidence"]=[{"clause":quote.replace(" ","\n"),"state":"approved"}]
case("canonical_duplicate_deduplicates",lambda:[len(audit(exp4)["used_evidence"]),*states(audit(exp4))],[1,"correct_target","matched"])
case("quotation_not_in_source",lambda:states(audit(docs={"D":"다른 원문만 존재한다"})),["not_in_source","unavailable"])
cat4=copy.deepcopy(catalog);cat4["entries"]=cat4["entries"][1:]
case("no_same_attribute_reference",lambda:states(audit(cat=cat4)),["unannotated","unavailable"])
cat5=copy.deepcopy(catalog);cat5["entries"][0]["business_id"]="C"
case("wrong_business_same_attribute",lambda:states(audit(cat=cat5)),["wrong_target","unavailable"])
cat6=copy.deepcopy(catalog);cat6["entries"].append({**cat6["entries"][0],"evidence_id":"x","business_id":"C"})
case("mixed_business_same_attribute",lambda:states(audit(cat=cat6)),["mixed_targets","unavailable"])
exp5=fixture();exp5["D"]["target_evidence"]["observations"]=[{"clause":None,"state":"approved"}]
case("malformed_clause",lambda:states(audit(exp5)),["malformed","unavailable"])
exp6=fixture();exp6["D"]["target_evidence"]["observations"]=[]
case("zero_evidence_zero_success",lambda:[summarize_evidence([audit(exp6)])["polarity_counts"]["matched"],summarize_evidence([audit(exp6)])["gold_polarity_matched_tasks"]],[0,0])
exp7=fixture();exp7["D"]["state"]["evidence"]=["document role evidence"]
case("role_string_is_not_state_assertion",lambda:len(audit(exp7)["used_evidence"]),1)
exp8=fixture();exp8["D"]["state"]["exclusion_evidence"]=[{"clause":quote,"state":"not_approved"}]
case("exclusion_evidence_is_not_state_assertion",lambda:states(audit(exp8)),["correct_target","matched"])
other={**task,"question_form":"other"}
exp9=fixture();exp9["D"]["query_constraints"]["state_kind"]=None
case("other_infers_single_declared_attribute",lambda:states(audit(exp9,tsk=other)),["correct_target","matched"])
mixed_quote="예담 게시판 교체는 승인을 받았고 지음 환기 교체는 아직 완료하지 않았다"
mixed_cat=copy.deepcopy(catalog)
mixed_cat["entries"]=[{**mixed_cat["entries"][0],"quote":mixed_quote},
{**mixed_cat["entries"][1],"quote":mixed_quote,"business_id":"C"}]
mixed_exp=fixture();mixed_exp["D"]["target_evidence"]["observations"][0]["clause"]=mixed_quote
case("other_state_kind_limits_reference_business",lambda:states(audit(mixed_exp,mixed_cat,other,{"D":mixed_quote})),["correct_target","matched"])
mixed_exp_none=copy.deepcopy(mixed_exp);mixed_exp_none["D"]["query_constraints"]["state_kind"]=None
case("other_declared_attribute_limits_reference_business",lambda:states(audit(mixed_exp_none,mixed_cat,other,{"D":mixed_quote})),["correct_target","matched"])
report={"created_at_utc":datetime.now(timezone.utc).isoformat(),"scope":"synthetic-only evidence audit; no search calls, no held-out reads",
"source_sha256":{"evidence_validation.py":hashlib.sha256((ROOT/"evidence_validation.py").read_bytes()).hexdigest()},
"executed":len(results),"passed":sum(r["passed"] for r in results),"failed":sum(not r["passed"] for r in results),"results":results}
suffix=sys.argv[1] if len(sys.argv)>1 else "01"
with (Path(__file__).parent/f"evidence-boundary-{suffix}.json").open("x",encoding="utf8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({k:report[k] for k in ("executed","passed","failed")}))
for r in results:
    if not r["passed"]:print(json.dumps(r,ensure_ascii=False))
raise SystemExit(1 if report["failed"] else 0)
