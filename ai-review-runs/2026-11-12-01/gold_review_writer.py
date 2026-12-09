"""Independent pre-search content review. Reads only the explicitly allowed inputs."""
import collections
import copy
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path('<WORKSPACE>/ai-review-runs/2026-11-12-01')
AUTHORING = ROOT / 'holdout' / 'authoring'
ALLOWED = {'documents-raw.json', 'source-validation.json', 'metadata-raw.json', 'queries-raw.json', 'query-validation.json'}
INPUTS_READ = []

def read_input(name):
    assert name in ALLOWED, name
    path = AUTHORING / name
    raw = path.read_bytes()
    INPUTS_READ.append(str(path).replace('\\', '/'))
    return json.loads(raw.decode('utf-8-sig')), hashlib.sha256(raw).hexdigest()

def norm(text):
    text = ''.join(unicodedata.normalize('NFKC', text).lower().split())
    while text and unicodedata.category(text[0]).startswith('P'):
        text = text[1:]
    while text and unicodedata.category(text[-1]).startswith('P'):
        text = text[:-1]
    return text

SOURCE, SOURCE_SHA = read_input('documents-raw.json')
SOURCE_VALIDATION, _ = read_input('source-validation.json')
METADATA, METADATA_SHA = read_input('metadata-raw.json')
DOCS = {d['doc_id']: d for d in SOURCE['documents']}
BUSINESSES = {b['business_id']: b for b in SOURCE['businesses']}
META = {m['doc_id']: m for m in METADATA['rows']}

def check_source():
    errors = []
    def ck(ok, detail):
        if not ok:
            errors.append(detail)
    ck(len(DOCS) == len(SOURCE['documents']) == 36, 'document count/uniqueness')
    ck(collections.Counter(d['owner'] for d in DOCS.values()) == {'P01': 12, 'P02': 12, 'P03': 12}, 'owner balance')
    ck(collections.Counter(d['family_id'] for d in DOCS.values()) == {f'K{i}': 6 for i in range(1, 7)}, 'family balance')
    ck(len(BUSINESSES) == len(SOURCE['businesses']) == 9, 'business count/uniqueness')
    for d in DOCS.values():
        ck(BUSINESSES[d['family_id']]['owner'] == d['owner'], f"{d['doc_id']} family owner")
    catalog = SOURCE['evidence_catalog']
    ck(len(catalog) == len({e['evidence_id'] for e in catalog}) == 129, 'evidence count/uniqueness')
    for e in catalog:
        eid = e['evidence_id']
        ck(e['doc_id'] in DOCS, f'{eid} document reference')
        ck(e['business_id'] in BUSINESSES, f'{eid} business reference')
        ck(e['owner'] == DOCS[e['doc_id']]['owner'] == BUSINESSES[e['business_id']]['owner'], f'{eid} owner')
        ck(e['action'] in {'approval', 'completion'}, f'{eid} action')
        valid_states = {'approved', 'not_approved', 'uncertain'} if e['action'] == 'approval' else {'done', 'not_done', 'uncertain'}
        ck(e['state'] in valid_states, f'{eid} state')
        ck(DOCS[e['doc_id']]['text'].count(e['quote']) == 1, f'{eid} exact quote uniqueness')
        ck(len(norm(e['quote'])) >= 10, f'{eid} normalized quote length')
        ck(norm(DOCS[e['doc_id']]['text']).count(norm(e['quote'])) == 1, f'{eid} normalized quote uniqueness')
    ck(len(META) == len(METADATA['rows']) == 36 and set(META) == set(DOCS), 'metadata coverage/uniqueness')
    for did, m in META.items():
        r = m['recorded_ai_response']
        ck(isinstance(r['title'], str) and 0 < len(r['title']) <= 120, f'{did} title length')
        ck(r['category'] in {'업무보고', '회의록', '정산내역', '미분류'}, f'{did} category')
        ck(3 <= len(r['tags']) <= 5 and all(isinstance(t, str) and 0 < len(t) <= 40 for t in r['tags']), f'{did} tags')
    expected_categories = {
        '회의록': {'W005', 'W006', 'W014', 'W017', 'W022', 'W030'},
        '정산내역': {'W009', 'W019', 'W025', 'W027', 'W028', 'W032'},
    }
    for did, m in META.items():
        expected = next((category for category, ids in expected_categories.items() if did in ids), '업무보고')
        ck(m['recorded_ai_response']['category'] == expected, f'{did} semantic category')
    return {'passed': not errors, 'errors': errors, 'documents': 36, 'metadata_rows': 36, 'businesses': 9, 'evidence_entries': 129, 'exact_unique_quotes': 129 - sum('exact quote uniqueness' in e for e in errors), 'normalized_unique_quotes': 129 - sum('normalized quote uniqueness' in e for e in errors), 'raw_source_sha256': SOURCE_SHA, 'metadata_sha256': METADATA_SHA}

