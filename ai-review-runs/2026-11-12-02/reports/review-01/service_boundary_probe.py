"""Independent reviewer probes against public parsing/evidence helpers only."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys,traceback
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"service"))
from doc_service.search_intent import query_constraints,target_evidence
results=[]
def run(name,q,text,expected_states=None,expect_unresolved=False):
    try:
        c=query_constraints(q);e=target_evidence(c,text)
        actual=sorted({x["state"] for x in e["observations"]})
        ok=(actual==sorted(expected_states)) if expected_states is not None else (not c["target_terms"])
        results.append({"name":name,"query":q,"text":text,"constraints":c,"observations":e["observations"],
        "expected_states":expected_states,"expect_unresolved_target":expect_unresolved,"actual_states":actual,"passed":ok})
    except Exception:
        results.append({"name":name,"exception":traceback.format_exc(),"passed":False})
q="예담 게시판 교체 승인 여부"
for link in ["받았지만","받았고","받았는데"]:
    run("unrelated_unavailable_"+link,q,f"예담 게시판 교체는 승인을 {link} 배송은 불가했다.",["approved"])
run("unrelated_inability_in_same_clause",q,"예담 게시판 교체는 승인을 받았는데 배송을 할 수 없었다.",["approved"])
run("same_sentence_property_negation",q,"예담 게시판 교체는 승인을 받았으나 아직 설치하지 않아 미완료다.",["approved"])
run("same_sentence_negative_completion","예담 게시판 교체 완료 여부","예담 게시판 교체는 승인을 받았으나 아직 설치하지 않아 미완료다.",["not_done"])
run("new_business_after_anchor","예담 게시판 교체 완료 여부","예담 게시판 교체는 승인됐지만 지음 환기 교체는 완료했다.",[])
run("new_business_same_action","예담 게시판 교체 승인 여부","예담 게시판 교체는 미승인이나 지음 환기 교체는 승인됐다.",["not_approved"])
run("uncertain_double_negative",q,"예담 게시판 교체는 승인되지 않은 것은 아니다.",["uncertain"])
run("multiple_independent_state_inquiries","예담 게시판 교체는 완료했나요? 지음 환기 교체는 완료했나요?","지음 환기 교체는 완료했다.",None,True)
run("reversed_multiple_independent_state_inquiries","지음 환기 교체는 완료했나요? 예담 게시판 교체는 완료했나요?","예담 게시판 교체는 완료했다.",None,True)
run("quoted_location_main","“지음 환기 교체 완료”를 정리한 자료에서, 예담 게시판 교체 완료 여부를 알려줘.","예담 게시판 교체는 완료했다.",["done"])
run("inquiry_not_filter","예담 게시판 교체가 승인을 받은 건가요?","예담 게시판 교체는 승인을 받았다.",["approved"])
run("source_question_not_assertion",q,"예담 게시판 교체가 승인을 받은 건가요?",["uncertain"])
report={"scope":"Synthetic parsing/evidence helper probes only; no search dispatch/evaluation/held-out reads",
"finished_at_utc":datetime.now(timezone.utc).isoformat(),"executed":len(results),"passed":sum(r["passed"] for r in results),
"failed":sum(not r["passed"] for r in results),"results":results,
"source_sha256":{f:hashlib.sha256((ROOT/"service/doc_service"/f).read_bytes()).hexdigest() for f in ["search_focus.py","search_scope.py","search_intent.py"]}}
suffix=sys.argv[1] if len(sys.argv)>1 else "01"
with (Path(__file__).parent/f"service-boundary-{suffix}.json").open("x",encoding="utf8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({k:report[k] for k in ("executed","passed","failed")}))
for r in results:
    if not r["passed"]:print(json.dumps({k:r.get(k) for k in ("name","actual_states","expected_states","expect_unresolved_target","constraints")},ensure_ascii=False))
raise SystemExit(1 if report["failed"] else 0)
