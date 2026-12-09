"""Saved-only, post-evaluation semantic review. Stdlib; no service/scoring imports.

This script materializes the reviewer's source-based findings. It reads frozen
artifacts, verifies narrow report provenance, and writes only the two named
review deliverables. It does not search, score, run tests, or alter labels.
"""
import collections
import datetime
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
SOURCE_PATHS = [
    "holdout/bundle/tasks.json",
    "holdout/bundle/assets/metadata.json",
    "holdout/authoring/documents-raw.json",
    "holdout/annotations/evidence-catalog.json",
    "holdout/annotations/task-focus.json",
    "holdout/authoring/gold-review.json",
    "holdout/authoring/QA-NOTES.md",
    "reports/holdout-01/summary.json",
    "reports/holdout-01/evidence-audit.json",
    "reports/holdout-01/paired-results.jsonl",
    "reports/holdout-01/responses.jsonl",
    "reports/saved-result-diagnostics.json",
    "reports/holdout-scope-results.md",
    "reports/post-run-audit-01.json",
    "reports/development-fixed-case-diagnostics.json",
]
source_bytes = {p: (ROOT / p).read_bytes() for p in SOURCE_PATHS}
source_hashes = {p: hashlib.sha256(b).hexdigest() for p, b in source_bytes.items()}


def read_json(p):
    return json.loads(source_bytes[p].decode("utf-8-sig"))


def read_jsonl(p):
    return [json.loads(line) for line in source_bytes[p].decode("utf-8-sig").splitlines() if line]


tasks = read_json("holdout/bundle/tasks.json")
paired = read_jsonl("reports/holdout-01/paired-results.jsonl")
rows = {x["task_id"]: x for x in paired}
summary = read_json("reports/holdout-01/summary.json")
audit = read_json("reports/holdout-01/evidence-audit.json")
audits = {x["task_id"]: x for x in audit["details"]}
numeric = read_json("reports/post-run-audit-01.json")
diagnostics = read_json("reports/saved-result-diagnostics.json")["datasets"]["holdout"]
catalog = read_json("holdout/annotations/evidence-catalog.json")
refs = {x["evidence_id"]: x for x in catalog["entries"]}
documents = {x["doc_id"]: x for x in read_json("holdout/authoring/documents-raw.json")["documents"]}
focus = {x["task_id"]: x for x in read_json("holdout/annotations/task-focus.json")["rows"]}
metadata = {x["doc_id"]: x["recorded_ai_response"] for x in read_json("holdout/bundle/assets/metadata.json")}
qa = read_json("holdout/authoring/gold-review.json")
development = read_json("reports/development-fixed-case-diagnostics.json")
raw_responses = read_jsonl("reports/holdout-01/responses.jsonl")
raw_response_map = {(x["arm"], x["request_id"]): x["response"] for x in raw_responses}
arms = ["body", "metadata", "improved"]
checks = []


def verify(name, condition):
    if not condition:
        raise ValueError(name)
    checks.append(name)


def explanations(tid):
    return rows[tid]["improved"]["candidate_explanations"]


def constraint(tid):
    return next(iter(explanations(tid).values()))["query_constraints"]


def ranking(tid, arm="improved"):
    return [{"doc_id": x["doc_id"], "score": x["score"]} for x in rows[tid][arm]["response"]["data"]["results"]]


verify("saved numeric audit passed, 22926 checks, no failures", numeric["passed"] and numeric["checks"] == 22926 and not numeric["failures"])
verify("72 frozen task rows match paired rows", len(tasks) == len(paired) == 72 and all(all(rows[t["task_id"]][k] == v for k, v in t.items()) for t in tasks))
verify("36 sources, 150 references, 72 focus rows", len(documents) == 36 and len(refs) == 150 and len(focus) == 72)
verify("QA 72 tasks, 864 candidate judgments, 122 accepted pairs", qa["reviewed_tasks"] == 72 and len(qa["candidate_judgments"]) == 864 and sum(x["accepted"] for x in qa["candidate_judgments"]) == 122)
for ref in refs.values():
    verify("source quote unique: " + ref["evidence_id"], documents[ref["doc_id"]]["text"].count(ref["quote"]) == 1)
for row in paired:
    for arm in arms:
        response = row[arm]["response"]
        verify(f"raw response matches pair: {row['task_id']}/{arm}", raw_response_map[(arm, response["request_id"])] == response)

answerable = [x for x in paired if x["answerability"] == "answerable"]
unanswerable = [x for x in paired if x["answerability"] == "unanswerable"]
verify("60 answerable, 12 unanswerable", len(answerable) == 60 and len(unanswerable) == 12)
confirmed_arms = {}
for arm in arms:
    saved = summary["arms"][arm]
    confirmed = {
        "hit1_correct": sum(x[arm]["hit1"] for x in answerable),
        "hit3_correct": sum(x[arm]["hit3"] for x in answerable),
        "mrr": sum(x[arm]["rr"] for x in answerable) / len(answerable),
        "gold_retrieved": sum(x[arm]["rank"] is not None for x in answerable),
        "false_positive": sum(bool(x[arm]["false_positive"]) for x in unanswerable),
        "correct_empty": sum(bool(x[arm]["correct_empty"]) for x in unanswerable),
    }
    verify("saved metrics aggregation: " + arm, all(math.isclose(v, saved[k], abs_tol=1e-12) for k, v in confirmed.items()))
    confirmed_arms[arm] = {**confirmed, "top_tie_count": saved["top_tie_count"], "gold_in_top_tie": saved["gold_in_top_tie"]}