if __name__ == '__main__' and '--source-check' in sys.argv:
    print(json.dumps(check_source(), ensure_ascii=False, indent=2))

# Independently transcribed after reading all 36 source texts and all 72 queries.
# The accepted sets are not computed from author gold or from retrieval output.
REVIEW_SPECS = [
    ('W004 W027 W031 W034', '9월 4일 냉장창고 승인일을 직접 명시한 네 문서. 후기 회고도 포함한다.'),
    ('W004 W027 W031', '실제 승인과 네 대 계약 범위를 모두 갖춘 문서. W034는 이 대상 수량을 밝히지 않는다.'),
    ('W006', '9월 23일 아침 순회라는 기록 조건. 유도등은 발주·설치 전이며 냉장창고 완료와 별개다.'),
    ('W006 W012 W027', '냉장창고 전체 완료와 출하대 두 등만 설치 또는 네 등 잔여를 함께 밝힌 세 문서.'),
    ('W006 W012 W027', '실제 완료일 9월 13일의 직접 진술. 목표일·작성일·비용일은 완료일이 아니다.'),
    ('W031', '9월 9일 현장 대조 수첩으로 지정. 목표일은 9월 13일.'),
    ('W023', '최초 제안에서 낮은 온도·높은 온도 양쪽 경보 전달을 명시한다.'),
    ('W031', '9월 9일 남쪽 두 대 잔여 사유는 지게차 동선을 비울 시간 확보다.'),
    ('W004 W009 W012 W023 W027 W031', '날짜·자료 단계가 없는 금액 조회. 냉장창고 총액 1,200,000원을 적은 교차 언급 W009도 포함.'),
    ('W004 W009 W012 W023 W027 W031', '표기만 달라진 냉장창고 총액 조회. 동일 업무 금액은 전 과정에서 1,200,000원으로 일치한다.'),
    ('', '유도등 완료 인수 조건을 충족하지 않는다. P01 전체 12개 중 유도등을 다룬 네 문서는 모두 미완료.'),
    ('', 'P01 전체 12개에 제상히터 교체와 금액이 없다. 온도경보기 금액을 전용할 수 없다.'),
    ('W004', '9월 4일 출하대 승인 대기를 직접 기록. 다음 날 승인을 앞당기지 않는다.'),
    ('W015', '9월 3일 미승인 제안이라는 날짜와 상태가 명시된 문서. 금액은 1,800,000원.'),
    ('W012', '9월 14일 입력 기록을 지정. 출하대 두 등 설치·네 등 잔여이므로 전체 미완료.'),
    ('W027', '9월 16일 비용대장이라는 문서 조건. 여섯 등 중 두 등만 바뀌어 네 등 잔여.'),
    ('W009 W021 W030', '9월 25일 실제 완료·인수를 직접 명시. 9월 20일 계획이나 26일 전사와 구분.'),
    ('W002', '9월 11일 수첩의 일정 변경: 9월 20일에서 9월 25일.'),
    ('W034', '승인 당시 한 종류 색온도와 다른 모델을 섞지 않는 조건을 직접 명시.'),
    ('W002', '9월 11일 먼저 접근한 두 위치는 출하문 가까운 곳.'),
    ('W002 W009 W015 W021 W034', '단계 제한 없는 조명 금액 1,800,000원 조회. 다른 다섯 문서는 그 업무 금액을 제공하지 않는다.'),
    ('W002 W009 W015 W021 W034', '여섯 등과 총액 1,800,000원 두 사실을 함께 갖춘 다섯 문서.'),
    ('', '유도등 완료와 실제 인수일을 제공하는 문서는 P01 전체에 없다.'),
    ('', 'P01 전체에 출하대 차양 설치나 계약 면적이 없다.'),
    ('W007 W018 W025 W029', '9월 8일 환기 업무 실제 승인을 직접 기록한 당일·후기 네 문서.'),
    ('W007 W018 W025 W029', '환기 업무 승인과 팬 세 대를 함께 명시한다. W007 교차 언급도 두 정보를 갖춘다.'),
    ('W014', '9월 29일 오후 순회 지정. 자동폐쇄기는 두 개 모두 작업 전이며 쉼터 완료는 배경.'),
    ('W003 W014 W025', '쉼터 세 대 교체·시험 완료와 안내판 세 장만 부착한 상태를 함께 명시.'),
    ('W003 W014 W025', '9월 18일 실제 완료의 직접 진술. 19일 전사와 21일 비용 정리를 구분.'),
    ('W011', '9월 7일 아침 의견 수첩 지정. 세 위치 시험의 제안 마감은 9월 18일.'),
    ('W029', '9월 8일 정한 위치명은 창가·중앙·안쪽. 후속 현장명 사용만으로 표기 결정일을 대체하지 않는다.'),
    ('W018', '9월 12일 중앙·안쪽은 적치물 이동 시간이 더 필요해 작업에서 빠졌다.'),
    ('W003 W011 W018 W025 W029', '팬 한 대 단가 대신 세 대 업무 총액 2,100,000원을 알려 주는 근거다. 짧은 질의의 모호성을 기록한다.'),
    ('W003 W011 W018 W025 W029', '세 대 및 2,100,000원 두 사실을 직접 가진 다섯 문서.'),
    ('', 'P02 전체의 자동폐쇄기 언급 네 문서는 모두 승인 전·미완료. 완료 인수 자료 없음.'),
    ('', 'P02 전체에 직원쉼터 정수기 교체의 공급업체 결정이 없다.'),
    ('W029 W036', '9월 8일 안내판 미승인을 직접 진술한 두 문서. 9월 10일 승인 사실로 대체하지 않는다.'),
    ('W036', '9월 8일 미승인과 안내판 1,500,000원을 함께 제공. W029에는 안내판 금액이 없다.'),
    ('W003', '9월 18일 쉼터 완료를 다음 날 옮긴 기록 지정. 안내판은 세 장 부착·두 장 잔여.'),
    ('W025', '9월 21일 비용수첩 지정. 안내판은 세 장 진행·두 장 잔여.'),
    ('W005 W016 W032', '안내판 실제 인수 10월 1일의 세 직접 진술. 후속 작성일을 제외한다.'),
    ('W024', '9월 17일 위치 메모에서 유지한 목표는 10월 1일.'),
    ('W007', '9월 10일 승인 조건은 방향 화살표와 문구의 현장 대조.'),
    ('W016', '인수 다음 날 운영 기록에서 방문자가 어느 갈림길에 멈췄는지 적도록 요청.'),
    ('W007 W016 W024 W025 W032 W036', '시점 제한 없는 안내판 1,500,000원 조회. W025 교차 언급 포함. 최초 견적서만을 지정하지 않는다.'),
    ('W007 W016 W024 W025 W032 W036', '표기만 바뀐 동일 안내판 총액. 전 과정의 직접 수치는 1,500,000원으로 일치.'),
    ('', 'P02 전체에 완료된 자동폐쇄기 정산이 없다. 480,000원은 제안으로만 등장.'),
    ('', 'P02 전체에 자동발권기 설치나 장비 회사 선택 기록이 없다.'),
    ('W001 W026 W028 W035', '회의실 실제 승인일 9월 16일을 직접 명시한 네 문서. 교육실 승인보다 하루 앞섬.'),
    ('W026', '교육실과 공통 연락 창구를 두는 결정 및 회의실 승인이 함께 있다. 담당자는 서윤.'),
    ('W017', '10월 12일 예약 점검 지정. 복도 음성안내기는 미반입·미완료이고 회의실 인수는 별개.'),
    ('W010 W017 W028', '회의실 두 세트 전체 완료와 교육실 두 대만 설치한 상태를 함께 직접 제공.'),
    ('W010 W017 W028', '9월 30일 회의실 완료·인수의 직접 증거. 10월 1일 입력일과 구분.'),
    ('W020', '9월 14일 제안 단계 지정. 양방향 시험 마감 제안은 9월 30일.'),
    ('W020', '한 세트 구성품 세 가지 카메라·마이크·스피커를 모두 직접 열거.'),
    ('W035', '9월 22일 작은 방 설치·시험을 직접 명시. W013은 9월 28일 잔여 상태라 지정 사건일을 직접 증명하지 않음.'),
    ('W001 W010 W020 W028 W035', '시점·단계 없는 화상장비 총액 3,600,000원 조회. 직접 금액 다섯 문서.'),
    ('W001 W010 W013 W017 W020 W026 W028 W035', '계약 단위와 수량은 두 세트. 다른 가족 문서 W013·W026의 직접 교차 언급도 포함.'),
    ('', 'P03 전체의 음성안내기 네 문서는 미반입·미설치 상태뿐. 완료 현장 확인 자료 없음.'),
    ('', 'P03 전체에 전동스크린 계약이나 그 수량은 없다. 화면 공유 시험과 다른 업무.'),
    ('W001', '9월 16일 교육실 승인 대기의 직접 진술. 다음 날 승인을 소급하지 않는다.'),
    ('W008', '9월 15일 미승인 제안 지정. 접속기 네 대를 명시.'),
    ('W010', '10월 1일 전사 기록 지정. 교육실 두 대만 설치·두 대 잔여로 전체 미완료.'),
    ('W028', '10월 5일 자료 대조 노트 지정. 교육실 접속기 두 대 잔여.'),
    ('W019 W022 W033', '교육실 실제 완료·인수 10월 15일의 직접 진술. 전사·정리·의견일과 구분.'),
    ('W008', '9월 15일 최초 제안 지정. 설치·이동 접속 시험 목표는 10월 15일.'),
    ('W008', '실제 수강생 자료 대신 공통 예제 파일을 사용한다는 직접 진술.'),
    ('W026', '9월 17일 승인 조건은 앞쪽·뒤쪽 좌석 사이 이동 시험. 나중 실시 기록은 조건 결정의 근거가 아님.'),
    ('W008 W013 W019 W026 W028 W033', '접속기 네 대 업무 총액 2,400,000원. W028의 명시적 견적 교차 언급도 포함.'),
    ('W008 W013 W019 W026 W028 W033', '네 대와 2,400,000원 두 사실을 가진 여섯 문서. 별도 복도 제안 금액은 제외.'),
    ('', 'P03 전체에 복도 음성안내기 완료·인수일이 없다. 가장 늦은 기록도 미설치.'),
    ('', 'P03 전체에 출석단말 설치 업체·계약 금액이 없다. 교육용 시험 단말과 별개.'),
]

