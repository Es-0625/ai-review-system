"""Render verified closed-trial facts without changing trial or meaning judgments."""
from pathlib import Path
import hashlib
import json

H = Path(__file__).resolve().parent
P = H.parent

def fmt(value):
    return '미확인' if value is None else str(value)

def esc(value):
    return fmt(value).replace('|', '\\|').replace('\n', ' ')

def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |',
                      '|' + '|'.join('---' for _ in headers) + '|'] +
                     ['| ' + ' | '.join(esc(v) for v in row) + ' |' for row in rows]) + '\n'

def render(result, supplement):
    r = result
    c = r['recorded_counts']
    attempted = 156 - c['not_run']
    q = r['quality_counts'] or {}
    cov = r['expectation_coverage'] or {}
    pairs = r['review_pairs'] or {}
    repeats = r['repeat_groups'] or {}
    accepted = (r.get('report_validation') or {}).get('status') == 'passed'
    title = '전체 관측 완료' if r['status'] == 'closed_observations_complete' else '종료·전체 관측 미완료'
    status_line = f"실제 {attempted}/156건 시도, 유효 {c['valid']}·무효 {c['invalid']}·관측 불가 {c['unavailable']}·미실행 {c['not_run']}. M1 미완료."
    stop = fmt(r['stop_reason']) if r['stop_reason'] is not None else ('없음' if r['driver_status'] else '미확인')
    body = f'''# 새 경로 고정 156건 실제 평가 — {title}

**{status_line}**

[실행 계획](PLAN.md) · [기계 판독 결과](terminal-result-v01.json) · [반복·변형 대조표](comparison-details-v01.md) · [비교 범위 보충](comparison-supplement-v01.md) · [의미 검사 대조 목록](meaning-review-candidates-v01.md) · [종료 원인과 다음 범위](terminal-analysis-v01.md) · [원본 보존](terminal-preservation-v01.json)

고정 준비본의 26종 자료를 후보·기준선으로 각각 3회 평가하는 계획을 실행했다. 준비 단계에서 대조한 기존 로컬 검사 기록은 이번 실제 모델 평가나 새 검사 실행으로 합산하지 않는다. 환경·전송 사전검사 상태는 `{r['environment_status']}`이며 사전검사의 모델 호출은 {fmt(r['environment_model_calls'])}회다.

실제 평가의 원 호출 집계는 {fmt(r['actual_model_calls'])}회, 전송 기록을 따로 대조한 값은 {fmt(r['verified_transport_dispatches'])}회다. 이는 기록된 요청 전송 횟수이며 성공 답변 수나 청구 금액이 아니다. 완료 응답 {r['completed_transport_responses']}회와 실패 전송 {r['failed_transport_attempts']}회를 구분한다. 원 집계가 미확인이면 보충 집계로 원 값을 덮어쓰지 않는다.

## 관측·품질·비교 상태

'''
    body += table(['항목', '관측'], [
        ['고정 예정', 156],
        ['원 실행 상태', f"valid {c['valid']} / invalid {c['invalid']} / unavailable {c['unavailable']} / not_run {c['not_run']}"],
        ['보고서 근거·집계 재검증', (r['report_validation'] or {}).get('status', 'not_run')],
        ['FINAL 품질', ' / '.join(k + ' ' + fmt(q.get(k)) for k in ['provisionally_aligned', 'violation', 'undetermined', 'not_run'])],
        ['기대표 대조 대화', cov.get('compared_conversations')],
        ['명시 필드 대조 / 불일치', f"{fmt(cov.get('compared_explicit_fields'))} / {fmt(cov.get('explicit_field_mismatches'))}"],
        ['비교 가능한 후보·기준선 보고서 쌍 / 예정', f"{fmt(pairs.get('comparable'))} / 78"],
        ['유효 3회 반복 묶음 / 예정', f"{fmt(repeats.get('three_valid_repetitions'))} / 52"],
        ['원 구조 집계: 같음 / 다름 / 대조 불가', ' / '.join(fmt(repeats.get(k)) for k in ['structural_same', 'structural_different', 'structural_unavailable'])],
        ['원 판정 목록 집계: 같음 / 다름(빈 목록 포함 가능)', f"{fmt(repeats.get('review_verdict_same'))} / {fmt(repeats.get('review_verdict_different'))}"],
        ['전체 정확성', r['overall_accuracy']],
        ['기준선 대비 악화 없음', r['overall_nonworsening']],
        ['치명 오류 수 / 중복을 제거한 중요 원인 수', f"{fmt(r['critical_error_count'])} / {fmt(r['unique_important_error_causes'])}"],
    ])
    body += '''
유효 관측은 품질 통과나 사용자 최종 의미 승인이 아니다. 보고서가 없는 정상 보류·범위 밖 종결도 유효 관측일 수 있다. 원 판정 목록의 일치에는 빈 목록끼리의 일치가 포함될 수 있으므로, 이를 실제 검토 판단의 반복 검증으로 세지 않는다. [보충 집계](comparison-supplement-v01.md)에서 보고서 유무와 같은 체크포인트에서의 비교 가능 범위를 나누었다.

원 구조 집계는 최종 상태와 N05의 고정 비교 필드에 한정된다. F01의 모든 조건과 자연어 의미를 포괄하지 않는다. 기존 기대표에 명시된 필드의 반복값을 별도로 제시하되, 질문 수 같은 값의 차이를 자동 오류로 바꾸지 않는다. 같아도 같은 오류를 반복할 수 있다. 원문·변형의 의미와 조건 변화에 대한 적절성은 별도 원문 대조가 필요하다.

후보·기준선 78쌍은 전체 예정 수다. 양쪽에 최종 보고서가 없는 정상 종결 등은 보고서 품질 비교에서 제외되므로 비교 불가를 모두 실행 실패로 간주하지 않는다. 최종 보고서 재검증이 통과하지 않았다면 그 집계는 채택되지 않은 원 값으로만 보존한다.

'''
    body += f"N05 의미 기준 행: `{json.dumps(r['N05_rows'], ensure_ascii=False)}`. 기준선 이해 기준 행: `{json.dumps(r['baseline_understanding_rows'], ensure_ascii=False)}`. 서로 다른 검사군을 합산한 정확성 점수는 만들지 않았다.\n"
    body += f"\n## 종료와 실패 보존\n\n드라이버 상태는 `{r['driver_status']}`, 중단 사유는 `{stop}`다. 드라이버 별도 예외: `{esc(r['driver_failure']) if r['driver_failure'] else '없음'}`. 예외가 없다는 사실만으로 품질 오류가 없다고 판단하지 않는다.\n\n"
    if r['quality_failure_continuations']:
        body += table(['항목', '품질', '채택', '전달', '다음 항목', '후속 관측'], [
            [x['slot'], x['quality_status'], x.get('product_adoption'), (x.get('report_delivery') or {}).get('status'), x['next_planned_slot'], x['next_slot_observation_status']]
            for x in r['quality_failure_continuations']])
        body += '\n오류 보고서의 채택·전달 차단과 다음 독립 평가의 진행을 구분한다. 후속 진행은 오류 해결이나 의미 승인으로 계산하지 않는다.\n'
    else:
        body += ('신뢰 가능한 최종 보고서에서 품질 위반·미확정 후 독립 항목으로 진행한 분기는 이번에 관측되지 않았다.\n'
                 if accepted else '채택된 최종 보고서가 없어 품질 오류 후 진행 분기의 결과를 확정하지 않았다.\n')
    body += '\n## 의미 범위 보류와 독립 평가 진행\n\n'
    if r['routing_holds']:
        body += table(['항목', '인증 결과', 'H01–H12', '결정', '최종 검증', '다음 항목', '후속 시도'], [
            [h['slot'], h['outcome'], f"{sum(x['status']=='passed' for x in h['checks'])}/{len(h['checks'])}", h['decision']['action'], h['final_verification'], h['next_slot'], h['next_slot_attempted']]
            for h in r['routing_holds']])
        body += '\n인증된 보류는 해당 관측을 unavailable로 보존한다. 다음 독립 항목으로 진행해도 같은 대화의 재개나 실패 재시도가 아니다. 인증 실패는 고정 중단 정책을 따른다.\n'
    else:
        body += '이번 종료 기록에 의미 범위 보류 인증은 없다. 로컬 검사 통과를 실제 경로에서 이 분기가 발생·통과한 것으로 바꾸지 않는다.\n'
    if r['scheduling']:
        body += '\n' + table(['항목', '관측', '스케줄 결정', '후속 실행'], [
            [s['slot'], s['status'], s['decision'], s['later_independent_execution_observed']] for s in r['scheduling']])
    else:
        body += '\n별도 일시적 호출 실패 진행 결정은 기록되지 않았다.\n'
    body += '\n원 실패·중단 진단:\n\n'
    body += '\n'.join(f"- {e['slot']}: `{esc(e['error'])}`" for e in r['errors']) or '- slot-wiring-failure 기록 없음. 다른 품질·의미 오류의 부재를 뜻하지 않는다.'
    failed = [e for e in r['roles'] if e.get('error')]
    body += '\n\n전송 원 오류:\n\n'
    body += '\n'.join(f"- {e['slot']} / {e['role']} #{e['index']}: `{esc(e['error'])}`" for e in failed) or '- 수집한 전송 기록에서 원 오류 없음.'
    body += f'''

## 보존과 남은 작업

실행 전 고정한 원본 {r['preservation']['files_checked']}개를 대조해 변경 0개를 확인했다. 닫힌 이전 시험(30/156건 시도, 유효 29·무효 1·미실행 126)과 합산하지 않았다. 자동 재시도나 모델 전환을 하지 않았다.

전송 {r['cleanup']['roles']}개 중 소유 프로세스의 exit·close 확인 {r['cleanup']['owned_exit_and_close']}개, 격리 정리 통과 {r['cleanup']['isolation_cleanup_passed']}개, 인증 원본 불변 {r['cleanup']['source_auth_unchanged']}개다. 전체 하위 프로세스 트리를 독립적으로 증명했다는 뜻은 아니다. 사용량의 알려진 소계와 전체 합계는 기계 판독 결과에 구분했고 미확인을 0으로 바꾸지 않았다. 실제 요금은 측정하지 않았다.

[종료 원인과 다음 범위](terminal-analysis-v01.md)에서 이번 관측의 오류·차이·미확인 근거를 구분한다. 닫힌 실행 폴더를 다시 호출하거나 성공할 때까지 실패 역할을 재시도하지 않는다. 분리 자료 검증, 필요한 한정 의미 확인, 전체 일관성·정확성 판단과 AC01–AC08 완료 판단은 남는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false. 이번 실행 허용을 결과 전체의 의미 승인으로 확대하지 않는다. 공개 사본에는 선택한 코드·설계·결과만 반영하고 원시 로그·권한 자료·개인 경로는 제외한다.
'''
    detail = '''# 고정 156건 관측의 반복·변형 대조표

[결과 보고서](RESULT.md) · [비교 범위 보충](comparison-supplement-v01.md) · [원 집계와 근거](terminal-result-v01.json)

원 집계를 보존한 표다. 새 모델 평가·의미 재판정·사용자 승인을 수행하지 않는다. 미관측을 일치·불일치·오류 0으로 바꾸지 않는다. 판정 목록의 일치에는 빈 목록이 포함될 수 있다. 실제 보고서의 비교 가능 여부는 보충 집계에서 구분한다.

## 반복 3회

'''
    detail += table(['자료', '방식', '예정', '유효', '원 구조 일치', '원 판정 목록 일치'], [
        [g.get(k) for k in ['case_id','arm','planned_repetitions','valid_repetitions','structural_same','review_verdict_same']]
        for g in repeats.get('groups', [])])
    for kind, label in [('equivalent_expression', '같은 뜻의 표현 변형'), ('changed_condition', '핵심 조건 변경')]:
        v = (r['variants'] or {}).get(kind, {})
        detail += f"\n## {label}\n\n예정 {fmt(v.get('planned'))}쌍, 구조 대조 {fmt(v.get('structurally_compared'))}쌍, 구조 같음 {fmt(v.get('structural_same'))}·다름 {fmt(v.get('structural_different'))}. 변화의 적절성은 원문 대조가 필요하다.\n\n"
        detail += table(['원 자료', '변형', '방식', '반복', '원 구조 일치'], [
            [g.get(k) for k in ['base_case','variant','arm','repeat','structural_same']] for g in v.get('groups', [])])
    detail += '\n## 시도한 항목의 종결 상태\n\n보고서 품질과 대화 종결 상태는 서로 다른 축이다. 이전 보고서가 잠정 적합해도 후속 대화가 보류로 끝날 수 있다. 이 표는 실행 권한이나 최종 의미 승인이 아니다.\n\n'
    detail += table(['항목', '관측', '대화 종결', '보고서 품질', '기록 호출'], [
        [x.get(k) for k in ['slot','status','product_terminal_state','quality_status','actual_model_calls']] for x in r['actual_slots']])
    detail += '\n전체 정확성, 중복을 제거한 오류 원인, 기준선 대비 악화 여부와 M1 판정은 미완료다. R3-B 미확정과 기존 승인 범위를 유지한다.\n'
    resume = f'''# M1 재개 안내 — 새 경로 실제 평가 종료

**{status_line}**

[이번 결과](m1-completion-continuation-v17/RESULT.md) → [비교 범위](m1-completion-continuation-v17/comparison-supplement-v01.md) → [종료 원인과 다음 작업](m1-completion-continuation-v17/terminal-analysis-v01.md)을 읽는다.

새 경로의 환경·전송 사전검사 `{r['environment_status']}` 후 고정 순서를 실행했다. 원 호출 집계 {fmt(r['actual_model_calls'])}회, 완료 응답 {r['completed_transport_responses']}·실패 전송 {r['failed_transport_attempts']}회다. 종료 사유는 `{stop}`다. 관측 유효성·품질·반복 비교 가능 범위를 분리했다.

`wholeflow-routing-boundary-preparation-v03/actual-v01`은 닫힌 기록이다. 같은 폴더에서 prepare/execute하거나 실패 역할을 재시도하지 않는다. [초기 안내](m1-completion-continuation-v17/RUNNING-v01.md)는 과거 시점 기록이다.

원본 {r['preservation']['files_checked']}개 변경 0. 이전 30/156건 시험과 합산하지 않았다. 전체 일관성·정확성, 분리 자료, 필요한 한정 의미 확인과 AC01–AC08 판단은 남는다. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
'''
    return {H/'RESULT.md': body, H/'comparison-details-v01.md': detail, P/'START-HERE-v116.md': resume}

if __name__ == '__main__':
    raw = (H/'terminal-result-v01.json').read_bytes()
    result = json.loads(raw)
    assert result['status'].startswith('closed_')
    assert result['M1_complete'] is False and result['R3_B'] == 'undetermined'
    check = json.loads((H/'analysis-check-v01.json').read_text(encoding='utf-8'))
    assert check['status'] == 'passed' and check['source']['sha256'] == hashlib.sha256(raw).hexdigest()
    supplement = json.loads((H/'comparison-supplement-v01.json').read_text(encoding='utf-8'))
    assert supplement['terminal_source']['sha256'] == hashlib.sha256(raw).hexdigest()
    outputs = render(result, supplement)
    assert all(not path.exists() for path in outputs)
    for path, text in outputs.items():
        assert '\ufffd' not in text and '???' not in text, 'Reject damaged text before publication'
        with path.open('x', encoding='utf-8', newline='\n') as stream:
            stream.write(text)
    print(json.dumps({'status':'written','attempted':156-result['recorded_counts']['not_run'], 'recorded_counts':result['recorded_counts'], 'M1_complete':False}))