loss_reasons = {
    "AJ016": "정답의 본문·필드 빈도 우위가 사라져 서고 한 단어만 같은 7개 문서가 동점이다. 동백봉함 약칭과 일을 대상에 함께 넣어 정답의 완료보고 인용도 대상 불일치로 제외했다. 날짜 역할 질문을 completion inquiry로 분류했지만 상태·시간 점수는 모두 unknown이다.",
    "AJ027": "정답 AI008은 전체 8구역 미완료를 명시하고 AI002는 동쪽 2구역 완료만 말한다. 두 문서의 날짜 지원과 unique overlap 7이 같아 공동 1위가 됐다. 요청 전체 범위를 part/여덟 구역으로 잘못 읽어 질문 적합성의 차이를 살리지 못했다.",
    "AJ029": "정답 AI008은 도구실 문을 등진 방향을 명시한다. 개선 출력은 급수·은모래 2개만 매칭하고, 서고 북쪽 설명의 쪽을까지 매칭한 AI001에 3개 점수를 주었다. 같은 단어의 본문·제목·태그 중복 기여가 사라져 메타데이터의 정답 우위도 사라졌다.",
    "AJ055": "승인을 얻지 못한 요청을 approved로 반전했다. 10월 23일 부정 상태인 두 정답은 contradicted, 10월 30일 승인 문서는 supported가 된다. 날짜 불일치보다 상태 점수 차가 커 AI024가 1위이고 첫 정답이 11위다.",
    "AJ057": "거절된 까닭을 approved 필터로 잘못 해석했다. 출처 표기 누락으로 거절한 AI005는 contradicted, 후일 승인한 AI006은 supported가 된다. AI011의 거절당했다와 AI012의 승인이 있었다도 uncertain으로 읽힌다.",
    "AJ060": "실제로 봉인한 결과라는 완료 조건과 뒤 문장의 배경 구분을 놓쳤다. 상태 kind가 null이어서 계획 AI003/AI009와 실제 보고 AI004/AI010이 같은 6개 단어로 동점이다.",
    "AJ062": "운반표 네 장을 붙였다는 정답보다 수량을 뜻하지 않는다는 AI017의 일반 문장이 붙인·수량을·운반·운반표 4개를 맞춘다. AI024의 제목·태그 부착 기여는 unique overlap 2개로 압축되어 회의·소문 문서가 앞선다.",
}
loss_refs = {"AJ016": ["ER015", "ER042"], "AJ027": ["ER009", "ER031", "ER032"], "AJ029": [], "AJ055": ["ER070", "ER093", "ER097"], "AJ057": ["ER018", "ER022", "ER045", "ER049"], "AJ060": ["ER013", "ER017", "ER036", "ER040"], "AJ062": ["ER075", "ER098"]}
losses = []
for tid in summary["pairs"]["metadata_to_improved"]["lost_ids"]:
    row = rows[tid]
    top = ranking(tid)[0]["score"]
    best_gold = max(explanations(tid)[d]["score"] for d in row["accepted_document_ids"])
    is_tie = top == best_gold
    verify("loss classification: " + tid, is_tie == row["improved"]["gold_in_top_tie"])
    losses.append({
        "task_id": tid, "query": row["query"], "gold": row["accepted_document_ids"],
        "rank_before": row["metadata"]["rank"], "rank_after": row["improved"]["rank"],
        "classification": "top_tie_collapse" if is_tie else "strict_score_degradation",
        "top_score": top, "best_gold_score": best_gold,
        "top_tie_ids": row["improved"]["top_tie_ids"],
        "metadata_ranking": ranking(tid, "metadata"), "improved_ranking": ranking(tid),
        "query_constraints": constraint(tid), "reason": loss_reasons[tid],
        "source_references": [refs[e] for e in loss_refs[tid]],
    })
verify("3 tie losses and 4 strict-score losses", collections.Counter(x["classification"] for x in losses) == {"top_tie_collapse": 3, "strict_score_degradation": 4})


def cohort_summary(items):
    result = {"tasks": len(items), "task_ids": [x["task_id"] for x in items]}
    for key in ["counts", "polarity_counts", "scope_counts", "requirement_fit_counts", "requirement_summary_counts"]:
        c = collections.Counter()
        for item in items:
            c.update(item[key])
        result[key] = dict(c)
    result["used_evidence_occurrences"] = sum(result["counts"].values())
    result["focus_status_counts"] = dict(collections.Counter(x["focus_target_status"] for x in items))
    return result


applicable = [x for x in audit["details"] if x.get("status") == "applicable"]
strict = [x for x in applicable if x["basis"] == "labelled_state_question"]
cohorts = {"strict_state_labels": cohort_summary(strict), "all_actual_evidence_and_state_labels": cohort_summary(applicable)}
verify("official all-evidence counts reproduced", cohorts["all_actual_evidence_and_state_labels"]["counts"] == audit["used_evidence_counts"] and cohorts["all_actual_evidence_and_state_labels"]["polarity_counts"] == audit["polarity_counts"])
ledger = []
for task in applicable:
    for u in task["used_evidence"]:
        source_refs = [refs[e] for e in u["matched_evidence_ids"]]
        source_states = sorted(set(r["state"] for r in source_refs))
        raw_state_match = sorted(u["declared_states"]) == source_states
        record = {
            "task_id": task["task_id"], "query": rows[task["task_id"]]["query"],
            "cohort_basis": task["basis"], "doc_id": u["doc_id"],
            "is_gold_document": u["is_gold_document"], "clause": u["clause"],
            "channels": u["channels"], "target_status": u["status"],
            "declared_states": u["declared_states"], "claim_scope_actual": u["claim_scope"],
            "fits_actual": u["fits"], "official_polarity": u["polarity"],
            "official_scope_check": u["claim_scope_check"], "official_requirement_check": u["requirement_check"],
            "source_references": source_refs,
            "source_context_review": "full source text inspected; source quote and business/action/state/scope confirmed for this review",
            "supplemental_source_state_match_only": raw_state_match,
            "supplemental_source_states": source_states,
            "supplemental_limit": "Does not turn wrong-business or wrong-scope evidence into valid query support; official metrics unchanged.",
        }
        ledger.append(record)
official_mismatches = [x for x in ledger if any(x[k]["status"] == "mismatched" for k in ["official_polarity", "official_scope_check", "official_requirement_check"])]
scope_gated = [x for x in ledger if x["target_status"] == "correct_target" and x["official_scope_check"]["status"] == "mismatched"]
wrong = [x for x in ledger if x["target_status"] == "wrong_target"]
verify("104 occurrences, 40 wrong business, 4 in gold", len(ledger) == 104 and len(wrong) == 40 and sum(x["is_gold_document"] for x in wrong) == 4)
verify("7 scope-gated source states agree without changing unavailable", len(scope_gated) == 7 and all(x["supplemental_source_state_match_only"] and x["official_polarity"]["status"] == "unavailable" for x in scope_gated))

missing_reason = {
    "AJ015": "대상 결합 누락: 질문의 토의가 대상어에 섞이고, 본문의 반복 점검 동작에서 사업명 일부가 잘려 같은 조명 업무를 different_or_unresolved_target으로 제외.",
    "AJ019": "옮겨지지 않은 상태라는 미완료 질문을 state_kind=null/question_mode=none으로 읽어 참조를 관찰하지 않음.",
    "AJ022": "검수가 반복된 문장에서 아홉 상자...를 대상 표현으로 잡아 갈매기 냉장상자 사업명과 결합 실패. 요청 수량 9/9도 누락.",
    "AJ025": "다 놓았는지라는 완료 문의를 인식하지 않아 kind=null, 요청 부분·수량도 미추출.",
    "AJ031": "돌려준 기록과 숫자 8개 조건을 완료 필터로 인식하지 못함.",
    "AJ036": "거두었는지 문의와 조명시행 배경 문장을 구분하지 못해 kind=null, scope=unspecified. 문서 1위와 근거 0건이 공존.",
    "AJ046": "교체한 기록이라는 수행 완료 조건을 인식하지 못해 kind=null; 앞줄 4/10 미추출.",
    "AJ048": "연결한 사실을 완료로 인식하지 못해 kind=null; 7가닥 미추출.",
    "AJ052": "시행 허가를 받았나요라는 승인 문의를 인식하지 못해 kind=null. 10월 24일 숫자 일치만으로 1위여도 거부 근거는 없음.",
    "AJ054": "세운 내용이라는 수행 완료 조건을 인식하지 못해 kind=null; 입구 2/7 미추출.",
    "AJ060": "실제로 봉인한 결과를 인식하지 못해 kind=null; 동백봉함 배경도 남고 10봉투 전체 미추출.",
    "AJ064": "회의 무렵의 회의를 action=meeting으로 잡고 target_terms=[]가 되어 실제 업무의 미확인 완료 소식을 action 불일치로 제외.",
    "AJ065": "시행 허가가 났는지 문의를 인식하지 못해 kind=null; 운반부착 배경도 남음.",
}
missing_tasks = []
for t in diagnostics["tasks"]:
    if not t["gold_all_references_unused"]:
        continue
    tid = t["task_id"]
    rlist = [x for x in diagnostics["references"] if x["task_id"] == tid]
    missing_tasks.append({
        **t, "query_constraints": constraint(tid), "improved_rank": rows[tid]["improved"]["rank"],
        "source_based_finding": missing_reason[tid],
        "references": [{"doc_id": x["doc_id"], "evidence_id": x["evidence_id"], "source": x["reference"], "stage": x["stage"], "excluded": x["excluded"], "observed": x["observed"]} for x in rlist],
        "expected": "Keep source factual state available separately from requested fit; unknown/missing is not semantic success.",
    })