REVIEW_COVERAGE_NOTES = [
    '독립 검토자가 허용된 원문 36개, 메타데이터 36행, 근거 129개, 질의 72개를 검색 실행 전 읽었다. 질의마다 해당 소유자의 12개 후보를 모두 대조했다.',
    '독립 검토에서 기존 129개 근거의 업무 귀속·승인/완료 상태·원문 인용을 유지했다. 중복 설명을 별도 사건으로 늘리지 않았으며 독립 설비 상태 주장 누락을 발견하지 않았다.',
    '인용 상태는 인용에 명시된 동작의 범위를 따른다. 포장·반입·전사·정산자료 대조 등의 완료를 설비 업무 전체 완료로 추정하지 않았다. 이 카탈로그의 done 근거는 전체 약정 범위의 직접 완료 진술이다.',
    'W009-E04에는 조명 교체와 함께 처리할 수 없다는 타 업무 대비가 포함된다. 실제 상태 주어는 비상통로 유도등이며 not_done 귀속이 맞다. 공동 주장·타 업무 포함 인용·중첩 인용의 mixed 진단은 의미 귀속 오류와 자동으로 같지 않다. 현재 인용 간 문자 범위 중첩은 없다.',
    '후기 기록이 과거 승인일·실제 완료일을 직접 제공하면 허용한다. 질의가 특정 기록·작성일·문서 종류·사건일을 제한하면 해당 범위를 충족해야 한다. 단순 후속 잔여 상태로 과거의 특정 작업일을 역추정하지 않았다.',
    '짧은 금액 질의와 표기 변형 질의는 첫 견적서나 특정 자료 단계만을 요구하지 않는 것으로 검토했다. 동일 업무 수량·총액이 견적부터 정산까지 일치하며 직접 기재된 문서를 허용한다. 견적의 존재만으로 승인을 추정하거나 총액에서 개별 단가를 임의 산출하지 않는다.',
    '질의에만 존재하는 신규 업무 N001~N006은 업무 식별을 위해 추가했다. 원문에 해당 업무가 존재한다거나 실제 업무를 수행했다는 뜻이 아니며 근거 entries는 만들지 않았다.',
    '같은 소유자의 다른 family 문서라도 실제 focus 업무를 직접 증명하면 정답이 될 수 있다. wrong_target_document_ids는 다른 family이면서 해당 질의 조건을 충족하지 않는 문서이며, 그 문서가 focus 업무를 전혀 언급하지 않는다고 단정하지 않는다.',
]

