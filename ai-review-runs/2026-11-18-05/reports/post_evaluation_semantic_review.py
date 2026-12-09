"""Print a static post-evaluation review from sealed records. No project imports or writes."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {}
def read(path):
    raw = (ROOT / path).read_bytes()
    SOURCES[path] = hashlib.sha256(raw).hexdigest()
    data = raw.decode("utf-8-sig")
    return [json.loads(row) for row in data.splitlines()] if path.endswith(".jsonl") else json.loads(data)

def compact(text):
    return "".join(text.split()).rstrip(".")

def arm(row, name):
    run = row[name]
    hits = run["response"]["data"]["results"]
    gold_rank = run["rank"]
    best = hits[gold_rank - 1] if gold_rank else None
    return {"count": len(hits), "top": hits[0]["doc_id"], "top_score": hits[0]["score"],
            "tie_ids": run["top_tie_ids"], "gold_in_top_tie": run["gold_in_top_tie"],
            "rank": gold_rank, "gold_doc": best["doc_id"] if best else None,
            "gold_score": best["score"] if best else None}

# Human, post-hoc classification. One principal state proposition per question.
# Scope-complementing facts cover the same operation with different extent/part.
PRINCIPAL = dict(tuple(map(int, pair.split(":"))) for pair in "2:43 6:18 7:40 11:49 12:38 13:25 14:32 15:2 18:41 19:33 20:19 23:44 24:15 25:51 27:46 30:53 31:37 34:28 36:34 37:4 38:52 41:26 42:35 44:50 46:7 47:16 48:55 51:24 53:6 54:31 55:31 56:12 57:23 60:10 61:20 62:3 63:11 65:22 66:42 69:9 71:14".split())
SCOPE_COMPLEMENT = set(map(int, "2 13 19 24 25 36 38 51 53 66 71".split()))
OBS_NOTES = {
    "AT005": ("same_operation", "unconfirmed_required_fact", "10월 10일 동문 연장 운영이 대상이다. 덧쓴 장부로 완료 여부가 확인되지 않고 요청한 서명도 없다. 관찰은 uncertain, 검색 결과는 비어 있지 않다."),
    "AT007": ("same_operation", "supports_requested_record", "온수 배관 연결·폐점 후·승인을 모두 명시한다. 밸브 사진을 확인한 운영책임자가 승인했다. 세부 조건은 원문으로 확인했다."),
    "AT031": ("same_operation", "answers_uncertainty_inquiry", "8월 20일 전자 이력 열람란은 결재 예정이고 확정 여부가 불명이다. uncertain이 질문의 선택지를 설명한다. 저장된 모드는 승인 필터로 잘못 분류했다."),
    "AT032": ("same_operation", "unconfirmed_required_fact", "서문 연장 운영을 9월 25일 마쳤다는 전화이나 수신자는 어느 문인지 확인하지 못했다. 요청한 실제 종료 시각도 없다. 후보의 관찰은 uncertain이다."),
    "AT042": ("same_operation", "wrong_declared_state", "새 서랍으로 일곱 묶음 전량 이송했고 두아린이 인수증에 서명했다. 수량·범위는 일치하나 완료를 uncertain, 요건을 unknown으로 기록했다."),
    "AT046": ("same_operation", "supports_requested_record", "돌소리 문서는 배경이다. 버들등 안내판 여섯 개 전체를 설치 완료했다고 확인서에 적혔다. 전체 범위와 완료 상태가 일치한다."),
    "AT048": ("different_operation", "wrong_operation_observation_only", "질문은 냉수 배관 연결 불허 사유다. AS026은 온수 배관 연결을 폐점 후 승인했다. 후자는 원문에 맞게 approved이나 다른 배관·결정이다. 상태 점수와 요건은 unknown이다. 정답 AS035에는 이중 잠금 장치 누락으로 냉수 연결이 불허됐다고 적혔다."),
    "AT050": ("same_operation", "unconfirmed_required_fact", "배수 시험을 11월 13일 끝내면 받기로 한 서식이다. 완료 및 확인서 접수라는 두 사실을 확인해 주지 않는다. 관찰 uncertain은 조건부 서식과 부합한다.")
}
PRIORITY = {
    "AT011": "승인 필터·배수 시험을 인식했다. 오전 점검창에만 허용한 높임말 ‘허락하셨다’ 원문은 관찰·배제 양쪽에서 빠졌다. 문서 1위만으로 오전 제한과 허가 상태 해석을 입증할 수 없다.",
    "AT015": "배경인 돌소리 근무표를 분리하고 서문 연장 승인 문의를 인식했다. ‘귀갓길 조도가 기준을 밑돌아 허가를 받지 못했다’는 최초 거절 사유가 빠졌다. 정답은 4위다.",
    "AT034": "부정 승인 필터는 맞았다. 타 업무 문서에 인용된 ‘하역장 보수로 종이 보존본 외부 반출을 불허한다고 밝혔다’가 빠졌다. 다른 문장의 배제 기록은 해당 인용문의 추출을 의미하지 않는다.",
    "AT060": "부정 필터를 인식했고 고정식 안내판 설치 불허를 추출했다. ‘돌소리 개방’과 ‘돌소리 겨울 개방’의 결합에서 different_or_unresolved_approval_business로 배제했다. 같은 문서의 동문 연장 조건부 허가는 다른 동작이다.",
    "AT062": "추가 안내판 허가 취소를 부정 승인 필터로 인식했다. ‘9월 21일 … 추가 안내판 설치 허가를 취소했다’는 목표 원문이 빠졌다. 흔들린 고정핀은 앞 문장에 기록되어 있다.",
    "AT065": "모래별 자료라는 배경과 8월 13일 열람 허가 필터를 분리했다. 날짜 일치가 supported여도 ‘8월 13일 오전에 한해 허용했다’는 승인 문장은 미관찰, 상태는 unknown이다.",
    "AT036": "원문은 두 묶음의 이송과 전량 미완료를 구분한다. 질문은 진위 문의이지만 완료 필터로 처리했고 두 문장 모두 결합 단계에서 제외했다. 전체라는 범위만 인식했다.",
    "AT055": "원문은 8월 25일 결재, 28일 두 입회자 동석에 한한 해제를 명시한다. 두아린·박이훈은 본문의 다른 문장에 있다. 배경 이송 서류가 초점에 섞이고 승인 문의를 인식하지 못했다.",
    "AT037": "9월 21일 결정과 9월 25일 하루 이용을 구분해야 한다. 추가 안내판 취소는 다른 동작이지만 뒤 문장의 ‘같은 날’에 21일이라는 기준을 제공한다.",
    "AT002": "8개 전체 여부에 대한 질문이다. 교대 기록에는 3일 오전 창가 2개 교체 및 전량 미완료가 있다. 상태 종류·전체 범위가 인식되지 않았다. 4일 교대의 정확한 시각이나 완료한 모든 위치 수는 미확인이다."
}
pairs = read("reports/holdout-01/paired-results.jsonl")
summary = read("reports/holdout-01/summary.json")
audit = read("reports/holdout-01/evidence-audit.json")
saved = read("reports/saved-result-diagnostics.json")["datasets"]["holdout"]
documents = {v["doc_id"]: v["expected_text"] for v in read("holdout/bundle/assets/documents.json")}
tasks = {v["task_id"]: v for v in read("holdout/bundle/tasks.json")}
entries = {v["evidence_id"]:v for v in read("holdout/annotations/evidence-catalog.json")["entries"]}
focus = {v["task_id"]:v for v in read("holdout/annotations/task-focus.json")["rows"]}
raw = {v["task_id"]:v for v in read("holdout/authoring/queries-raw.json")["rows"]}
reviewed = {v["task_id"]:v for v in read("holdout/authoring/queries-reviewed.json")["rows"]}
qa = read("holdout/authoring/qa-adjudication.json")
first = read("holdout/authoring/qa-independent-decisions.json")["candidate_judgments"]
cohort = read("reports/approval-operation-saved-cohort-02.json")
probes = read("reports/approval-operation-after-02.json")["rows"]
dev = {v["task_id"]:v for v in read("reports/dev-02/paired-results.jsonl")}
audited = read("reports/post-run-audit-01-completion.json")
rows = {v["task_id"]:v for v in pairs}
details = {v["task_id"]:v for v in audit["details"]}
used, references, ranks, unanswerable = [], [], [], []
for t, row in rows.items():
    assert all(row[k] == v for k,v in tasks[t].items())
    assert tasks[t]["accepted_document_ids"] == reviewed[t]["accepted_document_ids"]
    run = row["improved"]
    out = run["response"]["data"]["results"]
    observed = [(d, obs) for d,ex in run["candidate_explanations"].items()
                for obs in ex["target_evidence"]["observations"]]
    audited_obs = details[t].get("used_evidence", [])
    assert {(d,obs["clause"]) for d,obs in observed} == {(u["doc_id"],u["clause"]) for u in audited_obs}
    for ev in audited_obs:
        d = ev["doc_id"]
        obs = next(o for doc,o in observed if doc==d and o["clause"]==ev["clause"])
        ref = entries[ev["matched_evidence_ids"][0]]
        assert compact(ref["quote"]) in compact(documents[d]) and compact(obs["clause"]) in compact(documents[d])
        rank = next(i for i,v in enumerate(out,1) if v["doc_id"]==d)
        op, validity, note = OBS_NOTES[t]
        used.append({"task_id":t, "query":row["query"], "target":row["target_description"], "doc_id":d,
                     "rank":rank,"gold":row["accepted_document_ids"],"evidence_id":ref["evidence_id"],
                     "declared":obs["state"], "fit":obs["fit"]["status"],"reference":ref,
                     "clause":obs["clause"], "operation_review":op, "question_conditions_review":validity,
                     "review":note,"channels":ev["channels"],"saved_business_match":ev["status"]})
    if row["answerability"] == "unanswerable":
        unanswerable.append({"task_id":t,"query":row["query"],"missing":row["gold_rationale"],
                             "arms":{a:arm(row,a) for a in ("body","metadata","improved")}})
    elif row["metadata"]["rank"] != run["rank"]:
        old, new = arm(row,"metadata"), arm(row,"improved")
        x = run["candidate_explanations"][new["gold_doc"]]
        ranks.append({"task_id":t,"query":row["query"],"target":row["target_description"],
                      "metadata":old,"improved":new,"gold_document_state":x["state"]["status"],
                      "gold_document_time":x["time"]["status"],"gold_observation_count":len(x["target_evidence"]["observations"]),
                      "gold_matched_terms":x["matched_terms"],"rationale":row["gold_rationale"],
                      "change":"gain" if new["rank"]==1 else "loss" if old["rank"]==1 else "better" if new["rank"]<old["rank"] else "worse"})

for item in saved["references"]:
    t,e = item["task_id"], item["evidence_id"]
    ref = entries[e]
    assert ref==item["reference"] and compact(ref["quote"]) in compact(documents[item["doc_id"]])
    assert item["doc_id"] in tasks[t]["accepted_document_ids"] and ref["business_id"]==focus[t]["business_id"]
    tid = int(t[2:])
    principal = entries[f"EY{PRINCIPAL[tid]:03d}"]
    if principal["evidence_id"]==e:
        label, role = "same_operation", "principal_state"
        reason = f'질문 “{tasks[t]["target_description"]}”에서 찾는 {ref["operation"]} 상태 주장.'
    elif tid in SCOPE_COMPLEMENT:
        label, role = "same_operation", "complementary_extent"
        reason = f'{ref["operation"]}는 동일하다. 요청 범위 “{tasks[t]["target_description"]}”와 이 문장의 부분·전량 범위를 구별한다.'
    else:
        label,role = "different_operation","other_operation"
        reason = f'요청 동작은 {principal["operation"]}, 이 문장의 동작은 {ref["operation"]}.'
        if t=="AT037": reason += " 결정일 9월 21일은 다음 ‘같은 날’의 시간 기준이 된다."
    references.append({"task_id":t,"query":tasks[t]["query"],"target":tasks[t]["target_description"],
                       "doc_id":ref["doc_id"],"evidence_id":e,"operation_review":label,"role":role,
                       "reason":reason,"reference":ref,"recorded_stage":item["stage"],
                       "saved_excluded_reasons":[v.get("scope",{}).get("reason") for v in item["excluded"]],
                       "verified_declared_states":[o["declared"] for o in used if o["task_id"]==t and o["evidence_id"]==e]})

first_pairs={(x["task_id"],x["doc_id"]) for x in first if x["accepted"]}
def accepted(data):
    return {(t,d) for t,x in data.items() for d in x["accepted_document_ids"]}
assert len(first)==864 and len(first_pairs)==74 and first_pairs==accepted(tasks)
assert accepted(raw)^first_pairs=={("AT058","AS014")}
assert len(references)==69 and len(used)==8 and len(unanswerable)==12
assert {x["task_id"] for x in used}==set(OBS_NOTES)
assert sorted(x["task_id"] for x in ranks if x["change"]=="gain")==summary["pairs"]["metadata_to_improved"]["gained_ids"]
assert sorted(x["task_id"] for x in ranks if x["change"]=="loss")==summary["pairs"]["metadata_to_improved"]["lost_ids"]
coverage = {}
for ref in references:
    group=coverage.setdefault(ref["role"], Counter())
    group[ref["recorded_stage"]]+=1
diagnoses = []
for t,note in PRIORITY.items():
    principal = f"EY{PRINCIPAL[int(t[2:])]:03d}"
    ref = next(x for x in references if x["task_id"]==t and x["evidence_id"]==principal)
    d=ref["doc_id"]
    x=rows[t]["improved"]["candidate_explanations"][d]
    diagnoses.append({"task_id":t,"query":tasks[t]["query"],"doc_id":d,"reference":ref["reference"],
                      "stage":ref["recorded_stage"],"rank":rows[t]["improved"]["rank"],
                      "query_constraints":x["query_constraints"],"gold_document_state":x["state"]["status"],
                      "document_time":x["time"],"evidence":x["target_evidence"],"review":note})
report = {"method":"Sealed saved responses, explanations, source text and pre-run adjudication; human post-hoc operation/conditions labels. No rescoring or query execution.",
          "service_calls":0,"search_calls":0,"scoring_calls":0,
          "original_once_only_run":summary["run_input_manifest_sha256"],"prior_independent_audit":audited,
          "source_sha256":SOURCES, "retrieval":summary["arms"],"all_used_observations":used,
          "reference_stage_by_manual_role":coverage,"all_69_reference_occurrences":references,
          "all_changed_ranks_metadata_to_improved":ranks,"all_unanswerable":unanswerable,
          "priority_cases":diagnoses, "gold_qa":{"accounting":qa["accounting"],"changes":qa["changes"]},
          "development":{"saved_counts":cohort["counts"],"rows":[{"task_id":d["task_id"],
          "query":d["query"],"reference":d["reference"],"result_count":dev[d["task_id"]]["improved"]["result_count"],
          "first_accepted_rank":dev[d["task_id"]]["improved"]["rank"], "source_fact_states":d["after"]["source_fact_states"],
          "requirement_fit":d["after"]["requirement_fit"]["status"]} for d in cohort["rows"]],
          "formal_control":{"query":probes[-1]["query"],"doc_id":probes[-1]["doc_id"],"fit":probes[-1]["document_state_fit"]["status"]},
          "original_AR071_source_declared_aliases":probes[1]["source_declared_aliases"]}}

def render():
    lines=[]
    def p(s=""): lines.append(s)
    def tidy(s): return str(s).replace("|","/").replace("\r"," ").replace("\n"," ")
    def table(head, items):
        p()
        p("| "+" | ".join(head)+" |")
        p("|"+"|".join("---" for _ in head)+"|")
        for row in items: p("| "+" | ".join(tidy(s) for s in row)+" |")
        p()
    p("# 독립 사후 검토 · 동작과 근거의 일치")
    p()
    p("정답 문서 1위는 본문 34/60, 메타데이터 37/60, 개선판 48/60이었다. 개선판이 사용한 상태 원문 8건 가운데 7건은 질문과 세부 동작이 같고 1건은 달랐다. AT048에서는 정답 문서가 1위인데도 다른 후보의 **온수 연결 승인**을 **냉수 연결 불허 사유** 문의의 근거 관찰에 남겼다. AT042에서는 일곱 묶음 전량 이송을 확인한 서명 원문을 읽고도 완료 여부를 불확실로 기록했다. [저장된 순위·후보 설명](holdout-01/paired-results.jsonl) · [원문](../holdout/bundle/assets/documents.json) · [전체 대조 JSON](post-evaluation-semantic-review.json)")
    p()
    p("봉인 실행은 3개 방식에 각 72문항을 한 번씩 적용했다. 이번 분석의 검색·서비스·채점 재호출은 각각 0회다. 메트릭은 봉인된 값을 인용했고 동작·세부 조건만 질문과 원문을 읽어 사후 분류했다. 아래 자료 ID는 합성 문서·질문 안에서만 의미가 있다. [실행 요약](holdout-01/summary.json) · [보존 감사](post-run-audit-01.md) · [읽기 전용 분석 코드](post_evaluation_semantic_review.py)")
    p()
    p("## 실제 사용된 원문 8건")
    p()
    p("1건은 후보 문서·질문·원문 관찰의 조합이다. 같은 관찰이 여러 경로에 쓰여도 한 번 센다. 8건 모두 해당 업무 원문과 일치했고 인용문 자체의 상태 판독은 7건 일치했다. 세부 동작이 맞은 7건과 상태 판독이 맞은 7건은 구성원이 다르다. 개인별·문서별 후보 범위에서 설명에 쓰인 원문을 검토했다. 사용자의 질문에 대해 자연어 답변이 생성된 기록은 없다. [후보별 관찰](holdout-01/evidence-audit.json) · [질문](../holdout/bundle/tasks.json) · [원문](../holdout/bundle/assets/documents.json)")
    table(["질문·문서·원문 ID (후보 순위)","요청한 내용","후보에서 쓴 원문","저장 상태 / 요건","세부 동작·조건 판정"],[
        [f'{u["task_id"]} · {u["doc_id"]} · {u["evidence_id"]} ({u["rank"]}위)',u["target"],u["clause"],u["declared"]+" / "+u["fit"],u["review"]] for u in used])
    p("AT007·AT046 두 문장만 순위 상태와 요건 판정에도 사용했다. 나머지 여섯 건은 목표 근거 관찰에만 기록됐다. AT048의 오귀속은 개선판 3위 AS026의 설명에 있고, 후보를 supported로 올렸다는 근거는 없다. AT031은 원문의 불확실을 정확히 관찰했으나 원질문의 ‘확정인지 예정인지’ 문의를 approved 필터로 처리했다. [경로·조건](holdout-01/paired-results.jsonl) · [주석](../holdout/annotations/evidence-catalog.json)")
    p()
    p("## 정답 문서의 원문 69쌍")
    p()
    p("질문 41개에서 정답 문서의 같은 업무·상태 종류에 속하는 주장을 모은 기존 진단이다. 같은 원문도 다른 질문에 쓰이면 별도 1쌍이다. 미관찰 59는 저장 설명의 사용·배제 어디에서도 해당 원문을 찾지 못했음을 뜻한다. 결합 배제 6, 원문 사용 4이며, 사용 4건 중 원문 상태까지 맞은 것은 3건(AT007·AT031·AT046)이다. AT031의 일치는 ‘불확실’ 판독을 포함한다. 4/69와 3/69는 질문에 필요한 모든 조건의 재현율로 해석할 수 없다. [기존 단계 진단](saved-result-diagnostics.json) · [정답 업무·속성 기준](holdout-01/evidence-audit.json)")
    table(["질문과 문장의 사후 관계","미관찰","결합 배제","사용","합계"],[
        [label,coverage[key]["not_observed_or_excluded"],coverage[key]["excluded_at_binding"],coverage[key]["used_verified_business"],sum(coverage[key].values())] for key,label in [("principal_state","질문의 동작·범위에서 핵심인 상태 주장"),("complementary_extent","같은 동작, 부분·전량 범위가 다른 보조 주장"),("other_operation","같은 업무의 다른 세부 동작")]])
    p("동작 일치 52, 다른 동작 17, 동작 미판정 0이다. 52쌍에도 질문이 전량을 물을 때 일부 완료만 밝힌 11개 보조 주장이 포함된다. 각 질문의 핵심 상태 주장 41쌍 중 4쌍을 관찰했고 3쌍의 상태가 일치했다. 이 분류에서는 날짜·행위 주체·물리적 실행·서명자 등 세부 조건을 별도로 본다. AT037/EY003은 다른 동작이면서 뒤 문장에 적용되는 ‘같은 날’의 날짜를 제공한다. 사후 분류는 정답과 사전 지표에 반영하지 않았다. [69쌍 전체 · 원문·관계·사유](post-evaluation-semantic-review.json) · [주장 주석](../holdout/annotations/evidence-catalog.json)")
    p()
    p("### 질문을 인식한 후에도 빠진 원문과 범위 사례")
    table(["질문 · 정답 문서 · 출처","개선 순위","원문","저장 설명 및 해석"],[[d["task_id"]+" · "+d["doc_id"]+" · "+d["reference"]["evidence_id"],d["rank"],d["reference"]["quote"],d["review"]] for d in diagnoses])
    p("사례별 초점·배경, 필터 및 문의 분류, 참고한 원문, 시간·범위·배제 이유는 JSON에도 넣었다. 날짜가 같아도 결정일·적용일·실행일·문서 작성일이 다를 수 있다. [후보 설명](holdout-01/paired-results.jsonl) · [질문별 목표](../holdout/annotations/task-focus.json) · [원문 전문](../holdout/bundle/assets/documents.json)")
    p()
    p("## 메타데이터 대비 개선판 순위가 바뀐 22문항")
    p()
    p("정답 문서가 검색 결과에 포함된 문항은 세 방식 모두 60/60이다. 3위 이내는 50→52→57, 1위는 34→37→48이었다. 메타데이터에서 개선판으로 1위 획득 14·상실 3, 전체 순위 상승 18·하락 4다. 아래 값은 서로 다른 두 점수 척도에서 각 방식 내부 1위 후보와 가장 앞선 정답 후보의 비교다. 점수는 가독성을 위해 소수 넷째 자리까지 반올림했고 JSON에는 저장 정밀도와 모든 동점 ID를 보존했다. [저장 순위·점수](holdout-01/paired-results.jsonl) · [대응 비교](holdout-01/summary.json)")
    changes={"gain":"1위 획득","loss":"1위 상실","better":"순위 상승","worse":"순위 하락"}
    def show(a):
        return f'{a["top"]} {a["top_score"]:.4f} / {a["gold_doc"]} {a["gold_score"]:.4f} · {len(a["tie_ids"])}개'
    table(["질문·목표","정답 순위","변화","메타 1위 / 정답 · 1위 동점 수","개선 1위 / 정답 · 1위 동점 수","개선 정답의 상태·시간 판정 / 관찰 수"],[
        [v["task_id"]+" "+v["target"],str(v["metadata"]["rank"])+"→"+str(v["improved"]["rank"]),changes[v["change"]],show(v["metadata"]),show(v["improved"]),v["gold_document_state"]+"·"+v["gold_document_time"]+" / "+str(v["gold_observation_count"])] for v in ranks])
    p("14개 1위 획득 중 정답 상태가 supported인 문항은 AT046 한 건이다. AT020·031·065는 시간 판정만 supported였다. 나머지 10개의 정답 상태·시간은 모두 unknown이다. 여기에는 AT042의 완료 오독, AT048의 다른 후보 오귀속, AT060의 올바른 원문 배제가 포함된다. AT059는 정답과 다른 문서가 개선판 공동 최고점이었다. 독립적인 점수 성분 제거 실험을 하지 않아 문항별 인과 효과는 추정하지 않았다. [정답별 저장된 점수 성분](holdout-01/paired-results.jsonl)")
    p()
    p("개선판에서는 정답이 최고점에 든 경우가 53/60이고 실제 첫 문서가 정답인 경우가 48/60이다. 차이 5문항은 AT016·027·056·063·069다. 메타데이터는 41/60과 37/60, 본문은 39/60과 34/60이었다. 1위 상실 중 AT016·069는 정답이 다른 문서와 동점, AT057은 내부 이동을 다룬 AS016이 ‘서고 밖 반출 거절’의 AS014를 점수로 앞섰다. AT037은 결정일·사용일을 물어 2→4위로 떨어졌다. [동점 ID 및 원점수](holdout-01/paired-results.jsonl) · [정답 사유](../holdout/bundle/tasks.json)")
    p()
    p("## 정답 없음 12문항")
    p()
    p("세 방식 모두 12개 질문에 한 개 이상을 반환해 오탐은 각각 12/12였다. 문서에 등장한 미래 계획·허가·미확인 보고가 질문에서 요구한 실제 실행 또는 증빙을 대신하지 못한 사례와, 관련 기록에 가격·수치·제조사가 빠진 사례가 함께 있다. 표의 수는 방식별 반환 문서 수다. [원본 반환 목록](holdout-01/paired-results.jsonl) · [사전 정답 사유](../holdout/bundle/tasks.json)")
    table(["문항 · 질문","본문/메타/개선 반환 수","개선 1위","해당 문서군에 없는 답·조건"],[[v["task_id"]+" "+v["query"],"/".join(str(v["arms"][a]["count"]) for a in ("body","metadata","improved")),v["arms"]["improved"]["top"],v["missing"]] for v in unanswerable])
    p("## 개발 사례 및 정답 검수")
    p()
    p("AR009에서 배수판 높이 변경을 묻는데 임시 회수대 설치 승인(EX036)을 붙이던 현상은 개발판에서 배제됐다. 요건은 unknown이고 검색 결과는 여전히 비어 있지 않다. AR071의 AQ008에는 ‘유족 확인용 인쇄에는 관장이 결재를 내주셨습니다’가 있어 원문 승인을 복구했다. 원 질의의 ‘산숨 목소리 묶음’ 별칭은 AQ008에 선언되어 있지 않아 결합은 배제·요건 unknown이었다. 정식 명칭을 사용한 별도 대조 질문에서만 supported였다. 새 평가 AT011·065는 승인 원문 미관찰, AT048은 다른 세부 동작의 관찰을 재현했다. 이 사례들에서 서로 다른 문장 형식의 일반화까지 확인된 것은 아니다. [개발 전후 원문 대조](approval-operation-saved-cohort-02.json) · [정식명 대조](approval-operation-after-02.json) · [개발 반환 결과](dev-02/paired-results.jsonl)")
    p()
    p("독립 1차 판정 864개 질문·문서 쌍 중 수용 74쌍과 봉인된 최종 수용 74쌍은 동일했다. 작성본 73쌍과의 차이는 AT058–AS014 한 쌍이다. 장소·상태를 한정하지 않은 짧은 보존본 이동 질의에 외부 반출 거절을 기록한 AS014를 추가해 AS013·014·015·016을 모두 관련 문서로 허용했다. 외부 이동을 실행했다는 증거로 사용할 수는 없다. AT002는 수용 문서 AS027을 유지하고 ‘창가 두 개만’이라는 설명을 창가 두 개의 교체와 여덟 개 전량 미완료로 고쳤다. 다른 개별 물받이 수와 정확한 교대 시각은 원문에 없다. 이번 사후 검토에서 정답 변경은 0건이다. [독립 최초 판정](../holdout/authoring/qa-independent-decisions.json) · [실행 전 조정 사유](../holdout/authoring/qa-adjudication.json) · [봉인된 질문](../holdout/bundle/tasks.json)")
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8",newline="\n")
    if len(sys.argv)!=2 or sys.argv[1] not in ("json","md"):
        raise SystemExit("Usage: python -B post_evaluation_semantic_review.py {json|md}")
    sys.stdout.write((json.dumps(report,ensure_ascii=False,indent=2)+"\n") if sys.argv[1]=="json" else render())