verify("13 tasks with all gold references unused", len(missing_tasks) == 13)
reference_coverage = []
for x in diagnostics["references"]:
    tid = x["task_id"]
    scope = x["reference"].get("claim_scope", {})
    request = focus[tid].get("requested_scope", {})
    role = "source_fact_for_target_business; assess requested fit separately"
    if request.get("extent") == "part" and scope.get("extent") == "whole" and x["reference"]["state"] == "not_done":
        role = "compatible_context: whole not_done does not contradict requested partial done; not individually necessary for a partial result"
    elif request.get("extent") == "whole" and scope.get("extent") == "part":
        role = "partial_completion_context: does not establish whole completion or alone prove whole not_done"
    reference_coverage.append({"task_id": tid, "doc_id": x["doc_id"], "evidence_id": x["evidence_id"], "stage": x["stage"], "source": x["reference"], "role_for_query": role, "observed": x["observed"], "excluded": x["excluded"]})
verify("58 reference occurrences and 32 unused reference occurrences", len(reference_coverage) == 58 and sum(x["stage"] != "used_verified_business" for x in reference_coverage) == 32)

form_mismatches = []
for x in summary["semantic_diagnostics"]["details"]:
    if not x["form_correct"]:
        form_mismatches.append({"task_id": x["task_id"], "query": rows[x["task_id"]]["query"], "frozen_question_form": x["question_form"], "expected_mode": x["expected_mode"], "expected_state": x["expected_state"], "actual_constraints": x["actual"]})

no_answer_reason = {
    "AJ005": "업무 자체의 원문 근거 없음", "AJ009": "업무 자체의 원문 근거 없음", "AJ034": "업무 자체의 원문 근거 없음", "AJ043": "업무 자체의 원문 근거 없음", "AJ068": "업무 자체의 원문 근거 없음", "AJ072": "업무 자체의 원문 근거 없음",
    "AJ035": "포장틀 회수 운반비 최종 합계·결제 금액의 숫자가 원문에 없음",
    "AJ008": "ER057은 9월 13일 전체 10장 미완료이고, ER056은 앞줄 4장만 완료",
    "AJ021": "ER025/ER048은 3포대 회수 사실이나 총량/업무 전체 종료는 말하지 않음",
    "AJ030": "ER015/ER042는 10월 11일 수행, 10월 13일 보고 수신; 요구한 13일 수행 사실 없음",
    "AJ053": "ER132는 9월 14일 전체 7기둥 미완료이고 ER131은 입구 2기둥만 완료",
    "AJ059": "ER115/ER142는 10월 13일 설치, 10월 15일 접수; 요구한 15일 설치 사실 없음",
}
unanswerable_review = [{"task_id": x["task_id"], "query": x["query"], "frozen_gold": [], "source_based_assessment": no_answer_reason[x["task_id"]], "all_arms_false_positive": all(x[a]["false_positive"] for a in arms), "improved_top": ranking(x["task_id"])[:3], "improved_constraints": constraint(x["task_id"])} for x in unanswerable]


def quoted(eid):
    ref = refs[eid]
    return {"evidence_id": eid, "doc_id": ref["doc_id"], "quote": ref["quote"], "source_state": ref["state"], "claim_scope": ref.get("claim_scope")}