def review_queries():
    queries, query_sha = read_input('queries-raw.json')
    query_validation, _ = read_input('query-validation.json')
    rows = queries['rows']
    errors = []
    def ck(ok, detail):
        if not ok:
            errors.append(detail)
    ck(len(rows) == len(REVIEW_SPECS) == 72, '72 query coverage')
    ck(len({r['task_id'] for r in rows}) == 72, 'unique task IDs')
    ck(collections.Counter(r['actor'] for r in rows) == {'P01': 24, 'P02': 24, 'P03': 24}, 'query owner balance')
    ck(collections.Counter(r['family_id'] for r in rows) == {f'K{i}': 12 for i in range(1, 7)}, 'query family balance')
    ck(collections.Counter(r['answerability'] for r in rows) == {'answerable': 60, 'unanswerable': 12}, 'answerability balance')
    new_businesses = queries['new_businesses']
    ck(len(new_businesses) == 6, 'new business count')
    merged = copy.deepcopy(SOURCE['businesses']) + copy.deepcopy(new_businesses)
    business_map = {b['business_id']: b for b in merged}
    ck(len(business_map) == len(merged) == 15, 'merged business uniqueness')
    for i, business in enumerate(new_businesses, 1):
        ck(business['business_id'] == f'N{i:03d}', f'new business {i} ID')
        ck(business['owner'] == f'P{((i - 1) // 2) + 1:02d}', f'new business {i} owner')
        ck(all(norm(alias) not in norm(d['text']) for alias in [business['name']] + business['aliases'] for d in DOCS.values() if d['owner'] == business['owner']), f'new business {i} unexpectedly present')
    per_query = []
    for i, (row, spec) in enumerate(zip(rows, REVIEW_SPECS), 1):
        tid = f'X{i:03d}'
        family_num = (i - 1) // 12 + 1
        family = f'K{family_num}'
        position = (i - 1) % 12 + 1
        expected_actor = f'P{(family_num + 1) // 2:02d}'
        extra = f'K{family_num if family_num % 2 else family_num - 1}-extra'
        focus = f'N{family_num:03d}' if position == 12 else extra if position == 11 or (position == 3 and family_num % 2) else family
        expected_form = {1: 'approval_inquiry', 2: 'approval_filter', 3: 'completion_inquiry', 4: 'completion_filter', 11: 'completion_filter'}.get(position, 'other')
        expected_state = ('approved' if family_num % 2 else 'not_approved') if position == 2 else ('done' if family_num % 2 else 'not_done') if position == 4 else 'done' if position == 11 else None
        expected_kind = 'status_version' if position <= 4 else 'temporal' if position <= 6 else 'direct_fact' if position <= 8 else 'terse_ambiguous' if position == 9 else 'token_variant' if position == 10 else 'unanswerable'
        accepted = spec[0].split()
        ck(row['task_id'] == tid and row['family_id'] == family and row['actor'] == expected_actor, f'{tid} task ordering/ownership')
        ck(row['kind'] == expected_kind, f'{tid} kind')
        ck(row['focus_business_id'] == focus, f'{tid} independent focus')
        ck(row['question_form'] == expected_form and row['requested_state'] == expected_state, f'{tid} question form/state')
        ck(row['focus_business_id'] in business_map and business_map[row['focus_business_id']]['owner'] == row['actor'], f'{tid} focus owner')
        ck(row['focus_quote'] and row['focus_quote'] in row['query'], f'{tid} exact focus substring')
        ck(all(q and q in row['query'] for q in row['background_quotes']), f'{tid} exact background substring')
        ck(set(row['accepted_document_ids']) == set(accepted), f'{tid} independent accepted-set mismatch')
        ck(len(row['accepted_document_ids']) == len(set(row['accepted_document_ids'])), f'{tid} duplicate accepted IDs')
        ck(row['answerability'] == ('answerable' if accepted else 'unanswerable'), f'{tid} independent answerability')
        candidates = sorted(did for did, d in DOCS.items() if d['owner'] == row['actor'])
        ck(len(candidates) == 12 and set(accepted) <= set(candidates), f'{tid} complete candidate owner boundary')
        for did in row['wrong_target_document_ids']:
            ck(did in DOCS and DOCS[did]['owner'] == row['actor'] and DOCS[did]['family_id'] != row['family_id'] and did not in accepted, f'{tid} wrong-target constraint {did}')
        if expected_kind == 'status_version':
            ck(len(row['wrong_target_document_ids']) >= 1, f'{tid} missing status negative')
        if expected_form in {'approval_filter', 'completion_filter'} and accepted:
            action = 'approval' if expected_form == 'approval_filter' else 'completion'
            for did in accepted:
                ck(any(e['doc_id'] == did and e['business_id'] == focus and e['action'] == action and e['state'] == expected_state for e in SOURCE['evidence_catalog']), f'{tid} accepted document missing focus-state evidence {did}')
        if expected_form == 'completion_inquiry':
            for did in accepted:
                ck(any(e['doc_id'] == did and e['business_id'] == focus and e['action'] == 'completion' and e['state'] == 'not_done' for e in SOURCE['evidence_catalog']), f'{tid} inquiry negative evidence')
                ck(any(e['doc_id'] == did and e['business_id'] != focus and e['action'] == 'completion' and e['state'] == 'done' for e in SOURCE['evidence_catalog']), f'{tid} inquiry background completion contrast')
        per_query.append({'task_id': tid, 'reviewed_owner_candidate_ids': candidates, 'independent_accepted_document_ids': accepted, 'focus_business_id': focus, 'question_form': expected_form, 'requested_state': expected_state, 'independent_review_reason': spec[1], 'candidate_decisions': [{'doc_id': did, 'accepted': did in accepted} for did in candidates], 'raw_gold_matches_independent_review': set(row['accepted_document_ids']) == set(accepted)})
    ck(query_validation['query_json_sha256'] == query_sha, 'query-validation raw hash')
    ck(query_validation['source_document_sha256'] == SOURCE_SHA, 'query-validation source hash')
    overlaps = []
    for did, doc in DOCS.items():
        spans = [(e['evidence_id'], doc['text'].index(e['quote']), doc['text'].index(e['quote']) + len(e['quote'])) for e in SOURCE['evidence_catalog'] if e['doc_id'] == did]
        for ix, (id1, start1, end1) in enumerate(spans):
            for id2, start2, end2 in spans[ix + 1:]:
                if max(start1, start2) < min(end1, end2):
                    overlaps.append([id1, id2])
    return queries, query_sha, merged, per_query, {'passed': not errors, 'errors': errors, 'reviewed_tasks': 72, 'reviewed_candidate_decisions': len(per_query) * 12, 'evidence_span_overlaps': overlaps}

