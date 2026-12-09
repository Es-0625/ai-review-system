"""Create the independent development annotation supplement with exclusive writes.

Only the four permitted development inputs and this agent's own outputs are read.
Run with Python -B -X utf8. Use --verify for a read-only final verification.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "dev" / "annotations"
REVIEW_DATE = "2026-11-12"
INPUTS = {
    "documents": ("dev/bundle/assets/documents.json", "7aae4e2780c4677d87d785caa866f83b4b2a62890c9a6b889e7c81ff290f55e3"),
    "tasks": ("dev/bundle/tasks.json", "b6733d05b2c0cec171254f72bcc1fbdd562256065343b89a9d4836cbebb54a38"),
    "original_catalog": ("dev/annotations-original/evidence-catalog.json", "754411f8e974361b57e5733bc5ed1eb374f0da8c076ae1ee94bc512d871ff510"),
    "original_task_focus": ("dev/annotations-original/task-focus.json", "0416a3454ae584ce21646727c747942be6bf5e4ff361a6d243af057dbc7e6960"),
}
ADDITIONS = [
    ("W001-E02", "W001-E05", "승인을 받았으나"),
    ("W004-E02", "W004-E05", "승인을 받은"),
    ("W007-E02", "W007-E06", "승인을 받았지만"),
    ("W026-E02", "W026-E06", "승인을 받았으나"),
    ("W029-E02", "W029-E05", "승인 뒤에도"),
    ("W034-E02", "W034-E06", "승인을 받았으나"),
]
LIMITATIONS = [
    "허용된 expected_text 원문 36개와 개발 질문 72개만 검토했다. PDF 시각 대조, 원문 밖 자료, 구현 코드, 새 holdout, 성능·실험 결과는 읽지 않았다.",
    "검토 범위는 업무 전체의 승인·완료 속성이다. 자재 반입·포장·정산·전사·의견 접수의 완료는 설비 업무 전체 완료로 확대하지 않았다.",
    "같은 업무의 같은 상태와 잔여 수량을 바로 다시 설명한 문장은 원본 정책대로 최소 근거를 유지했다. 따라서 모든 재서술 문장을 개별 entry로 열거한 전수 문장 주석은 아니다. 대표 중복·제외 검토 목록을 validation.json에 기록했다.",
    "인수일과 작성일을 구별하는 설명만으로 새로운 완료 상태를 만들지 않았다. 현재 상태, 과거의 명시된 사건, 계획(uncertain)을 한 상태로 합치거나 최신 하나로 고르지 않았다.",
    "N001~N006은 질문의 별도 대상을 식별하는 업무 정의이며 원문에 근거가 없어 entries를 만들지 않았다.",
    "동일 문서·업무·속성의 상충 확정 상태와 동일 속성·동일 인용의 상충 상태를 검사했다. 서로 다른 날짜의 approved/not_approved 또는 done/not_done은 상태 이력일 수 있어 모순으로 단정하지 않고 모든 근거를 유지했다.",
    "이 주석은 개발용 offline 검토 자료다. 검색·랭킹 입력으로 전달하거나 구현 출력에 맞춰 라벨을 조정하지 않았다. 성능 개선이나 일반화는 이번 검토로 검증되지 않았다.",
]
DUPLICATE_REVIEW = [
    ("W002", "K2", "나머지 네 등은 기존 상태다.", "W002-E01", "직전 문장의 네 등 잔여·전체 미완료를 반복한다."),
    ("W014", "K4", "안내판은 전체 다섯 장 중 세 장만 현장에 있다는 뜻이며 팬 대수와 연결되는 숫자가 아니다.", "W014-E02", "두 장이 남았다는 직전 상태를 같은 수량으로 풀어 쓴다."),
    ("W017", "K6", "교육실은 네 대 중 두 대만 설치된 상태이며 회의실 두 세트의 수량과 합산하지 않는다.", "W017-E02", "직전 문장의 두 대 잔여·전체 미완료를 다시 설명한다."),
    ("W028", "K6", "교육실에서는 아직 별도 작업이 남아 있다.", "W028-E03", "바로 다음 문장이 같은 교육실 업무의 두 대 잔여·전체 미완료를 명시한다."),
    ("W012", "K1", "인수표의 실제 완료일은 9월 13일로 적으며 오늘 날짜로 바꾸지 않는다.", "W012-E01", "이미 명시한 전체 완료 사건의 날짜를 재서술하며 작성일과 구별한다."),
    ("W033", "K6", "오늘 10월 16일은 전사 날짜이며 인수표의 완료일은 전날로 둔다.", "W033-E01", "직전 전체 완료 사건의 날짜를 전사 날짜와 구별한다."),
    ("W033", "K6", "교육실 접속 시험이 끝났다는 사실을 복도 장치의 결과로 옮겨 적지 않는다.", "W033-E01", "교육실 시험 완료를 회고하지만 별도 복도 업무에 전이하지 말라는 범위 설명이며, 이 문장만으로 추가 전체 업무 완료를 추정하지 않는다."),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def compact(text: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load_inputs():
    values, file_hashes, raw = {}, {}, {}
    for key, (rel, expected) in INPUTS.items():
        data = (BASE / rel).read_bytes()
        actual = sha(data)
        assert actual == expected, f"Input changed: {rel}"
        values[key] = json.loads(data.decode("utf-8-sig"))
        raw[key] = data
        file_hashes[rel] = actual
    return values, file_hashes, raw


def build_catalog(original, file_hashes):
    result = copy.deepcopy(original)
    index = {e["evidence_id"]: e for e in original["entries"]}
    detail = []
    for old_id, new_id, predicate in ADDITIONS:
        old = index[old_id]
        assert old["action"] == "completion" and old["state"] == "not_done"
        assert predicate in old["quote"]
        entry = {
            "evidence_id": new_id,
            "doc_id": old["doc_id"],
            "business_id": old["business_id"],
            "owner": old["owner"],
            "action": "approval",
            "state": "approved",
            "quote": old["quote"],
            "explanation": f"같은 업무를 주어로 한 '{predicate}'는 승인이 이루어진 상태를 명시한다. 뒤의 설치 전·미완료 부정은 completion 속성에만 적용된다. 기존 {old_id}의 completion=not_done과 별도 속성 근거로 함께 유지한다.",
        }
        result["entries"].append(entry)
        detail.append({"added": entry, "paired_original_evidence_id": old_id, "approval_predicate": predicate, "reason": "동일 문장에 명시된 승인 긍정과 완료 부정을 속성별로 분리한다. 기존 entry는 수정하지 않는다."})
    changes = []
    def change(path, before, after, reason):
        changes.append({"path": path, "before": before, "after": after, "reason": reason})
    replacements = {
        7: "이전 원본의 완전성 판단을 이번 개발 검토에서 보완했다. 승인 긍정과 완료 부정이 공존하는 여섯 문장에 승인 근거를 추가했다. 동일 상태·잔여 수량의 반복 설명은 기존 최소 근거 정책에 따라 별도 entry로 늘리지 않았다.",
        9: "이번 독립 개발 검토는 기존 129개 근거의 업무 귀속·속성·상태·원문 인용·순서를 보존하고, 여섯 승인 근거를 추가했다. 원본에서 독립 설비 상태 주장 누락이 없다고 본 판단은 이 추가 검토로 보완된다.",
    }
    for i, value in replacements.items():
        change(f"coverage_notes[{i}]", result["coverage_notes"][i], value, "6개 승인 속성 누락을 확인했으므로 기존의 누락 없음 진술을 현재 검토 결과와 일치시킨다.")
        result["coverage_notes"][i] = value
    for field, key in [("reviewed_source_sha256", "documents"), ("reviewed_query_sha256", "tasks")]:
        value = file_hashes[INPUTS[key][0]]
        change(field, result[field], value, "현재 허용된 개발 입력 파일의 실제 bytes SHA-256로 검토 대상을 명시한다. 이전 해시의 산출 정의는 확인하지 않았으며 라벨 변경 근거로 사용하지 않았다.")
        result[field] = value
    status = "independent_development_annotation_review_passed"
    change("review_status", result["review_status"], status, "전환된 개발 자료의 offline 주석 검토 상태를 표시한다. 새 holdout의 검토 또는 검색 실행 결과를 뜻하지 않는다.")
    result["review_status"] = status
    result["coverage_notes"].extend(LIMITATIONS)
    result["dataset_role"] = "development_offline_annotation"
    result["annotation_revision"] = {
        "review_date": REVIEW_DATE,
        "purpose": "승인·완료 속성별 부정 범위 보완",
        "input_file_sha256": file_hashes,
        "sha256_semantics": "SHA-256 over the exact file bytes",
        "original_entry_count": len(original["entries"]),
        "added_entry_ids": [d["added"]["evidence_id"] for d in detail],
        "changed_original_entry_ids": [],
        "businesses_preserved": True,
        "task_focus_policy": "72행 원본 byte-for-byte 복사",
        "inherited_metadata_note": "dataset_id 및 기존 검토 메모의 평가·독립 검토자 표현은 원본 이력이다. 현재 실행의 범위와 한계는 이 annotation_revision 및 추가 coverage_notes가 규정한다.",
        "limitations": LIMITATIONS,
    }
    return result, detail, changes


def analyze(catalog, original, focus, tasks, documents):
    errors, checks = [], []
    def check(condition, name):
        checks.append({"check": name, "passed": bool(condition)})
        if not condition:
            errors.append(name)
    docs = {d["doc_id"]: d for d in documents}
    businesses = {b["business_id"]: b for b in catalog["businesses"]}
    task_index = {t["task_id"]: t for t in tasks}
    entries = catalog["entries"]
    check(len(docs) == len(documents) == 36, "36 unique permitted source documents")
    check(len(businesses) == len(catalog["businesses"]) == 15, "15 unique preserved businesses")
    check(catalog["businesses"] == original["businesses"], "business definitions and order unchanged")
    check(entries[:len(original["entries"])] == original["entries"], "all 129 original entries and order unchanged")
    check(len(entries) == 135 and len({e["evidence_id"] for e in entries}) == 135, "135 unique evidence IDs")
    allowed = {"approval": {"approved", "not_approved", "uncertain"}, "completion": {"done", "not_done", "uncertain"}}
    quote_rows = []
    for e in entries:
        eid = e["evidence_id"]
        check(e["doc_id"] in docs and e["business_id"] in businesses, f"{eid}: known document and business")
        doc, business = docs[e["doc_id"]], businesses[e["business_id"]]
        check(e["owner"] == doc["owner"] == business["owner"], f"{eid}: document/business/evidence owner agrees")
        check(e["state"] in allowed.get(e["action"], set()), f"{eid}: action-state vocabulary agrees")
        q, full = norm(e["quote"]), norm(doc["expected_text"])
        qc, fullc = compact(e["quote"]), compact(doc["expected_text"])
        row = {"evidence_id": eid, "normalized_char_length": len(q), "non_whitespace_char_length": len(qc), "normalized_occurrences_in_document": full.count(q), "whitespace_removed_occurrences_in_document": fullc.count(qc)}
        quote_rows.append(row)
        check(len(qc) >= 10 and full.count(q) == 1 and fullc.count(qc) == 1, f"{eid}: exact unique NFKC whitespace-normalized source quote, >=10 non-whitespace chars")
    by_exact = defaultdict(list)
    by_global_quote = defaultdict(list)
    by_doc_state = defaultdict(list)
    by_business_state = defaultdict(list)
    by_shared_quote = defaultdict(list)
    for e in entries:
        by_exact[(e["doc_id"], e["business_id"], e["action"], norm(e["quote"]))].append(e)
        by_global_quote[(e["action"], norm(e["quote"]))].append(e)
        by_doc_state[(e["doc_id"], e["business_id"], e["action"])].append(e)
        by_business_state[(e["business_id"], e["action"])].append(e)
        by_shared_quote[(e["doc_id"], e["business_id"], norm(e["quote"]))].append(e)
    conflicts = []
    for key, group in by_exact.items():
        if len({e["state"] for e in group}) > 1:
            conflicts.append({"doc_id": key[0], "business_id": key[1], "action": key[2], "quote": group[0]["quote"], "entries": group})
    global_conflicts = []
    for key, group in by_global_quote.items():
        if len({e["state"] for e in group}) > 1:
            global_conflicts.append({"action": key[0], "quote": group[0]["quote"], "entries": group})
    same_doc_conflicts = []
    for key, group in by_doc_state.items():
        definite = {e["state"] for e in group} - {"uncertain"}
        if len(definite) > 1:
            same_doc_conflicts.append({"doc_id": key[0], "business_id": key[1], "action": key[2], "entries": group})
    variants = []
    for key, group in sorted(by_business_state.items()):
        states = sorted({e["state"] for e in group})
        if len(states) > 1:
            variants.append({"business_id": key[0], "action": key[1], "states": states, "interpretation": "서로 다른 시점·계획의 상태를 포함한다. 상태 이력과 실제 모순을 자동으로 동일시하거나 하나의 근거만 선택하지 않는다.", "evidence": [{k: e[k] for k in ["evidence_id", "doc_id", "state", "quote"]} for e in group]})
    shared = []
    for key, group in by_shared_quote.items():
        if len({e["action"] for e in group}) > 1:
            shared.append({"doc_id": key[0], "business_id": key[1], "quote": group[0]["quote"], "evidence": [{k: e[k] for k in ["evidence_id", "action", "state"]} for e in group]})
    check(not conflicts and not global_conflicts, "no conflicting states for the same action and quote")
    check(not same_doc_conflicts, "no opposing definite states for the same document/business/action")
    check(len(shared) == 6, "six explicitly separated approval/completion shared-quote groups")
    rows = focus["rows"]
    check(len(rows) == len(tasks) == len(task_index) == 72, "72 task-focus rows and unique source tasks")
    check(len({r["task_id"] for r in rows}) == 72, "72 unique task-focus IDs")
    check([r["task_id"] for r in rows] == [t["task_id"] for t in tasks], "task-focus order matches tasks")
    for row in rows:
        task = task_index[row["task_id"]]
        check(row["business_id"] == task["focus_business_id"] and businesses[row["business_id"]]["owner"] == task["actor"], f"{row['task_id']}: focus business and actor agree")
        for key in ["focus_quote", "background_quotes", "question_form", "requested_state", "scope_note"]:
            check(row[key] == task[key], f"{row['task_id']}: preserved {key} agrees with source task")
        check(all(norm(q) in norm(task["query"]) for q in [row["focus_quote"]] + row["background_quotes"]), f"{row['task_id']}: focus/background excerpts occur in source question")
    duplicate_rows = []
    evidence_index = {e["evidence_id"]: e for e in entries}
    for doc_id, business_id, quote, covered_by, reason in DUPLICATE_REVIEW:
        check(norm(docs[doc_id]["expected_text"]).count(norm(quote)) == 1, f"{doc_id}: documented duplicate/exclusion quote is exact and unique")
        check(evidence_index[covered_by]["doc_id"] == doc_id and evidence_index[covered_by]["business_id"] == business_id, f"{doc_id}: duplicate/exclusion maps to same document and business")
        duplicate_rows.append({"doc_id": doc_id, "business_id": business_id, "quote": quote, "covered_by": covered_by, "decision": "not_added_as_separate_entry", "reason": reason})
    counts = {
        "source_documents": len(documents), "businesses": len(businesses), "task_focus_rows": len(rows),
        "original_entries": len(original["entries"]), "added_entries": len(entries) - len(original["entries"]),
        "changed_original_entries": 0, "final_entries": len(entries),
        "by_action_state": dict(sorted(Counter(f"{e['action']}:{e['state']}" for e in entries).items())),
        "by_document": dict(sorted(Counter(e["doc_id"] for e in entries).items())),
        "by_business": dict(sorted(Counter(e["business_id"] for e in entries).items())),
        "documents_with_evidence": len({e["doc_id"] for e in entries}),
        "businesses_with_evidence": len({e["business_id"] for e in entries}),
        "cross_action_shared_quote_groups": len(shared), "business_action_multiple_state_groups": len(variants),
        "same_action_same_quote_state_conflicts": len(conflicts), "global_same_action_same_quote_state_conflicts": len(global_conflicts),
        "same_document_business_action_definite_conflicts": len(same_doc_conflicts),
    }
    return {"passed": not errors, "errors": errors, "checks": checks, "counts": counts, "quote_checks": quote_rows,
            "normalization": "unicodedata.normalize('NFKC', text), collapse every Unicode whitespace run to one ASCII space and strip; also require the quote to remain unique after deleting all whitespace; >=10 non-whitespace normalized characters",
            "same_action_same_quote_state_conflicts": conflicts,
            "global_same_action_same_quote_state_conflicts": global_conflicts,
            "same_document_business_action_definite_conflicts": same_doc_conflicts,
            "business_action_multiple_state_evidence": variants,
            "cross_action_shared_quote_groups": shared,
            "reviewed_restatements_and_exclusions": duplicate_rows,
            "reviewed_document_ids": list(docs), "limitations": LIMITATIONS}


def make_report(validation, additions, metadata_changes, inputs, outputs):
    lines = [
        "# 개발 근거 주석 독립 보완 기록", "", f"검토일: {REVIEW_DATE} (Asia/Seoul)", "",
        "허용된 개발 원문 36개와 기존 근거 129개를 대조해, 승인 긍정과 완료 부정이 같은 문장에 공존하는 6곳의 승인 근거를 추가했다. 기존 entry 129개와 업무 정의 15개는 순서와 내용까지 보존했다. 질문 초점 72행은 원본 bytes 그대로 복사했다.", "",
        "## 접근 범위와 용도", "",
        "읽은 데이터는 dev/bundle/assets/documents.json, dev/bundle/tasks.json, dev/annotations-original/evidence-catalog.json, dev/annotations-original/task-focus.json뿐이다. 자체 생성 스크립트와 산출물 외의 코드·새 holdout·성능/기존 실험 결과·상위 문서는 읽지 않았다. skill 지침은 작업 절차 확인에만 사용했다. 이 파일들은 검색에 전달하지 않는 offline 개발 주석이다.", "",
        "## 추가 근거", "", "| 추가 ID | 업무 | 기존 완료 근거 | 승인 서술어 |", "|---|---|---|---|",
    ]
    for item in additions:
        e = item["added"]
        lines.append(f"| {e['evidence_id']} | {e['business_id']} | {item['paired_original_evidence_id']} | {item['approval_predicate']} |")
    lines += ["", "각 추가 항목은 approval=approved이다. 같은 문장의 기존 completion=not_done은 그대로 유지했다. 완료를 부정하는 절이 앞의 승인 사실까지 부정하지 않는다. 짧은 승인 서술어만 떼면 10글자 미만이므로, 같은 주어와 서술어를 포함하는 원문 전체 문장을 인용했다.", ""]
    for item in additions:
        e = item["added"]
        lines += [f"- **{e['evidence_id']}** ({e['doc_id']}, {e['owner']}): {e['quote']}", f"  근거: {e['explanation']}"]
    lines += ["", "## 보존과 메타데이터 변경", "", "기존 entry·business·task-focus 수정 또는 삭제는 0건이다. 다음 변경은 새 보완본의 메타데이터에만 적용했으며 원본 파일은 수정하지 않았다.", ""]
    for change in metadata_changes:
        lines += [f"- `{change['path']}`", f"  이전: {change['before']}", f"  보완: {change['after']}", f"  이유: {change['reason']}"]
    lines += ["", "그 외 추가 메타데이터는 dataset_role, annotation_revision 및 검토 한계를 나타내는 coverage_notes이다. 원본 dataset_id는 계보 식별을 위해 보존했다. 원본에 남아 있는 과거 평가·검토 문구를 이번 holdout 평가나 검색 검증 결과로 해석하지 않는다.", "", "## 수량과 충돌 검토", "", "| 항목 | 수량 |", "|---|---:|"]
    for label, value in [("원문",36),("업무 정의",15),("원본 근거",129),("추가 근거",6),("보완 근거 합계",135),("질문 초점",72)]:
        lines.append(f"| {label} | {value} |")
    for label, value in validation["counts"]["by_action_state"].items():
        lines.append(f"| {label} | {value} |")
    lines += ["", "동일 속성·동일 인용의 상충 상태는 0건이며 동일 문서·업무·속성의 상충 확정 상태도 0건이다. 같은 인용에 서로 다른 속성을 붙인 6쌍은 승인 긍정과 완료 부정의 분리이며 충돌이 아니다.", "", "K1~K6은 문서 시점과 계획/실제에 따라 승인 및 완료 상태가 달라 12개 업무·속성 그룹에 여러 상태가 있다. 이들은 삭제하거나 하나로 선택하지 않았으며 validation.json의 business_action_multiple_state_evidence에 모든 해당 근거와 인용을 기록했다. 날짜가 다른 상태를 자동으로 모순이라고 판단하지 않았다.", "", "## 검증", "", f"자동 확인 {len(validation['checks'])}개를 통과했다. 원문 인용 135개는 NFKC 및 공백 정규화 후 해당 문서에 정확히 한 번 존재하며, 공백을 제거한 길이도 10글자 이상이다. 문서·업무·근거의 owner 일치, action/state 적합성, ID 유일성, 원본 129개 보존, 질문 초점 대응을 확인했다.", "", "원문 36개는 독립 주석 검토자가 문장 맥락을 읽어 검토했다. 자동 검사는 의미 검토를 대체하지 않으며, 검토 범위를 벗어나는 새로운 표현이나 다른 데이터의 정확성을 보장하지 않는다.", "", "## 중복 서술과 범위 한계", ""]
    lines += [f"- {line}" for line in LIMITATIONS]
    lines += ["", "중복·날짜 재서술 검토 예시 7개와 해당 기존 근거 연결은 validation.json의 reviewed_restatements_and_exclusions에 있다. 이 목록은 제외된 모든 문장의 전수 목록이 아니다.", "", "## SHA-256", "", "아래 해시는 JSON 의미값이 아닌 파일 bytes 전체 기준이다.", "", "| 파일 | SHA-256 |", "|---|---|"]
    for rel, digest in inputs.items():
        lines.append(f"| {rel} | `{digest}` |")
    for rel, digest in outputs.items():
        lines.append(f"| {rel} | `{digest}` |")
    lines += ["", "검증 파일과 이 기록의 해시는 자기 참조를 피하기 위해 이 표에 포함하지 않는다. validation.json에는 이 기록의 해시가 포함되며 최종 읽기 전용 검증에서 모든 산출물 해시를 출력한다.", "", "재검증 명령:", "", "```powershell", "python -B -X utf8 .\\dev_annotation.py --verify", "```", "", "이 명령은 실행 디렉터리와 무관하게 스크립트가 있는 작업 폴더의 허용된 입력과 자체 산출물만 읽는다. 생성 모드에는 배타적 최초 저장(xb)을 사용하여 기존 결과를 덮어쓰지 않는다.", ""]
    return "\n".join(lines).encode("utf-8")


def prepare():
    values, file_hashes, raw = load_inputs()
    original = values["original_catalog"]
    catalog, additions, metadata_changes = build_catalog(original, file_hashes)
    focus = values["original_task_focus"]
    validation = analyze(catalog, original, focus, values["tasks"], values["documents"])
    assert validation["passed"], validation["errors"]
    catalog_bytes = json_bytes(catalog)
    focus_bytes = raw["original_task_focus"]
    output_hashes = {
        "dev/annotations/evidence-catalog.json": sha(catalog_bytes),
        "dev/annotations/task-focus.json": sha(focus_bytes),
        "dev_annotation.py": sha(Path(__file__).read_bytes()),
    }
    validation.update({"review_date": REVIEW_DATE, "dataset_role": "development_offline_annotation",
                       "input_file_sha256": file_hashes, "output_file_sha256": output_hashes.copy(),
                       "task_focus_byte_identical_to_original": True, "additions": additions,
                       "modified_original_entries": [], "metadata_changes": metadata_changes,
                       "write_mode": "exclusive first save: open('xb'); no overwrite"})
    report_bytes = make_report(validation, additions, metadata_changes, file_hashes, output_hashes)
    validation["output_file_sha256"]["dev/annotations/ANNOTATION.md"] = sha(report_bytes)
    return {"evidence-catalog.json": catalog_bytes, "task-focus.json": focus_bytes,
            "ANNOTATION.md": report_bytes, "validation.json": json_bytes(validation)}, validation


def verify_saved(expected, validation):
    results = {}
    for name, data in expected.items():
        actual = (OUT / name).read_bytes()
        assert actual == data, f"Saved output differs: {name}"
        results[f"dev/annotations/{name}"] = sha(actual)
    _, hashes, raw = load_inputs()
    assert (OUT / "task-focus.json").read_bytes() == raw["original_task_focus"]
    saved = json.loads((OUT / "evidence-catalog.json").read_text(encoding="utf-8"))
    assert len(saved["entries"]) == 135
    return {"passed": True, "checks_passed": len(validation["checks"]), "counts": validation["counts"], "input_sha256": hashes, "output_sha256": results, "script_sha256": sha(Path(__file__).read_bytes()), "further_writes": "none after final independent verification"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true", help="Read-only check of exact saved outputs")
    args = parser.parse_args()
    expected, validation = prepare()
    if not args.verify:
        OUT.mkdir(parents=True, exist_ok=True)
        with ExitStack() as stack:
            handles = {name: stack.enter_context((OUT / name).open("xb")) for name in expected}
            for name, data in expected.items():
                handles[name].write(data)
    print(json.dumps(verify_saved(expected, validation), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