cases = [
    {"id": "C1", "priority": "P1", "title": "일반어 시행이 업무 대상을 대체", "tasks": ["AJ056", "AJ070"],
     "source_quotes": [quoted(e) for e in ["ER005", "ER008", "ER030", "ER033", "ER105", "ER108", "ER130", "ER133"]],
     "observed": "두 질문 모두 target_terms=['시행']. 다른 업무 근거 19+21=40건, 정답 문서 안에서도 4건을 target_observation/ranking_state/requirement_fit에 사용한다. AJ056/AI008은 정답 업무의 허가 ER030을 놓치고 달무리 승인 ER033만 사용한다.",
     "expected": "은모래 급수 전환 또는 아롱길 안내기둥 세움을 특정하고 각 업무의 승인 인용만 해당 질문의 지지로 사용. 사업명 안에 시행이 실제 포함된 AJ023은 보존.",
     "reason": "후치한 업무명보다 승인 표현 앞 일반어가 target으로 남은 사실이 저장 constraints에 보인다. 1위 적중 두 건은 오염 없는 근거 사용을 뜻하지 않는다."},
    {"id": "C2", "priority": "P1", "title": "부정 요청을 승인 조건으로 반전", "tasks": ["AJ055", "AJ057", "AJ028"],
     "source_quotes": [quoted(e) for e in ["ER070", "ER093", "ER097", "ER018", "ER022", "ER101", "ER105"]],
     "observed": "승인을 얻지 못한 / 거절된 까닭 / 처음 받지 못한 이유 모두 actual state_requirement=approved. AJ055 gold 1→11, AJ057 1→3, AJ028 2→3. 날짜가 다른 후일 승인이 supported로 올라온다.",
     "expected": "AJ055는 not_approved 필터. AJ057/AJ028은 거절 이유를 담은 과거 문서가 필요하며 후일 승인으로 대체하면 안 됨. frozen other labels를 바꾸지 않고 원문 불일치로 기록.",
     "reason": "기각·부정 요청의 상태와 source 관찰 상태를 독립적으로 해석해야 한다. 현재 AI017/AI023의 not_approved 자체는 맞지만 잘못 읽힌 질문 때문에 fit=contradicted."},
    {"id": "C3", "priority": "P1", "title": "확정 사실을 uncertain으로 축소", "tasks": ["AJ007", "AJ018", "AJ020", "AJ055", "AJ057", "AJ067", "AJ070"],
     "source_quotes": [quoted(e) for e in ["ER115", "ER142", "ER053", "ER076", "ER141", "ER074", "ER045", "ER049", "ER028", "ER126"]],
     "observed": "공식 상태 불일치 10건은 모두 declared_state=uncertain. AJ007은 실제 접수 완료보고 두 건 모두 uncertain/fit=unknown이며 가정문 AI027과 같은 상태 점수를 받는다.",
     "expected": "실제 보고의 완료를 done으로, 명시 승인·거부를 approved/not_approved로 유지한다. 가정·전언 미확인 인용은 uncertain으로 유지하고 문장별 화자·보고 사건·시점을 구분한다.",
     "reason": "불확실성이 명시된 원문이 아닌데 no_asserted_state_predicate가 기록돼 있다. inquiry라 fit=unknown이 정상일 수 있어도 source 관찰 상태까지 uncertain이면 손실이다."},
    {"id": "C4", "priority": "P2", "title": "원문 범위와 요청 적합성을 분리", "tasks": ["AJ027", "AJ061", "AJ021"],
     "source_quotes": [quoted(e) for e in ["ER009", "ER031", "ER032", "ER025", "ER048"]],
     "observed": "여덟 구역 전체가 part/여덟 구역으로, 동쪽 두 구역이 part/두 구역으로 읽히며 수량·총량·단위를 잃는다. 7건은 literal done/not_done는 원문과 같아도 공식 polarity/fit은 scope 때문에 unavailable. AJ061의 요청 2구역과 원문 두 구역도 다른 part_label이라 fit=unknown.",
     "expected": "전체=(whole,8,8,구역), 동쪽=(part,2,8,구역,동쪽). 전체 미완료는 부분 완료와 양립한다. 3포대 회수 사실만으로 3포대가 전체였다고 확대하지 않는다.",
     "reason": "원문 claim_scope 정확성, 원문 state, 요청 requested_scope, 둘의 fit은 별도 축이다. scope 오류가 있어 state 비교가 unavailable인 것을 정답이나 오류 0건으로 해석하면 안 된다."},
    {"id": "C5", "priority": "P2", "title": "문서 적중 뒤 근거 누락", "tasks": list(missing_reason),
     "source_quotes": [quoted(e) for e in ["ER061", "ER088", "ER082", "ER067", "ER090", "ER019", "ER046", "ER120", "ER143", "ER072", "ER099"]],
     "observed": "정답 근거가 있는 상태 질문 27개 중 13개는 모든 참조 미사용. 10개는 mode/kind=null 경로, 나머지 AJ015/AJ022/AJ064는 대상·동작 결합에서 배제. 사용 26/58, 결합 제외 8, 관찰도 제외도 안 된 24.",
     "expected": "옮겨지지 않은, 다 놓았는지, 거두었는지, 돌려준, 교체한, 연결한, 세운, 봉인한, 허가를 받았나요/났는지의 제한된 변형군을 별도 개발 예제로 다룬다. 회의 무렵이라는 배경 동작이 실제 업무를 대체하지 않게 한다.",
     "reason": "AJ015/AJ036/AJ052의 Hit@1 개선은 상태 근거 회수 개선이 아니다. 원문 가정/미확인도 적절한 observed_state=uncertain으로 표시해야지 아무 증거도 없는 것을 성공으로 세면 안 된다."},
    {"id": "C6", "priority": "P2", "title": "수행일·보고일·작성일과 무정답 처리", "tasks": ["AJ030", "AJ059", "AJ008", "AJ053", "AJ035"],
     "source_quotes": [quoted(e) for e in ["ER015", "ER042", "ER115", "ER142", "ER057", "ER132"]],
     "observed": "무정답 12개 전부 모든 arm에서 결과를 반환했다. AJ059/AI034는 10월 15일 접수 날짜만으로 time=supported이고 state kind=null. AJ030/AI004는 time=unknown이지만 여전히 1위 반환.",
     "expected": "수행 10/13, 접수 10/15, 작성 10/17 역할을 구분해 설치일 10/15 요구를 지원하지 않는다. 부족한 근거, 명시 반대 사실, 존재하지 않는 업무를 구분해 근거 있는 결과를 낼 수 없음을 표현한다.",
     "reason": "날짜 문자열 존재와 요청 사건의 날짜 일치는 다르며 unknown 결과를 항상 반환하면 abstention을 평가하는 12건에서 실패한다."},
    {"id": "C7", "priority": "P3", "title": "필드 중복 압축·조사형 때문에 관련 단서 손실", "tasks": ["AJ029", "AJ062", "AJ016", "AJ071"],
     "source_quotes": [
         {"doc_id": "AI008", "quote": "현장의 방향은 도구실 문을 등지고 선 기준이다."},
         {"doc_id": "AI001", "quote": "이번 회의의 좌석표는 회색 표지의 부록이며, 도면에 적힌 북쪽 표시는 출입문 쪽을 가리킨다."},
         {"doc_id": "AI017", "quote": "봉투의 번호는 물품 수량을 뜻하지 않고 재질 이름 옆에 붙인 구분 기호다."},
         quoted("ER098"), quoted("ER048"),
     ],
     "observed": "AJ029는 급수·은모래가 제목/태그에도 있어도 unique 2개뿐이고 일반 쪽을이 있는 AI001이 이긴다. AJ062는 수량을 뜻하지 않는 문장이 수량 질문보다 높은 점수. AJ071은 흙회수를 질문과 흙회수 태그가 있어도 AI012 lexical matches=0, score=0이어서 전 arm 미회수.",
     "expected": "업무 약칭·조사형, 필드별 식별 정보, 답에 필요한 역할·수량·위치 단서를 한정해 점검한다. 일반 단어 빈도를 정답 근거 충족과 혼동하지 않는다.",
     "reason": "저장 policy는 unique overlap이므로 메타데이터 arm의 필드별 빈도 우위가 유지되지 않는다. 이 해석은 saved score/matched_terms에 근거한 원인 추론이며 서비스 재실행으로 검증하지 않았다."},
]
for case in cases:
    for quote in case["source_quotes"]:
        verify("case quote contained: " + case["id"] + "/" + quote["doc_id"], quote["quote"] in documents[quote["doc_id"]]["text"])

