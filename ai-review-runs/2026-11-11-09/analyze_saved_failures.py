"""Explain the one saved held-out run; never call the service or change inputs."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib, json

ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')
def read(p): return json.loads(p.read_text(encoding='utf8'))
def write(p, text):
    with p.open('x', encoding='utf8') as f: f.write(text)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    run = ROOT/'reports/holdout-01'
    rows = [json.loads(l) for l in (run/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
    by_id = {r['task_id']: r for r in rows}
    summary = read(run/'summary.json'); sem = summary['semantic_diagnostics']
    answerable = [d for d in sem['details'] if by_id[d['task_id']]['answerability'] == 'answerable']
    negative = [d for d in sem['details'] if by_id[d['task_id']]['answerability'] == 'unanswerable']
    supported = [{'task_id':r['task_id'], 'doc_id':doc, 'query':r['query'], 'gold':r['accepted_document_ids'], 'explanation':e}
        for r in rows for doc,e in r['improved']['candidate_explanations'].items() if e['state']['status'] == 'supported']
    losses = [r for r in rows if r['answerability']=='answerable' and r['metadata']['hit1'] and not r['improved']['hit1']]
    gains = [r for r in rows if r['answerability']=='answerable' and not r['metadata']['hit1'] and r['improved']['hit1']]
    tied_losses = [r['task_id'] for r in losses if r['improved']['gold_in_top_tie']]
    tied_gains = [r['task_id'] for r in gains if len(r['improved']['top_tie_ids'])>1]
    no_gold = [d['task_id'] for d in sem['details'] if d['expected_mode']=='filter' and not by_id[d['task_id']]['accepted_document_ids']]
    missing_explanations = [d['task_id'] for d in sem['details'] if any(x['status']=='unavailable' for x in d['gold_checks'])]
    annotations = {
        'V001': '허가 의미의 “주문해도 된다고 했나요”를 상태 확인으로 인식하지 못했다. 저장된 question_mode=none이다.',
        'V002': '“승인된 자료 중”은 승인 조건인데, 뒤의 “몇 대씩 놓는지”를 상태 확인으로 읽어 inquiry로 바뀌었다. 승인 조건이 사라진 채 고유 토큰 일치로 U023이 앞섰다. 순위 저하 전체를 이 오분류 하나의 인과 효과로 분리 측정한 것은 아니다.',
        'V004': '“인수까지 마쳤다는” 완료 조건을 인식하지 못했다. 모든 상태는 unknown인데 U002/U018/U031이 동점이고 ID순으로 정답 U002가 먼저 나왔다. 적중 개선을 완료 이해의 성공으로 해석하지 않는다.',
        'V014': '미승인 조건은 맞게 분류했다. 그러나 긴 대상 표현과 생략된 본문 주어를 연결하지 못해 U012의 제작 보류를 different_or_unresolved_target로 제외했다. 1위 적중과 근거 지원은 다르다.',
        'V026': '승인 조건 뒤 “누가 … 하는지”를 inquiry로 오분류했다. 정답 U016은 U025/U036과 동점에서 ID순으로 1위가 되었다.',
        'V030': '정답 회의 문서 U030도 document_role_unresolved였다. 고유 일치가 수업·추가 두 개로 줄어 1위에서 9위로 내려갔다. 대상 약칭과 문서 종류·고유 토큰 제한의 한계가 겹친다.',
        'V038': '미승인과 회의 종류 조건은 함께 유지했다. 하지만 정답 U024의 “예비 물량 제작”을 예비 재료상자와 연결하지 못했고, 앞의 “교체 요청”을 동작으로 잡았다. 문서 종류도 unresolved다. U001/U024 동점에서 ID순으로 정답이 2위다.',
        'V039': '인용된 “배송 완료”와 실제 질문 대상인 회원용 재료상자를 분리하지 못했다. target_terms는 월/일에만 남았다. 상태는 unknown이고 동일 날짜의 다른 문서 U003과 정답 U025가 동점이다. 시간 함수는 날짜 언급 검사로서 예정/실행과 사건 대상을 충분히 구분하지 않는다.',
        'V062': '“승인을 보류한”을 not_approved가 아닌 approved로 분류했다. 정답 U015의 “야외 표지”와 질문의 “야외 집결지 표지”를 연결하지 못해 unknown으로 남았다. U010/U015/U032 동점에서 정답은 2위다.',
        'V063': '실제 질문은 5월 12일 대피 안내판도 모두 부착되었는지이다. parser는 앞의 소식지 배포 완료를 filter/done, target=소식지, action=deployment로 잡았다. 허용 정답 U017 안의 “소식지 … 배포를 마쳤다”를 supported 근거로 사용했다. 정답 문서는 찾았지만 질문 대상과 근거 대상이 다르다. 지정한 다른 문서의 필터만 보는 wrong_target 검사는 이 inquiry/정답 문서 내부 오연결을 포착하지 않는다.',
        'V069': '“대피 안내판 비용”에서 비용 관련 근거를 충분히 구별하지 못했다. 고유 토큰 대피/안내판이 같은 11개 문서가 동점이라 비정답 U004가 먼저 나왔다. 중복 가점을 없애는 것만으로 관련성을 정렬할 수 없다.'
    }
    selected = []
    for tid, note in annotations.items():
        r = by_id[tid]
        docs = set(r['accepted_document_ids'])
        for a in ARMS: docs.update(x['doc_id'] for x in r[a]['response']['data']['results'][:1])
        selected.append({'task_id':tid, 'query':r['query'], 'question_form':r['question_form'],
            'requested_state':r['requested_state'], 'gold':r['accepted_document_ids'],
            'ranks':{a:r[a]['rank'] for a in ARMS}, 'improved_top_tie_ids':r['improved']['top_tie_ids'],
            'interpretation':note, 'candidate_explanations':{d:r['improved']['candidate_explanations'][d] for d in sorted(docs)}})
    result = {'created_at_utc':datetime.now(timezone.utc).isoformat(), 'service_calls':0,
        'scope':'Saved-response arithmetic and explicitly identified analyst interpretations; no causal ablation or retuning.',
        'source_sha256':{p.name:sha(p) for p in (run/'paired-results.jsonl', run/'summary.json')},
        'state_form_answerable':{'correct':sum(d['form_correct'] for d in answerable),'total':len(answerable)},
        'state_form_unanswerable':{'correct':sum(d['form_correct'] for d in negative),'total':len(negative)},
        'all_candidate_state_counts':dict(Counter(e['state']['status'] for r in rows for e in r['improved']['candidate_explanations'].values())),
        'supported_candidates':supported, 'lost_hit1_with_gold_in_top_tie':tied_losses,
        'gained_hit1_with_top_tie':tied_gains,
        'filter_gold_absent_ids':no_gold, 'filter_missing_gold_explanation_ids':missing_explanations,
        'cases':selected}
    write(ROOT/'reports/holdout-failure-analysis.json', json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    lines = ['# 새 평가의 실패·우연한 적중 분석', '',
        '동결한 코드와 한 번의 검색 실행에서 저장한 설명을 분석했다. 검색 호출·입력 변경·규칙 수정·추가 평가 없음. 아래 원인은 저장된 규칙 출력에 대한 해석이며 각 요인의 독립적인 인과 효과를 실험으로 분리하지 않았다.', '',
        '## 수치와 진단 범위', '',
        f'- 질문 성격·방향: 정답 있는 상태 질문 {sum(d["form_correct"] for d in answerable)}/{len(answerable)}, 무정답 상태 조건 {sum(d["form_correct"] for d in negative)}/{len(negative)}. 합계 {sem["form_correct"]}/{sem["form_total"]}.',
        f'- 정답 있는 상태 조건 12개: 정답 supported 0개, 모든 정답 unknown 12개. 전체 후보 설명 864개 중 상태 unknown 863개, supported 1개.',
        '- 지정한 다른 문서의 필터 12쌍은 모두 unknown이었다. 오지원 0/12는 포괄적인 대상 이해의 성공률이 아니다. inquiry와 정답 문서 내부의 다른 업무 근거를 검사하지 않는 공백이 V063에서 실제 드러났다.',
        f'- raw 집계 filter_gold_unavailable={sem["filter_gold_unavailable"]}는 이번에는 전부 무정답이라 gold 자체가 없는 {len(no_gold)}개다. 실제 정답 설명 누락은 {len(missing_explanations)}개이고 서비스 응답 실패도 0개다. 지표명이 이 두 상태를 합쳐 부르므로 후속에는 gold_absent와 explanation_unavailable을 분리해야 한다. 원집계는 바꾸지 않았다.',
        f'- 기존→개선 12개 악화 중 정답이 1위 동점에 포함된 것은 {len(tied_losses)}개: {tied_losses}. 개선 6개 중 1위 동점은 {len(tied_gains)}개: {tied_gains}. ID 순서는 결정적 재현을 위한 규칙이며 관련성 근거가 아니다.', '',
        '## 실제 사례', '', '| ID | 기존→개선 정답 순위 | 관찰과 해석 |', '| --- | ---: | --- |']
    for c in selected:
        lines.append(f'| {c["task_id"]} | {c["ranks"]["metadata"]}→{c["ranks"]["improved"]} | {c["interpretation"]} |')
    lines += ['', '## 다음 보완의 우선순위', '',
        '1. 실제로 묻는 대상·동작·상태를 배경 설명 및 뒤따른 세부 질문과 분리한다. “승인된 자료 중 누가”의 승인 조건, “A 완료 연락 때 B도 끝났나”의 B 확인, 보류의 부정 방향을 별도 계약으로 검토한다.',
        '2. 정확한 대상 근거를 찾는 비율과 잘못된 대상 근거를 쓰는 비율을 함께 검사한다. 핵심 명사·수량·동작과 생략된 주어의 관계를 검토하되, 단순히 대상 일치 조건을 풀어 오지원을 늘리지 않는다. 승인/완료 판정에 쓰인 본문 근거 자체도 정답과 대조해야 한다.',
        '3. 상태가 unknown일 때의 기본 관련성 순위와 동점을 개선할지 검토한다. 횟수 가점 제거, 대상·필드별 가중치, 조사·약칭 정규화를 별도 변경으로 분리해 효과를 평가한다. 현 개선안을 기본 모드로 승격할 근거는 없다.',
        '4. 사건 시점과 문서 작성 시점, 무정답 보류·추가 질문 정책은 미해결이다. 이번 자료를 향후 개발에 사용한다면 새 평가 자료를 다시 분리하고 사람의 정답 검토를 추가한다.', '',
        '[선택 사례의 원설명과 집계](holdout-failure-analysis.json) · [72개 전수 결과](holdout-query-results.md) · [원응답](holdout-01/responses.jsonl) · [전체 후보 설명](holdout-01/paired-results.jsonl)', '']
    write(ROOT/'reports/holdout-failure-analysis.md','\n'.join(lines))
    write(ROOT/'reports/report-generation-recovery.json',json.dumps({
        'observed_exception':'record_results.py:25 TypeError int(None) on unanswerable hit1',
        'initial_script':'reports/record-results-initial.py','initial_script_sha256':sha(ROOT/'reports/record-results-initial.py'),
        'correction':'Skip hit1 change arithmetic for unanswerable rows; their FP/empty display is separate.',
        'failed_attempt_wrote_output':False, 'frozen_code_or_raw_output_changed':False,'search_reruns':0,
        'final_script_sha256':sha(ROOT/'record_results.py')},ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('service_calls','state_form_answerable','state_form_unanswerable','all_candidate_state_counts','lost_hit1_with_gold_in_top_tie')},ensure_ascii=False))


if __name__ == '__main__': main()
