"""Independent payment-action/document-role and ambiguity contrast probes."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/"service"))
from doc_service.search_intent import query_constraints,explain
cases=[
("single_payment_action","무지 카드 정산은 완료했나요?",False,None,["무지","카드"]),
("single_payment_document","정산서에서 무지 카드 정산은 완료했나요?",False,"payment",["무지","카드"]),
("multiple_payment_action","무지 카드 정산은 완료했나요? 나루 배관 교체는 완료했나요?",True,None,[]),
("multiple_payment_action_reversed","나루 배관 교체는 완료했나요? 무지 카드 정산은 완료했나요?",True,None,[]),
("multiple_explicit_payment_document","정산서에서 무지 카드 정산은 완료했나요? 나루 배관 교체는 완료했나요?",True,None,[]),
("multiple_document_and_filter","정산서에서 무지 카드 정산은 완료했나요? 나루 배관 교체가 미완료인 기록을 찾아줘.",True,None,[]),
("multiple_document_and_filter_reversed","나루 배관 교체가 미완료인 기록을 찾아줘. 정산서에서 무지 카드 정산은 완료했나요?",True,None,[]),
("background_payment_report","무지 카드 정산을 완료한 일과 별도로, 나루 배관 교체가 완료됐나요?",False,None,["나루","배관"]),
("payment_followup_quantity","무지 카드 정산은 완료했나요? 수량도 알려줘.",False,None,["무지","카드"])
]
results=[]
for name,q,ambiguous,role,target in cases:
    c=query_constraints(q)
    documents=[{"text":heading+"\n무지 카드 정산은 완료했다. 나루 배관 교체는 미완료다.","metadata":{"title":heading,"category":"","tags":[]}}
        for heading in ["정산 기록","제안 초안"]]
    explained=[explain(q,d) for d in documents]
    ok=c.get("focus_ambiguous",False)==ambiguous and c["document_role_requirement"]==role and c["target_terms"]==target
    if ambiguous:
        ok=ok and all(c[k] is None for k in ["state","state_requirement","state_kind","action"]) and all(
            e["state"]["status"]=="unknown" and not e["state"]["evidence"] and not e["target_evidence"]["observations"] for e in explained)
    else:
        ok=ok and c["question_mode"]=="inquiry" and c["state_requirement"] is None
    results.append({"name":name,"query":q,"expected":{"ambiguous":ambiguous,"role":role,"target":target},"actual":c,
       "state_results":[e["state"] for e in explained],"passed":bool(ok)})
report={"finished_at_utc":datetime.now(timezone.utc).isoformat(),"scope":"Synthetic-only helper calls; no service search dispatch or evaluation.",
"executed":len(results),"passed":sum(r["passed"] for r in results),"failed":sum(not r["passed"] for r in results),"results":results,
"source_sha256":{f:hashlib.sha256((ROOT/"service/doc_service"/f).read_bytes()).hexdigest() for f in ["search_focus.py","search_scope.py","search_intent.py"]}}
with (Path(__file__).parent/"payment-ambiguity-01.json").open("x",encoding="utf8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({k:report[k] for k in ["executed","passed","failed"]}))
for r in results:
    if not r["passed"]:print(json.dumps(r,ensure_ascii=False))
raise SystemExit(1 if report["failed"] else 0)