gain_notes = {
    "AJ015": "1위 개선이나 gold reference 0/2; binding 누락", "AJ020": "기대 시점 미확인 원문 2/2 사용, 다른 날짜 승인 ER141의 uncertain 오류는 잔존",
    "AJ032": "예정일과 문서 작성일 단서를 가진 계획 문서 1위; 상태 추출 개선의 증거는 아님",
    "AJ036": "1위 개선이나 gold reference 0/2; 문의·배경 분리 누락", "AJ038": "1위 개선이나 1/2만 사용; ER012 결합 제외",
    "AJ051": "예정일과 작성일 단서로 계획 문서 1위; 완료 사실 판별의 증거는 아님",
    "AJ052": "1위 개선이나 gold reference 0/2; 허가 문의 미인식", "AJ056": "1위 개선이나 다른 업무 19건 사용; AI008에는 다른 업무 승인만 사용",
    "AJ067": "정답 근거 2/2를 사용하나 AI007 ER028의 명시 거부를 uncertain으로 읽음",
}
development_review = {
    "source": "reports/development-fixed-case-diagnostics.json",
    "fixed_target_cases": [x["task_id"] for x in development["after"]["target_cases"]],
    "wrong_business_before": development["before"]["limited_counts"]["fixed_target_wrong_business_observations"],
    "wrong_business_after": development["after"]["limited_counts"]["fixed_target_wrong_business_observations"],
    "fact_occurrences": [{"task_id": x["task_id"], "doc_id": x["doc_id"], "evidence_id": x["evidence_id"], "cohort": x["cohort"], "declared_states_current": x["declared_states_for_reference"], "official_checks_current": [{"polarity": u["polarity"]["status"], "scope": u["claim_scope_check"]["status"], "fit": u["requirement_check"]["status"]} for u in x["used_reference_checks"]]} for x in development["after"]["fact_cases"]],
    "interpretation": "개발 고정 4건의 타업무 사용은 37→0, 과거 공식 불일치 10건은 source state 일치. 보조 2건도 current done이나 exact scope 미일치로 공식 polarity/fit unavailable. 새 holdout 오류 0건이나 일반화를 뜻하지 않는다. 이 리뷰는 개발 원문을 다시 판정하지 않고 저장된 좁은 진단을 확인했다.",
}
source_disagreements = {
    "material_gold_or_catalog_disagreements_found": [],
    "status": "No material disagreement substantiated in this post-evaluation source inspection; not a guarantee of perfect annotation.",
    "review_scope": "All 36 source contexts, 72 task requests/gold sets and 150 catalog entries inspected; all flagged losses, official mismatches, and unused gold-reference occurrences examined. The 864 candidate judgments were not independently re-authored in this review.",
    "measurement_caveats": [
        "AJ028/AJ057 are frozen other labels, so negative-reason request reversal lies outside the official 19/32 question-form score; retain those labels.",
        "Reference coverage includes compatible whole/part context, not only claims individually necessary to answer a query.",
        "The 7 scope-gated observations have correct literal states but unavailable official polarity/fit; supplementary source comparison does not retrofit official metrics.",
    ],
    "frozen_labels_and_metrics_preserved": True,
}
limits = [
    "Saved-only post-evaluation inspection; no service, search, scoring-library, network or test calls and no new evaluation.",
    "This reviewer saw labels and results; this is not a second blind evaluation or independent re-authoring of all 864 candidate decisions.",
    "All documents are fictional; 60 answerable and 12 unanswerable queries do not establish production performance or statistical significance.",
    "Candidate-explanation evidence counts are query/document/clause occurrences, deduplicated across channels by the saved audit; not unique facts or returned-answer counts.",
    "Numeric audit and authoring QA verify their specified properties. Neither is proof of semantic accuracy, and repeated consistency can repeat the same error.",
    "Causal descriptions derive from saved constraints, evidence, scores and source text; no changed-code counterfactual experiment was run.",
]
report = {
    "review_id": "execution16-post-evaluation-semantic-review",
    "created_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "status": "WRITE-STOP",
    "semantic_verdict": "NOT_CLEARED: remaining source-grounded semantic failures, omissions and unsupported result returns",
    "service_calls": 0, "search_calls": 0, "scoring_library_calls": 0, "network_calls": 0, "test_calls": 0,
    "source_sha256": source_hashes,
    "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "numeric_audit": {"passed": numeric["passed"], "checks": numeric["checks"], "failures": len(numeric["failures"]), "meaning": "saved numeric/provenance audit, not semantic certification"},
    "authoring_qa": {"tasks": 72, "candidate_judgments": 864, "accepted_pairs": 122, "source_references": 150, "meaning": "saved authoring checks confirmed; annotation truth not guaranteed"},
    "metrics_confirmed": {"answerable": 60, "unanswerable": 12, "arms": confirmed_arms, "metadata_to_improved": summary["pairs"]["metadata_to_improved"], "mrr_delta": confirmed_arms["improved"]["mrr"] - confirmed_arms["metadata"]["mrr"]},
    "cohorts": cohorts,
    "literal_observed_state_counts": dict(collections.Counter(s for x in ledger for s in x["declared_states"])),
    "official_state_mismatch_count": sum(x["official_polarity"]["status"] == "mismatched" for x in ledger),
    "official_state_mismatch_current_values": [{"task_id": x["task_id"], "doc_id": x["doc_id"], "observed": x["declared_states"], "source_states": x["supplemental_source_states"], "refs": [r["evidence_id"] for r in x["source_references"]]} for x in ledger if x["official_polarity"]["status"] == "mismatched"],
    "source_only_supplement": {"meaning": "Compare literal state to its own source; does not validate target, scope, fit or time and does not replace official metrics", "correct_target": {"occurrences": 64, "source_state_agrees": sum(x["supplemental_source_state_match_only"] for x in ledger if x["target_status"] == "correct_target"), "scope_gated_still_unavailable": len(scope_gated)}, "wrong_target": {"occurrences": len(wrong), "inside_gold": sum(x["is_gold_document"] for x in wrong), "source_state_disagrees": sum(not x["supplemental_source_state_match_only"] for x in wrong)}},
    "losses": losses,
    "gain_review": [{"task_id": tid, "finding": gain_notes[tid]} for tid in summary["pairs"]["metadata_to_improved"]["gained_ids"]],
    "problem_cases": cases,
    "all_official_mismatch_occurrences": official_mismatches,
    "all_wrong_target_occurrences": wrong,
    "scope_gated_occurrences": scope_gated,
    "all_used_evidence_source_review": ledger,
    "all_gold_reference_coverage": reference_coverage,
    "all_gold_references_unused_tasks": missing_tasks,
    "coverage_counts": diagnostics["coverage"],
    "coverage_definitions": {
        "business_identity_recall": {"source": "reports/saved-result-diagnostics.json", "definition": "Source quote overlap and verified business; exact completion claim scope is a separate check", "counts": diagnostics["coverage"]},
        "scope_required_reference_identity_recall": {"source": "reports/post-run-audit-01.json#holdout.state_reference_recall", "definition": "Completion reference identity additionally requires independently matching explicit claim scope", "saved_result": numeric["holdout"]["state_reference_recall"]},
        "difference": "26/58 and any 14/27 are business-identity recall. 22/58 and any 12/27 additionally require completion scope. AJ027 ER031/ER032 and AJ061 ER009/ER031 account for the four occurrences; their literal states can agree with source while reference identity/fit remains unverified. Neither count replaces the other.",
    },
    "question_form": {"official_correct": 19, "official_total": 32, "all_mismatches": form_mismatches, "additional_other_form_failures": ["AJ028", "AJ057"]},
    "requested_scope": {"matched": 6, "mismatched": 14, "total_completion_questions": 20, "rows": diagnostics["tasks"]},
    "unanswerable_review": unanswerable_review,
    "development_fixed_case_context": development_review,
    "annotation_review": source_disagreements,
    "repeat_consistency": {"groups": diagnostics["repeated_fact_groups"], "state_conflicts": len(diagnostics["state_conflicts"]), "limit": "29 groups with no conflict can consistently repeat incorrect uncertain, e.g. ER141. Not a truth check."},
    "next_priorities": [
        {"priority": "P1", "task": "Resolve postposed business after approval phrase without using generic 시행 as entity; validate source entity inside gold documents too", "cases": ["AJ056", "AJ070", "AJ023"]},
        {"priority": "P1", "task": "Separate negative/reason request constraints from source approval/completion assertions; distinguish clear facts from hypothetical or unverified reported clauses", "cases": ["AJ055", "AJ057", "AJ028", "AJ007", "AJ018", "AJ067"]},
        {"priority": "P2", "task": "Cover the observed action/permission paraphrase families and preserve source claim scope, numeric extent, requested fit and event date roles independently", "cases": ["AJ015", "AJ022", "AJ027", "AJ036", "AJ052", "AJ061", "AJ064", "AJ065", "AJ059"]},
        {"priority": "P2", "task": "Define a supported-result or no-evidence outcome; verify absent-business, unavailable attribute, wrong extent, wrong event-date cases separately in a future fresh evaluation", "cases": ["AJ005", "AJ035", "AJ021", "AJ059"]},
        {"priority": "P3", "task": "Retain discriminative field/alias/particle information and diagnose ties without treating document ID tie order as semantic improvement", "cases": ["AJ016", "AJ027", "AJ029", "AJ060", "AJ062", "AJ071"]},
    ],
    "limits": limits,
}

