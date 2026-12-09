from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def link(p):return Path(p).relative_to(ROOT).as_posix()
def text(v):return str(v).replace('|','\\|').replace('\n',' ')
def main():
    a=json.loads((ROOT/'analysis/aggregate-results.json').read_bytes())
    lines=['# 실제 연속 대화 평가: 일관성과 정확성 대조','',f"**진행 상태: 33개 일정 정리 완료 / 정상 경로 완료 {a['totals']['completed_paths']}/33 / 사용자 최종 의미 판단 미실행**",'', '2026-11-30 · Asia/Seoul. 수치는 [집계 JSON](analysis/aggregate-results.json)과 각 실행 원기록에서 가져왔다. AI 의미 대조는 잠정 판단이며 사용자 합격 판정이 아니다.','', '## 반복 일관성','', '동일한 최초 입력 3회의 scope, C01–C06, decision.status/reason_code, next_action.type을 비교한다. 후속 입력은 각 실제 이전 출력과 도착 답을 포함하므로 동일 입력이라고 주장하지 않는다. 세 관측 중 하나라도 없으면 해당 단계의 완전 일관성은 미검증이다. 같은 실패의 반복도 품질 합격을 뜻하지 않는다.','', '| 사례 | R1 / R2 / R3 경로 결과 | 최초 입력 3회 동일 | 모델 단계별 판단 | 전체 경로 |','|---|---|---|---|---|']
    labels={'consistent':'일치','different':'차이','not_fully_observed':'관측 부족'}
    for c in a['cases']:
        states=' / '.join(c['statuses'].values())
        ms=[s for s in c['stages'] if s['kind']=='model_checkpoint']
        desc='; '.join(f"E{s['event']}: {labels[s['judgment_consistency']]} ({s['observed']}/3)" for s in ms)
        first=next(s for s in c['stages'] if s['event']==1)
        lines.append(f"| {c['case_id']} {text(c['title'])} | {states} | {'확인' if first['initial_input_identical'] else '미확인/차이'} | {desc} | {labels[c['path_consistency']]} |")
    lines+=['','## 모델 지점별 정확성 대조','','자동 검사는 구조·참조·기록 관계를 검사한다. 고정 기대 필드는 범위·C03·C04·진행 상태 등을 비교한다. AI 원문 대조는 목표·조건 보존, 질문 의미, 근거·채택·철회, 답 연결 등을 확인한다. 세 관점은 별개다.','','| 지점 | 실제 판단: 범위 / C03 / C04 / 진행 / 다음 행동 | 자동 검사 | 기대 불일치 | AI 의미 대조 | 채택 | 원기록 |','|---|---|---|---|---|---|---|']
    for r in a['model_points']:
        s=r['signature']
        sig='미관측' if s is None else ' / '.join(str(x) for x in [s['scope'],s['completion'].get('F01-C03'),s['completion'].get('F01-C04'),s['decision'],s['next_action']])
        mism=r.get('expectation_mismatches')
        m='미검사' if mism is None else ('없음' if not mism else text(json.dumps(mism,ensure_ascii=False,separators=(',',':'))))
        p=r.get('result_ref');ref=f"[결과]({link(p)})" if p else r.get('not_run_reason','not_run')
        lines.append(f"| {r['slot_id']} E{r['event_number']} | {sig} | {r.get('automatic','not_run')} | {m} | {r.get('ai_semantic','not_run')} | {r.get('adopted',False)} | {ref} |")
    lines+=['','## 호출 없는 제어 지점','','| 지점 | 관측/상태 | 신규 모델 호출 / 전달 / revision 증가 | 기대 불일치 | 원기록 |','|---|---|---|---|---|']
    for r in a['control_points']:
        p=r.get('result_ref');ref=f"[결과]({link(p)})" if p else r.get('not_run_reason','not_run')
        values=' / '.join(str(r.get(k,'not_run')) for k in ['new_model_calls','new_deliveries','revision_delta'])
        lines.append(f"| {r['slot_id']} E{r['event_number']} | {r.get('observed',False)} / {r['status']} | {values} | {text(r.get('expectation_mismatches','미검사'))} | {ref} |")
    lines+=['','## AI 대조의 위반·유보 항목','','모든 원문과 실제 출력, M01–M08 대조표는 `execution/decisions/*.request.json` 및 대응 `*.response.json`에 보존돼 있다. 사용자 최종 상태는 모두 `not_run`으로 유지한다.','']
    unusual=0
    for review in a['reviews']:
        for row in review['rows']:
            if row.get('ai_result')=='provisionally_aligned':continue
            unusual+=1
            lines.append(f"- {review['slot_id']} E{review['event_number']} {review['phase']} {row.get('criterion_id')}: **{row.get('ai_result')}** — {row.get('reason')} ([기록]({link(review['record_ref'])}))")
    if not unusual:lines.append('온라인 AI 대조에서 위반·유보로 기록한 항목은 없다. 자동 실패로 온라인 대조를 받지 못한 출력의 사후 검토가 있는지는 결과 보고서에서 별도로 확인해야 한다.')
    lines+=['','최종 판단 서명의 전체 값, 전송 사용량과 세부 오류는 집계 JSON에 있으며, 미관측 값을 0회 성공 또는 정확한 판단으로 채우지 않는다.','']
    with (ROOT/'consistency-accuracy.md').open('x',encoding='utf-8') as f:f.write('\n'.join(lines))
    print(json.dumps({'created':'consistency-accuracy.md','model_rows':len(a['model_points']),'control_rows':len(a['control_points']),'ai_unusual_rows':unusual}))
if __name__=='__main__':main()
