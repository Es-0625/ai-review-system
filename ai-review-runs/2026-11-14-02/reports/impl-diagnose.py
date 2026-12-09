"""Preserve all prior eligible references and trace only current dev functions.

This does not run search/ranking, a comparison arm, or read new holdout inputs.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'service'))
from doc_service.search_intent import query_constraints, target_evidence
from doc_service.search_scope import state_expressions


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


CAUSES = {
    'AF001': '자료 위치 검토 메모가 질문 대상에 남음',
    'AF002': '승인된 뒤의 이름을 못 읽고 이번에를 대상으로 선택',
    'AF003': '자료 위치·미지원 곡 수량이 대상에 남음; 끝나지 부정 술어 미관찰',
    'AF004': '옮겼다고와 끝나지 상태 술어 미지원; 동관 부분 범위 미해결',
    'AF013': '자료 위치가 질문 대상에 남음; 승인 앞 동작 뒤 판본 수식도 별도 연결 한계',
    'AF014': '승인을 받지 못한 뒤의 실제 대상을 읽지 못함',
    'AF015': '현장일지 시점에는 자료 위치가 대상에 남음',
    'AF016': '동일 교체 동작 반복 시 앞의 이름 새벽을 버림; 날짜가 있는 조직 보고서 접수도 미지원',
    'AF025': '회신에서는 자료 위치가 대상에 남음; 거절했다는 승인 부정 미지원',
    'AF026': '정답 승인 근거 정상 사용; 비정답 AE016 거절했다 별도 상태 오판',
    'AF027': '결정서 자료 위치가 대상에 남음; 계획 보고 원문은 uncertain 유지 필요',
    'AF028': '끝나지 부정 술어 미지원으로 승인 양보절 선택; 재심 대상/승인 정의문 오회수',
    'AF037': '정답 승인 근거 정상 사용; 동점 순위/배경 점수는 범위 밖',
    'AF038': '승인된 뒤 대상을 읽지 못하고 별도로를 이름으로 선택',
    'AF039': '확인 요청서만 보면 위치가 대상에 남음; 반복 점검은 앞 이름 손실',
    'AF040': '반복 점검은 앞 이름 손실; 곳 수량·외항 부분 범위 미지원; 끝나지 미관찰',
    'AF049': '실행안에 함께 적힌 자료 설명이 대상에 남음',
    'AF050': '승인되지 않은 뒤의 실제 대상을 읽지 못함',
    'AF051': 'uncertain 보고 인용 사용; 끝나지 부정 술어는 미관찰; 곳 범위 미지원',
    'AF052': '보고 인용 사용하나 조직·도착/수령 기록 형식은 uncertain; 곳 범위 미지원',
    'AF058': '붙여 쓴 이름/약칭 연결 한계; 설치했다고와 끝나지 술어 미관찰; 곳 범위 미지원',
    'AF061': '정답 승인 부정 근거 정상 사용',
    'AF062': '승인되지 않은 뒤의 대상을 못 읽고 이번에를 선택; 주지 않았다 부정도 미지원',
    'AF063': '인수 메모 자료 위치; 정비했다고 술어 미지원; 이차 전언의 동작 생략; 판본/수량 혼동',
    'AF064': '부분 보고 done 정상 사용; 전체 끝나지 술어 미관찰; 비정답 AE034 조직 완료보고 접수 오판',
}


def main():
    prior = ROOT.parent / '2026-11-14-01/reports/saved-result-diagnostics.json'
    old = read(prior)['datasets']['holdout']
    references = old['references']
    tasks = {t['task_id']: t for t in read(ROOT / 'dev/bundle/tasks.json')}
    documents = {d['doc_id']: d['expected_text'] for d in read(ROOT / 'dev/bundle/assets/documents.json')}
    rows = []
    for task_id in dict.fromkeys(ref['task_id'] for ref in references):
        task = tasks[task_id]
        constraints = query_constraints(task['query'])
        rows.append({
            'task_id': task_id, 'query': task['query'], 'cause': CAUSES[task_id],
            'prior_task': next(t for t in old['tasks'] if t['task_id'] == task_id),
            'prior_references': [ref for ref in references if ref['task_id'] == task_id],
            'prechange_constraints': constraints,
            'prechange_gold_traces': {doc: target_evidence(constraints, documents[doc])
                                      for doc in task['accepted_document_ids']},
        })
    cases = []
    for task_id, doc_id in [('AF024', 'AE010'), ('AF026', 'AE016'), ('AF064', 'AE034')]:
        constraints = query_constraints(tasks[task_id]['query'])
        cases.append({'task_id': task_id, 'doc_id': doc_id,
                      'constraints': constraints,
                      'evidence': target_evidence(constraints, documents[doc_id])})
    paths = [prior, ROOT / 'dev/bundle/tasks.json', ROOT / 'dev/bundle/assets/documents.json',
             *sorted((ROOT / 'service/doc_service').glob('*.py'))]
    report = {'stage': 'prechange', 'new_holdout_reads': 0, 'comparison_runs': 0,
              'scope': '25 eligible dev questions / 34 gold references; local query/evidence traces only',
              'prior_counts': old['counts'], 'prior_coverage': old['coverage'], 'rows': rows,
              'non_gold_state_mismatch_cases': cases,
              'source_sha256': {str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p):
                                hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    dest = ROOT / 'reports/impl-diagnosis-before.json'
    if dest.exists():
        raise SystemExit('Refusing to overwrite preserved prechange evidence')
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    lines = ['# 변경 전 근거 회수·보고 진단', '',
             '이전 저장 설명과 현재 dev의 질문/근거 함수만 대조했다. 새 holdout 열람·검색/점수 비교 실행은 0회다.', '',
             '25질문의 기존 분할: 같은 업무 근거 사용 6, 미검증 인용만 사용 1(AF028), 근거 없음 18. '
             '34참조는 업무 연결 확인 사용 7, 연결 단계 제외 17, 관찰·제외 양쪽 없음 10이다. '
             '범위까지 확인한 엄격 회수 4/34와 혼합하지 않는다.', '',
             '| 질문 | 기존 정답 참조 | 진단 |', '| --- | --- | --- |']
    for row in rows:
        refs = '; '.join(r['evidence_id'] + ':' + r['stage'] for r in row['prior_references'])
        lines.append('| ' + row['task_id'] + ' | ' + refs + ' | ' + row['cause'] + ' |')
    lines += ['', '실제 보고 상태 오판 두 건은 AF024/AE010(끝났다고 남아 있다)과 AF064/AE034'
              '(조직의 완료 보고 접수)다. AF026/AE016의 승인을 거절했다는 별도의 승인 부정 오판이다. '
              '세 후보 모두 해당 질문의 정답 문서는 아니며 인용 상태와 질문 조건 충족을 구분한다.', '',
              '보완 설계: 자료 위치와 관형 상태 뒤 대상, 반복 동작의 명시 이름, 명시 과거 수행/끝나지 부정, '
              '닫힌 명사 조합의 조직 보고자 및 전체 유한 보고/접수 구문을 각각 재현한다. '
              '일반 자유 인명·임의 수식, 범위 계산·단위 확대, 판본·시점·점수·무정답 기능은 확대하지 않는다.', '',
              '독립 주석·검사기는 수정하지 않는다. 현재 상태/범위/fit와 원문 인용·연결 정보는 계속 분리한다. '
              '개별 과거 수행은 전체 완료로 승격하지 않는다. [원문·변경 전 함수 출력·해시](impl-diagnosis-before.json).', '']
    (ROOT / 'reports/impl-diagnosis-before.md').write_text('\n'.join(lines), encoding='utf8')
    print(json.dumps({'questions': len(rows), 'references': len(references), 'report': str(dest)}))


if __name__ == '__main__':
    main()