md = []


def line(s=""):
    md.append(s)


line("# 저장 결과 의미 검토 — 2026-11-14-03")
line()
line("**수치·출처 감사는 통과했지만 의미 정확성은 통과로 판단할 수 없다.** 개선안의 Hit@1은 42→44/60으로 2건 늘었으나 Hit@3은 57→56, MRR은 0.824167→0.823737이다. 다른 업무의 승인 근거 사용, 부정 질문의 반전, 확정 사실의 `uncertain` 처리와 근거 누락이 남아 있다. 정답 없는 12개 질문은 모든 arm에서 결과를 반환했다.")
line()
line("이번 검토는 저장된 원문·출력만 읽었다. 서비스·검색·점수 라이브러리·네트워크·테스트 호출은 0이며, 동결된 입력·정답·실행 출력·지표를 수정하거나 재실행하지 않았다. [수치 감사](post-run-audit-01.json)의 22,926검사/실패 0은 수치와 출처에 관한 결과다. [입력 QA](../holdout/authoring/gold-review.json)의 72질문·864후보 판정·122허용쌍 및 원문 근거 150개도 의미 정확성의 보증으로 확대하지 않았다.")
line()
line("| 저장 지표 | 본문 | 메타데이터 | 개선안 |")
line("| --- | ---: | ---: | ---: |")
for label, key in [("Hit@1 / 60", "hit1_correct"), ("Hit@3 / 60", "hit3_correct"), ("MRR", "mrr"), ("정답 회수 / 60", "gold_retrieved"), ("무정답 거짓양성 / 12", "false_positive")]:
    vals = [f"{confirmed_arms[a][key]:.6f}" if key == "mrr" else str(confirmed_arms[a][key]) for a in arms]
    line("| " + " | ".join([label] + vals) + " |")
line()
line("메타데이터→개선안: 1위 획득 9, 상실 7, 유지 44. 저장된 공동 1위에 정답 포함 수는 46→51이지만 실제 1위는 42→44다. 동점 후보가 늘어난 사실을 정확성 개선과 동일시하지 않는다. [원지표](holdout-01/summary.json) · [후보 설명과 점수](holdout-01/paired-results.jsonl)")
line()
line("## 하락 7건 전부")
line()
line("3건은 정답이 여전히 공동 1위인 동점 붕괴, 4건은 오답 점수가 정답보다 실제로 높다. 동점도 원문상 정답과 오답을 구별하지 못한 결과이며, 정답으로 재채점하지 않았다.")
line()
line("| 질문 | 최초 정답 순위 | 개선안 1위 / 최선 정답 점수 | 구분·원인 |")
line("| --- | --- | --- | --- |")
loss_brief = {
    "AJ016": "동점 7개. 약칭·완료보고 단서가 사라져 모두 서고 1단어만 남음.",
    "AJ027": "동점 2개. 전체 미완료 AI008과 부분 완료 AI002를 구별 못함.",
    "AJ029": "실제 점수 하락. 무관한 방향 설명의 쪽을이 정답보다 1단어 더 매칭.",
    "AJ055": "실제 점수 하락. 얻지 못한→approved 반전, 후일 승인 AI024가 1위.",
    "AJ057": "실제 점수 하락. 거절된 까닭→approved 반전, 후일 승인 AI006가 1위.",
    "AJ060": "동점 4개. 봉인한 결과를 인식 못해 계획·실제보고가 같은 점수.",
    "AJ062": "실제 점수 하락. 수량을 뜻하지 않는 모형 설명이 실제 네 장 보고보다 높음.",
}
for x in losses:
    line(f"| {x['task_id']} | {x['rank_before']}→{x['rank_after']} | {x['top_score']:.6f} / {x['best_gold_score']:.6f} | {loss_brief[x['task_id']]} |")