def exclusive_json(name, obj):
    content = (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path = AUTHORING / name
    with path.open('xb') as stream:
        stream.write(content)
    # This is a reviewer-owned new artifact, not another input.
    observed = path.read_bytes()
    assert observed == content and json.loads(observed) == obj
    return hashlib.sha256(content).hexdigest()

def finalize():
    source_check = check_source()
    queries, query_sha, merged, per_query, query_check = review_queries()
    assert source_check['passed'], source_check['errors']
    assert query_check['passed'], query_check['errors']
    assert not query_check['evidence_span_overlaps']
    reviewed_queries = copy.deepcopy(queries)
    catalog = {'dataset_id': SOURCE['dataset_id'], 'synthetic': True, 'businesses': merged, 'entries': copy.deepcopy(SOURCE['evidence_catalog']), 'coverage_notes': copy.deepcopy(SOURCE['coverage_notes']) + REVIEW_COVERAGE_NOTES, 'reviewed_source_sha256': SOURCE_SHA, 'reviewed_query_sha256': query_sha, 'review_status': 'independent_pre_search_review_passed'}
    focus = {'dataset_id': SOURCE['dataset_id'], 'synthetic': True, 'rows': [{'task_id': r['task_id'], 'business_id': r['focus_business_id'], 'focus_quote': r['focus_quote'], 'background_quotes': copy.deepcopy(r['background_quotes']), 'question_form': r['question_form'], 'requested_state': r['requested_state'], 'scope_note': r['scope_note']} for r in reviewed_queries['rows']]}
    reviewed_sha = exclusive_json('queries-reviewed.json', reviewed_queries)
    catalog_sha = exclusive_json('evidence-catalog-reviewed.json', catalog)
    focus_sha = exclusive_json('task-focus-reviewed.json', focus)
    changes = []
    for i, business in enumerate(queries['new_businesses'], 1):
        task = queries['rows'][12 * i - 1]
        changes.append({'change_id': f'G{i:03d}', 'target': f"evidence-catalog-reviewed.json.businesses[{business['business_id']}]", 'change_type': 'query_only_business_registration', 'before': None, 'after': copy.deepcopy(business), 'source_basis': {'query_task_id': task['task_id'], 'query_quote': task['focus_quote'], 'source_document_evidence': [], 'reason': '해당 소유자 원문 12개에 이 업무가 없음을 전수 확인. 질의 실제 대상의 등록이며 원문 업무 존재나 상태 증거를 생성하지 않음.'}})
    # Verify original bytes still match the hashes read before creating outputs.
    _, final_source_sha = read_input('documents-raw.json')
    _, final_query_sha = read_input('queries-raw.json')
    _, final_metadata_sha = read_input('metadata-raw.json')
    assert final_source_sha == SOURCE_SHA and final_query_sha == query_sha and final_metadata_sha == METADATA_SHA
    report = {
        'dataset_id': SOURCE['dataset_id'], 'synthetic': True, 'passed': True, 'reviewed_tasks': 72,
        'review_scope': '검색 실행 전 원문 기반의 독립 의미·구조 검토. 구현·검색 코드·성능·이전 평가·다른 보고서 미열람.',
        'changes': changes, 'issues': [], 'query_content_change_count': 0, 'gold_change_count': 0, 'focus_annotation_change_count': 0, 'existing_evidence_entry_change_count': 0, 'business_registry_addition_count': 6,
        'raw_queries_sha256': query_sha, 'reviewed_queries_sha256': reviewed_sha, 'raw_source_sha256': SOURCE_SHA, 'raw_metadata_sha256': METADATA_SHA,
        'reviewed_catalog_sha256': catalog_sha, 'reviewed_task_focus_sha256': focus_sha,
        'inputs_read': sorted(set(INPUTS_READ)),
        'coverage': {'source_documents_reviewed': 36, 'metadata_rows_reviewed': 36, 'evidence_entries_reviewed': 129, 'original_businesses_reviewed': 9, 'query_only_businesses_reviewed': 6, 'total_reviewed_businesses': 15, 'tasks_reviewed': 72, 'candidate_documents_per_task': 12, 'candidate_decisions_reviewed': 864, 'answerable': 60, 'unanswerable': 12, 'status_version': 24, 'temporal': 12, 'direct_fact': 12, 'terse_ambiguous': 6, 'token_variant': 6, 'owner_task_counts': dict(collections.Counter(r['actor'] for r in queries['rows'])), 'family_task_counts': dict(collections.Counter(r['family_id'] for r in queries['rows'])), 'all_focus_and_background_quotes_exact_query_substrings': True},
        'source_checks': source_check, 'query_checks': query_check,
        'metadata_review': {'passed': True, 'semantic_rows_reviewed': 36, 'issues': [], 'raw_modified': False, 'author_annotation_exposure_preserved': METADATA.get('annotation_exposure'), 'review_findings': '36개 제목·범주·태그는 각 본문에 근거한다. 제목 120자 이하, 범주 네 허용값, 태그 3~5개·각 40자 이하를 확인했다.'},
        'evidence_review': {'passed': True, 'entries_retained_without_changes': 129, 'independent_missing_state_claims_found': 0, 'overlapping_quote_pairs': [], 'mixed_context_notes': ['W009-E04의 타 업무 대비를 확인했으며 실제 상태 주어와 business_id는 일치한다. 혼합 진단 가능성을 범위 주석에 보존했다.'], 'administrative_or_partial_action_inference_used': False},
        'source_bytes_unchanged_after_review': True, 'query_bytes_unchanged_after_review': True, 'metadata_bytes_unchanged_after_review': True,
        'review_notes': REVIEW_COVERAGE_NOTES, 'per_query_review': per_query,
        'limitations': ['검토와 자동 검사는 원문·질의 주석의 정합성에 관한 것이며 검색 성능을 측정하지 않았다.', '가상 업무 여섯 계열과 세 소유자에 한정된 자료다. 언어 표현·업무 유형이 유사하게 반복되므로 다른 실제 업무로의 일반화 성능을 증명하지 않는다.', '무정답은 주어진 소유자 문서 집합에 대한 판단이며 현실 세계에 업무가 존재하지 않는다는 주장이 아니다.'],
        'write_policy': '모든 검토 산출물 최초 배타 생성(x 모드). raw 파일 수정 없음.',
    }
    report_sha = exclusive_json('gold-review.json', report)
    lines = [
        '# 독립 원문·질의·근거 검토', '',
        '검색 실행 전에 허용된 다섯 입력 파일만 읽고 검토했다. 결과는 통과이며 미해결 문제는 없다.', '',
        '- 원문 36개, 메타데이터 36행, 기존 근거 129개를 전수 검토했다.',
        '- 질의 72개 각각에 대해 소유자 후보 12개를 대조했다(총 864개 판단).',
        '- 정답 있음 60개·없음 12개, 소유자별 24개, 계열별 12개를 확인했다.',
        '- 질문 문구·정답·focus 주석·기존 근거 변경은 각각 0건이다.',
        '- 원문에 없는 질의 전용 업무 6개를 검토본 업무 등록부에 추가했다. 근거 문장은 추가하지 않았다.',
        '- 원문·질의·메타데이터 raw 파일의 바이트 해시는 검토 전후 일치했다.', '',
        '## 의미 검토 기준', '',
    ]
    lines += [f'- {note}' for note in REVIEW_COVERAGE_NOTES]
    lines += ['', '## 변경 기록', '', '| 대상 | 변경 | 원문 근거 |', '|---|---|---|']
    for change in changes:
        lines.append(f"| {change['after']['business_id']} | 질의 전용 신규 업무 등록 | {change['source_basis']['query_task_id']}의 실제 대상. 소유자 원문 전체에 해당 업무 근거 없음 |")
    lines += ['', '## 질의별 독립 대조', '', '| 질의 | 실제 대상 | 허용 문서 | 독립 검토 이유 |', '|---|---|---|---|']
    for row in per_query:
        lines.append(f"| {row['task_id']} | {row['focus_business_id']} | {', '.join(row['independent_accepted_document_ids']) or '없음'} | {row['independent_review_reason']} |")
    lines += ['', '## 검증과 한계', '', '모든 인용은 본문에 정확히 한 번 존재하며 NFKC·소문자·공백 제거·양끝 문장부호 제거 뒤에도 길이 10자 이상, 유일한 위치를 유지한다. 모든 질의 focus와 배경 인용은 질문의 실제 부분 문자열이다. 메타데이터 범주·길이·태그 규칙과 본문 근거를 확인했다.', '', '메타데이터 작성자는 source 파일 내 근거 주석 일부를 보았다는 노출 기록을 유지했다. 본 검토자는 구현·검색 결과·이전 평가를 읽지 않았다. 이 결과는 정답·주석 검토의 통과이며 서비스 성능이나 실제 환경의 일반화 성능을 뜻하지 않는다.', '', f'- raw source SHA-256: `{SOURCE_SHA}`', f'- raw queries SHA-256: `{query_sha}`', f'- reviewed queries SHA-256: `{reviewed_sha}`', f'- gold-review.json SHA-256: `{report_sha}`', '']
    markdown = '\n'.join(lines)
    with (AUTHORING / 'gold-review.md').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(markdown)
    assert (AUTHORING / 'gold-review.md').read_text(encoding='utf-8') == markdown
    print(json.dumps({'passed': True, 'reviewed_tasks': 72, 'reviewed_candidate_decisions': 864, 'issues': 0, 'gold_changes': 0, 'query_changes': 0, 'evidence_entry_changes': 0, 'business_registry_additions': 6, 'output_files': 5, 'raw_queries_sha256': query_sha, 'reviewed_queries_sha256': reviewed_sha}, ensure_ascii=False, indent=2))

if __name__ == '__main__' and '--check-all' in sys.argv:
    _, _, _, _, query_result = review_queries()
    print(json.dumps({'source': check_source(), 'queries': query_result}, ensure_ascii=False, indent=2))

if __name__ == '__main__' and '--finalize' in sys.argv:
    finalize()