line()
line("AJ029의 정답 AI008은 “현장의 방향은 도구실 문을 등지고 선 기준이다.”라고 명시한다. AI001의 “북쪽 표시는 출입문 쪽을 가리킨다”는 서고 도면 설명이다. AJ062의 AI024는 “운반표 네 장을 11월 1일 붙였다고” 보고하지만, 1위 AI017은 “봉투의 번호는 물품 수량을 뜻하지 않고”라고 설명한다. 메타데이터는 올바른 업무명을 가지고 있어도 개선안의 `unique_overlap`에서 같은 단어의 본문·제목·태그 기여가 합쳐져 식별력이 사라진다. 이는 저장 점수·매칭어에서 확인한 해석이며 변경 실험을 한 것은 아니다. [전체 원문](../holdout/authoring/documents-raw.json) · [저장 메타데이터](../holdout/bundle/assets/metadata.json)")
line()
line("## 관찰 범위와 누락을 구분한 집계")
line()
line("횟수는 후보 설명의 질문/문서/인용 발생 수다. 동일 사실이 다른 질문에 반복될 수 있고, 검색된 문서 수나 고유 사실 수와 다르다.")
line()
line("| 검사 | 상태 라벨 32질문 | 실제 상태 근거까지 포함 35질문 |")
line("| --- | ---: | ---: |")
line("| 사용 근거 | 93 | 104 |")
line("| 같은 업무 / 다른 업무 | 53 / 40 | 64 / 40 |")
line("| 공식 원문 상태: 일치 / 불일치 / 판정불가 | 38 / 8 / 47 | 47 / 10 / 47 |")
line("| 원문 범위: 일치 / 불일치 | 6 / 7 | 6 / 7 |")
line("| 요청 적합성: 일치 / 불일치 / 판정불가 / 비대상 | 39 / 7 / 47 / 0 | 39 / 7 / 47 / 11 |")
line()
line("추가 3질문은 AJ003·AJ028·AJ057이다. 질문 형식 정확도는 공식 19/32이고, 완료 요청 범위는 6/20 일치·14/20 불일치다. 35질문의 대상 해석은 matched 14, unresolved 18, wrong_target 3이다. 이 대상 해석 검사와 실제 다른 업무 근거 40건은 별도 측정이다. [원검사](holdout-01/evidence-audit.json)")
line()
line("현재 출력 상태는 `approved` 39, `not_approved` 20, `uncertain` 38, `done` 4, `not_done` 3이다. 공식 상태 불일치 10건은 모두 확정 사실을 `uncertain`으로 읽은 경우다. `done` 4건과 `not_done` 3건은 원문 상태 자체는 맞지만 범위 오류 때문에 **공식 상태·적합성 검사가 unavailable**이다. 잘못된 업무 때문에 판정불가인 나머지 40건을 합쳐 47건이며, 이를 정답으로 세지 않았다. 다른 업무 40건을 각자의 원문 상태만 따로 비교하면 7건은 상태까지 틀리지만, 이 보조 비교도 공식 지표를 바꾸지 않는다.")
line()
line("정답 근거가 있는 상태 질문 27개 중 14개만 적어도 하나를 사용하고 13개는 전부 미사용이다. 참조 58회 중 사용 26, 대상·동작 결합에서 제외 8, 관찰·제외 어디에도 없는 24다. 여기에는 질문에 직접 필요한 인용뿐 아니라 부분 완료/전체 미완료의 문맥 인용도 들어 있으므로 58개를 모두 답변에 써야 한다는 뜻은 아니다. 그러나 13질문의 근거 0건을 상태 정확성 성공으로 볼 수는 없다. [회수·범위 진단](holdout-scope-results.md)")
line()
line("위의 **26/58은 업무 연결 기준**이며, [저장 수치 감사](post-run-audit-01.json)의 **22/58은 완료 인용의 정확한 범위 일치까지 요구하는 기준**이다. 두 결과는 서로 대체하거나 정정할 값이 아니다. AJ027의 ER031·ER032와 AJ061의 ER009·ER031 네 발생은 업무와 인용을 연결했지만 범위가 틀려 엄격 기준에서는 미회수다.")
line()
line("| 참조 회수 정의 | 회수 / 58 | 미회수 | 하나 이상 회수 / 27질문 | 전부 회수 / 27질문 |")
line("| --- | ---: | ---: | ---: | ---: |")
line("| 업무·인용 연결 | 26 | 32 | 14 | 11 |")
line("| 완료 범위 일치까지 요구 | 22 | 36 | 12 | 10 |")
line()
line("엄격 참조 회수 결과의 상태 검증은 17건, 완료 범위 검증은 4건, 요청 적합성 검증은 18건이다. 이는 정답 문서 안의 58개 참조 발생을 대상으로 한 별도 집계이며, 위 표의 모든 후보 설명 104개에 대한 상태·범위 검사와 분모가 다르다. 미회수 36회에는 업무 연결 32회 미회수와 범위 오류로 제외된 4회가 함께 들어 있다.")
line()
line("## 원문을 대조한 문제 사례 7개")
line()
line("1. **일반어 `시행`이 업무 대상을 대신한다 — AJ056·AJ070.** “시행 승인을 얻은 은모래 급수 전환”과 “시행 승인이 내려진 아롱길 안내기둥 세움”은 둘 다 `target_terms=['시행']`이다. AJ056/AI002는 ER008 “은모래 급수 전환은 9월 10일 … 시행 승인을 받았다”와 함께 ER005 “달무리 필름 이관의 시행을 승인했다”도 사용한다. AI008은 은모래의 ER030 “시행을 허가했다”를 놓치고 달무리 ER033만 사용한다. AJ070의 정답 AI026·AI032 안에서도 풀잎 점자책 승인 ER105·ER133을 사용한다. 총 다른 업무 40건 중 정답 문서 안 4건이다. 두 질문의 1위 적중은 이 오류를 숨긴다.")
line()
line("2. **부정 요청이 승인 필터로 뒤집힌다 — AJ055·AJ057·AJ028.** AJ055는 “10월 23일 … 승인을 얻지 못한 상태”를 요구하지만 `state_requirement=approved`다. 원문 ER070 “접착제 사양이 빠져 10월 23일 시행 승인을 받지 못했다”는 관찰 상태가 올바른 `not_approved`인데 적합성은 `contradicted`가 된다. 후일 ER097 “10월 30일 … 시행을 승인했다”는 `supported`가 되어 날짜 `contradicted`에도 1위다. AJ057 “거절된 까닭”과 AJ028 “처음 받지 못한 이유”도 같은 반전이다. 두 질문은 동결 라벨이 `other`여서 공식 19/32 형식 점수 밖에 있지만 원문상 거절 이유가 요청된 사실은 분명하다.")
line()
line("3. **확정 완료·승인·거부가 `uncertain`으로 내려간다.** AJ007/AI028 ER115는 “독서등 다섯 대 전체를 10월 13일 설치했다고 적은 완료보고가 10월 15일 독서실 상담석에 접수됐다.”이다. AI034 ER142도 같은 수행·접수 사실이다. 둘 다 `uncertain/unknown`으로 읽혀 가정문과 구별되지 않으며 첫 정답이 2→3위다. 원문상 `done`이며, 설치일 13일·접수일 15일·작성일 17일을 구분해야 한다. 다음 표의 명시 승인/거부도 원문 문맥을 확인했다.")
line()
line("| 질문 / 문서 / 근거 | 원문 핵심 | 현재 → 원문 상태 |")
line("| --- | --- | --- |")
for tid, did, eid, short, expected in [
    ("AJ018", "AI013", "ER053", "시행 승인이 나오지 않았다", "not_approved"),
    ("AJ018", "AI019", "ER076", "시행 승인을 거절했다", "not_approved"),
    ("AJ020", "AI034", "ER141", "시행 승인을 얻었다", "approved"),
    ("AJ055", "AI018", "ER074", "시행 승인이 내려졌다", "approved"),
    ("AJ057", "AI011", "ER045", "시행 승인을 거절당했다", "not_approved"),
    ("AJ057", "AI012", "ER049", "시행 승인이 있었다", "approved"),
    ("AJ067", "AI007", "ER028", "시행 승인을 얻지 못했다", "not_approved"),
    ("AJ070", "AI031", "ER126", "시행 승인을 주지 않았다", "not_approved"),
]:
    line(f"| {tid} / {did} / {eid} | “{short}” | uncertain → {expected} |")
line()
line("4. **원문 범위와 요청 적합성을 함께 뭉개면 상태가 맞아도 답을 못 낸다 — AJ027·AJ061·AJ021.** AI008 ER031은 “여덟 구역 중 동쪽 두 구역의 전환을 9월 11일 끝냈다”, ER032는 “9월 12일 기준 … 여덟 구역 전체 전환은 아직 끝나지 않았다”이다. 원문 `done` 부분 2/8과 `not_done` 전체 8/8은 양립한다. 현재 whole이 `part/여덟 구역`, 동쪽은 `part/두 구역`으로 바뀌고 수량·총량·단위가 사라진다. AJ061의 `2구역`과 본문의 `두 구역`도 다른 부분명으로 읽혀 `done`이어도 fit=unknown이다. 반대로 AJ021의 “세 포대 전체 … 모두 끝났다”는 ER048 “세 포대를 … 거두었다고 … 보고했다”만으로는 충족하지 않는다. 수량만 있는 사실을 전체 완료로 확대하면 안 된다.")
line()
line("5. **문서가 맞아도 근거가 비어 있다.** 전부 미사용인 13질문은 AJ015·AJ019·AJ022·AJ025·AJ031·AJ036·AJ046·AJ048·AJ052·AJ054·AJ060·AJ064·AJ065다. 이 중 10개는 질문의 완료·허가 표현을 놓쳐 `state_kind=null`; AJ015·AJ022·AJ064는 추출된 문장이 대상·동작 결합에서 제외된다. AJ015의 “점검을 마쳤다는 보고를 접수한다고 가정했을 뿐” ER061/ER088은 해당 업무의 `uncertain` 근거다. AJ022 ER082의 “아홉 상자 전체 검수는 … 끝나지 않았다”는 반복 `검수` 뒤 수량을 대상으로 잡아 제외된다. AJ064는 “회의 무렵”을 action=meeting으로 잡아 실제 아침종 업무의 미확인 전언 ER019/ER046을 버린다. AJ015·AJ036·AJ052는 1위를 획득했지만 각각 정답 근거 0/2다. JSON에 13건과 미사용 참조 32회 전체를 보존했다.")
line()
line("6. **수행일·접수일이 바뀐 질문에도 결과를 반환한다 — AJ030·AJ059.** ER015/ER042는 동백 작업 10월 11일, 보고 수신 13일인데 AJ030은 13일 작업 완료를 요구한다. ER115/ER142는 독서등 설치 13일, 접수 15일인데 AJ059는 15일 설치를 요구한다. 후자의 AI034는 문서에 15일이 있다는 이유로 `time=supported`, 상태 근거는 0건이다. 무정답 12건은 존재하지 않는 업무 6, 없는 비용 숫자 1, 전체 완료 근거 부족/반대 3, 수행·보고 날짜 오해 2로 구분되며 모두 거짓양성이다. `unknown`이나 근거 0건은 요구 조건을 충족한다는 뜻이 아니다.")
line()
line("7. **약칭·조사형과 답의 내용이 단어 일치보다 우선해야 한다 — AJ016·AJ029·AJ062·AJ071.** AJ071은 “흙회수를 보고한 사람의 역할과 보고한 위치”를 묻는다. AI012 ER048은 “현장담당자는 … 관리소 책상 앞에서 보고했다”이고 메타데이터 태그에도 `흙회수`가 있지만 저장 출력은 matches=[], score=0이며 모든 arm에서 정답을 못 찾았다. AJ016 역시 정답에 수행일·수신일이 모두 있으나 약칭 `동백봉함`과 일반어 `일`의 결합 실패로 실제 보고를 제외한다. 현재 결과는 전체 한국어를 재작성하라는 근거가 아니라, 관찰된 약칭·조사형·역할·수량·위치 및 필드 기여를 좁혀 보강할 근거다.")
line()
line("위 인용은 [원문 36개](../holdout/authoring/documents-raw.json)와 [근거 목록 150개](../holdout/annotations/evidence-catalog.json), [동결 질문·정답](../holdout/bundle/tasks.json)을 직접 대조했다. **이번 확인에서 정답 집합이나 근거 상태·범위를 바꿔야 할 실질적 원문 불일치는 확인하지 못했다.** 다만 이번 검토는 결과를 본 뒤 수행했고 864후보 판정을 다시 독립 작성한 것은 아니다. 라벨이 완벽하다고 보증하지 않으며, 추가 불일치가 발견되면 동결 라벨·지표와 별도 기록해야 한다.")
line()
line("## 다음 작업의 우선순위와 한계")
line()
line("우선 P1은 AJ056/AJ070의 후치 업무명 대상 결합과 AJ055/AJ057/AJ028의 부정·거절 이유 해석이다. `시행`을 전부 제거하면 실제 업무명에 시행이 든 AJ023을 훼손할 수 있으므로 문장 내 역할을 구분해야 한다. 같은 단계에서 AJ007의 실제 보고와 가정·미확인 보고를 구별하고 표의 명시 승인·거부 형태를 보강한다. 다음은 관찰된 완료·허가 변형, 원문/요청 범위와 사건 날짜 역할, 근거 없는 결과의 처리다. 필드 기여와 동점·약칭 정규화는 그 다음에 따로 검증한다. 새 개발 예제와 다음 fresh 평가에서 수행할 일이며 이 동결 holdout을 고치거나 다시 돌리지 않는다.")
line()
line("[개발 고정 사례](development-fixed-case-diagnostics.json)에서 4질문의 타업무 근거 37→0, 과거 공식 사실 상태 불일치 10건의 수정은 확인된다. 보조 2건도 현재 `done`이지만 정확한 범위가 맞지 않아 공식 상태·적합성은 여전히 `unavailable`이다. 이 제한된 개발 수정이나 테스트 결과를 새 데이터의 오류 0건으로 확대할 수 없다. 새 결과의 반복 인용 29그룹/상태 충돌 0도 ER141처럼 같은 오답을 일관되게 반복할 수 있어 사실 정확성을 보증하지 않는다.")
line()
line("이 자료는 가상 문서 36개·질문 72개인 한 번의 저장 평가다. 유의성·운영 성능·전체 한국어 일반화를 입증하지 않는다. [JSON 전체 검토](post-evaluation-semantic-review.json)에는 읽은 파일의 SHA-256, 모든 하락, 공식 불일치, 다른 업무 근거, 범위 때문에 판정불가인 상태, 누락 참조, 실제 상태값과 제한을 담았다.")
line()
line("**WRITE-STOP.** 리뷰 산출물만 기록했으며 서비스·입력·정답·동결 출력은 변경하지 않았다.")

markdown = "\n".join(md) + "\n"
for target in re.findall(r"\]\(([^)]+)\)", markdown):
    if "://" not in target:
        verify("Markdown relative link resolves: " + target, (OUT / target).resolve().exists() or target == "post-evaluation-semantic-review.json")
for p, original in source_hashes.items():
    verify("read source unchanged: " + p, hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == original)
report["narrow_saved_artifact_verification"] = {
    "passed": True, "checks": len(checks), "source_quotes_checked": 150,
    "raw_query_responses_matched": 216, "raw_responses_total": len(raw_responses),
    "read_source_hashes_unchanged": True,
    "meaning": "Report consistency/provenance only, not an additional scoring evaluation, test suite, or semantic pass.",
}
json_path = OUT / "post-evaluation-semantic-review.json"
md_path = OUT / "post-evaluation-semantic-review.md"
json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
md_path.write_text(markdown, encoding="utf-8")
written = json.loads(json_path.read_text("utf-8"))
if written["status"] != "WRITE-STOP" or len(written["losses"]) != 7:
    raise ValueError("written report readback failed")
for p, original in source_hashes.items():
    if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != original:
        raise ValueError("source changed after write: " + p)
print(json.dumps({
    "status": "WRITE-STOP", "report_consistency_checks": len(checks),
    "outputs": [{"path": str(p), "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in [json_path, md_path]],
    "semantic_verdict": report["semantic_verdict"], "losses": 7, "tie_losses": 3,
    "strict_score_losses": 4, "wrong_business_occurrences": 40, "wrong_business_in_gold": 4,
    "official_state_mismatches": 10, "scope_gated_state_unavailable": 7,
    "all_gold_reference_missing_tasks": 13, "source_hashes_unchanged": True,
    "service_search_scoring_network_test_calls": 0,
}, ensure_ascii=False))
