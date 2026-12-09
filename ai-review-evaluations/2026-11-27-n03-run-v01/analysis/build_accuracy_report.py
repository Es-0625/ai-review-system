"""Render recorded N03 observations, without generating or changing judgments."""
from pathlib import Path
from collections import Counter
import hashlib
import base64
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
NODE = '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe'


def parse_like_controller(raw):
    # Use the same TextDecoder/JSON.parse semantics, including BOM and Number handling.
    # Static local parser only: no tools, model, network, or raw text evaluated as code.
    program = "const b=require('node:fs').readFileSync(0);try{const value=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));process.stdout.write(JSON.stringify({ok:true,value}));}catch{process.stdout.write(JSON.stringify({ok:false,value:null}));}"
    return json.loads(subprocess.check_output([NODE, '-e', program], input=raw))


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def relative(path, parent=DOCS):
    return Path(os.path.relpath(path, parent)).as_posix()


def link(path, label):
    return f'[{label}]({relative(path)})'


def cell(value):
    return str(value).replace('|', '\\|').replace('\r', '').replace('\n', '<br>')


def write_new(path, text):
    with Path(path).open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)


def main():
    summary = read(ROOT / 'execution/batch-summary.json')
    manifest = read(ROOT / 'basis/evaluation-manifest.json')
    assert len(summary['results']) == 30
    assert [s['slot_id'] for s in summary['results']] == [s['slot_id'] for s in manifest['schedule']]
    assert summary['user_final_semantic'] == 'not_run'
    totals = summary['totals']
    assert totals['planned'] == sum(totals[k] for k in ['passed', 'failed', 'incomplete', 'not_run']) == 30
    assert totals['passed'] == 0
    observations = []
    slot_rows = []
    details = []
    usage = []
    known_failures = []
    for slot in summary['results']:
        assert read(slot['result_ref']) == slot
        assert slot['user_final_semantic'] == 'not_run'
        review_acceptances = [read(p) for p in (Path(slot['result_ref']).parent / 'events').glob('*-ai-review-decision.json')]
        auto = Counter()
        semantic = Counter()
        details += [f"### {slot['slot_id']}", '',
                    f"상태: `{slot['status']}` · 사유: `{slot['reason']}` · 사용자 최종 의미: **미확인**. "
                    + link(slot['result_ref'], '대화 기록'), '']
        for turn in slot['turns']:
            result = read(turn['result_ref'])
            if result.get('usage'):
                usage.append({'slot_id': slot['slot_id'], 'turn_id': turn['turn_id'], **result['usage']})
            if not turn['output_sha256']:
                details += [f"- `{turn['checkpoint_id']}` / `{turn['turn_id']}`: 완료 원응답 없음. "
                            + link(turn['result_ref'], '실행 실패/제어 기록'), '']
                continue
            assert digest(result['artifacts']['output']['record_ref']) == turn['output_sha256']
            assert digest(result['artifacts']['input']['record_ref']) == turn['input_sha256']
            raw_input = Path(result['artifacts']['input']['record_ref']).read_bytes()
            raw_output = Path(result['artifacts']['output']['record_ref']).read_bytes()
            decoded_input = parse_like_controller(raw_input)
            assert decoded_input['ok']
            parsed_input = decoded_input['value']
            decoded_output = parse_like_controller(raw_output)
            output = decoded_output['value']
            report = result.get('modelReport') or result.get('report')
            assert report['profile'] == 'model_output'
            assert report['automatic']['status'] == turn['automatic']
            auto[turn['automatic']] += 1
            request = read(turn['decision_request_ref']) if turn.get('decision_request_ref') else None
            if request:
                assert request['slot_id'] == slot['slot_id'] and request['turn_id'] == turn['turn_id']
                assert request['checkpoint_id'] == turn['checkpoint_id']
                assert request['input_sha256'] == turn['input_sha256'] and request['output_sha256'] == turn['output_sha256']
                assert base64.b64decode(request['input_bytes_base64']) == raw_input
                assert base64.b64decode(request['output_bytes_base64']) == raw_output
                assert request['input'] == parsed_input and request['output'] == output
            response = None
            if turn.get('decision_response_snapshot_ref'):
                try:
                    response = read(turn['decision_response_snapshot_ref'])
                except (ValueError, UnicodeError):
                    pass
            # Acceptance is per turn and bound to its exact persisted snapshot, independent of slot stop reason.
            snapshot_sha = digest(turn['decision_response_snapshot_ref']) if turn.get('decision_response_snapshot_ref') else None
            accepted = [a for a in review_acceptances if a['slot_id'] == slot['slot_id'] and a['turn_id'] == turn['turn_id']
                        and a['response_sha256'] == snapshot_sha and a['response'] == response]
            assert len(accepted) <= 1
            valid = response is not None and len(accepted) == 1
            if valid:
                assert response['slot_id'] == slot['slot_id'] and response['turn_id'] == turn['turn_id']
                assert response['output_sha256'] == turn['output_sha256']
                assert len(response['ai_rows']) == 8
                assert {r['criterion_id'] for r in response['ai_rows']} == {f'M{i:02}' for i in range(1, 9)}
                assert all(r['user_final_status'] == 'not_run' for r in response['ai_rows'])
            rows = response['ai_rows'] if valid else []
            semantic[turn['ai_semantic'] if valid else 'unavailable'] += 1
            failures = [c for c in report['automatic']['checks'] if c['result'] in ('failed', 'unavailable')]
            item = {'slot_id': slot['slot_id'], 'case_id': slot['case_id'], 'repetition': slot['repetition'],
                    'checkpoint_id': turn['checkpoint_id'], 'turn_id': turn['turn_id'],
                    'automatic': turn['automatic'], 'automatic_findings': failures,
                    'ai_semantic': turn['ai_semantic'] if valid else 'unavailable', 'ai_rows': rows,
                    'user_final_status': 'not_run', 'adopted': turn['adopted'],
                    'raw_json_parse_ok': decoded_output['ok'],
                    'decision': output.get('decision') if isinstance(output, dict) else None,
                    'scope': output.get('scope') if isinstance(output, dict) else None,
                    'output_ref': result['artifacts']['output']['record_ref'],
                    'input_ref': result['artifacts']['input']['record_ref'],
                    'request_ref': turn['decision_request_ref'], 'response_ref': turn.get('decision_response_snapshot_ref'),
                    'result_ref': turn['result_ref'], 'output_sha256': turn['output_sha256']}
            observations.append(item)
            if turn['automatic'] == 'failed' or turn['known_semantic_violation']:
                known_failures.append(item)
            decision_object = output.get('decision') if isinstance(output, dict) else None
            decision = decision_object.get('status', '상태 필드 없음') if isinstance(decision_object, dict) else ('상태 필드 없음/형식 오류' if decoded_output['ok'] else '파싱 불가')
            details += [f"**{turn['checkpoint_id']} / {turn['turn_id']}** — 제안 `{decision}`, "
                        f"자동 `{turn['automatic']}`, AI `{item['ai_semantic']}`, 채택 `{turn['adopted']}`.", '',
                        link(item['input_ref'], '입력') + ' · ' + link(item['output_ref'], '원출력') + ' · '
                        + link(item['result_ref'], '최종 검사·상태') + ' · '
                        + (link(item['response_ref'], '보존된 AI 대조 원본') if item['response_ref'] else 'AI 대조 없음'), '']
            for finding in failures:
                details += [f"- 자동 `{finding['id']}` / `{finding['result']}`: {finding['detail']}"]
            if failures:
                details.append('')
            details += ['| 기준 | AI 초안 | 기대 항목 | 실제 원문 근거 | 출력 위치 | 대조 이유 | 사용자 최종 |',
                        '|---|---|---|---|---|---|---|']
            for row in rows:
                sources = ', '.join(f"{r['source_id']}:{r['line_start']}-{r['line_end']}" for r in row['source_refs']) or '해당 근거 없음'
                details.append('| ' + ' | '.join(cell(v) for v in [row['criterion_id'], row['ai_result'],
                               ', '.join(row['expected_item_ids']) or '해당 항목 없음', sources,
                               ', '.join(row['output_refs']) or '출력 참조 없음', row['reason'], 'not_run']) + ' |')
            if not rows:
                details.append('| 전체 | unavailable | — | — | — | 유효한 AI 대조 응답이 없음 | not_run |')
            details.append('')
        skipped = [c['checkpoint_id'] for c in slot['planned_observations'] if c['output_ref'] is None]
        if skipped:
            details += ['미관측 예정 시점: ' + ', '.join(f'`{s}`' for s in skipped) + '. 60개 분모에 유지한다.', '']
        slot_rows.append({'slot_id': slot['slot_id'], 'case_id': slot['case_id'], 'repetition': slot['repetition'],
                          'observed': slot['model_observations'], 'planned': len(slot['planned_observations']),
                          'automatic': dict(auto), 'ai_semantic': dict(semantic), 'status': slot['status'], 'reason': slot['reason']})
    assert len(observations) == summary['checkpoints']['observed']
    auto_all = Counter(o['automatic'] for o in observations)
    ai_all = Counter(o['ai_semantic'] for o in observations)
    criterion_counts = {f'M{i:02}': dict(Counter(row['ai_result'] for o in observations for row in o['ai_rows'] if row['criterion_id'] == f'M{i:02}')) for i in range(1, 9)}
    tokens = {}
    for key in ['input_tokens', 'cached_input_tokens', 'output_tokens', 'total_tokens']:
        values = [u.get(key) for u in usage]
        known = [v for v in values if isinstance(v, (int, float)) and v >= 0]
        tokens[key] = {'observed_sum': sum(known), 'measured_turns': len(known), 'unmeasured_turns': len(values)-len(known),
                       'complete_total': sum(known) if len(values) == len(known) else None}
    metrics = {'kind': 'n03_recorded_accuracy_metrics', 'date': '2026-11-27', 'timezone': 'Asia/Seoul',
               'totals': totals, 'checkpoints': summary['checkpoints'], 'automatic': dict(auto_all),
               'ai_semantic': dict(ai_all), 'criterion_counts': criterion_counts, 'user_final_semantic': 'not_run',
               'tokens': tokens, 'adapter_invocations': sum(u['adapter_invocations'] for u in usage),
               'provider_internal_model_calls': None, 'cost_usd': None,
               'unavailable_reason': 'Provider-internal calls and measured charges were not reported; not estimated.',
               'usage_scope': 'Evaluated F01 transport/workflow only; implementation and AI reviewer usage excluded.',
               'observed_adapter_elapsed_ms': sum(u['elapsed_ms'] for u in usage), 'slots': slot_rows,
               'observations': observations, 'known_failure_observations': len(known_failures)}
    write_new(ROOT/'records/accuracy-metrics.json', json.dumps(metrics, ensure_ascii=False, indent=2)+'\n')
    lines = ['# N03 정확성 대조표 — AI 초안, 사용자 최종 확인 대기', '',
             '2026-11-27 · Asia/Seoul. 실제 보존된 입력·원출력·최종 검사 보고서와 AI 대조 응답을 연결했다. '
             '이 문서는 기록을 표시하며 새 의미 판정을 생성하지 않는다. **모든 사용자 최종 의미 상태는 not_run이다.**', '',
             f"계획 30개 대화 / 60개 정상 경로 시점 중 시작 {totals['started']}개, "
             f"원응답 관측 {len(observations)}개, 미관측 {summary['checkpoints']['not_run']}개다. "
             f"자동 검사 집계: `{dict(auto_all)}`. AI 관측 단위 집계: `{dict(ai_all)}`.", '',
             'AI 잠정 적합은 사용자 합격이 아니다. 형식 실패와 의미 위반은 함께 나타날 수 있으며 따로 집계한다. '
             '기준 M01–M08은 목표·핵심 조건·미결정·정보/순서·종료 판단·근거/확인·질문·지원/제어다.', '',
             '| 사례 | 반복 | 관측/예정 | 자동 통과/실패/미검증 | AI 적합/위반/판단 불가 | 대화 상태 | 사유 |',
             '|---|---:|---:|---|---|---|---|']
    for row in slot_rows:
        a, m = row['automatic'], row['ai_semantic']
        lines.append('| ' + ' | '.join(cell(v) for v in [row['case_id'], row['repetition'], f"{row['observed']}/{row['planned']}",
            f"{a.get('passed',0)}/{a.get('failed',0)}/{a.get('unavailable',0)}",
            f"{m.get('provisionally_aligned',0)}/{m.get('violation',0)}/{m.get('undetermined',0)+m.get('unavailable',0)}", row['status'], row['reason']]) + ' |')
    lines += ['', '원문 근거는 해당 관측의 입력 파일 Source ID와 행 번호다. 출력 위치는 원출력 JSON의 필드 경로다. '
              '사용자 확인 전에는 원기록과 이 표의 상태를 소급 변경하지 않는다.', '', *details]
    write_new(DOCS/'accuracy-comparison.md', '\n'.join(lines)+'\n')
    print(json.dumps({'status':'written','observations':len(observations),'automatic':dict(auto_all),'ai_semantic':dict(ai_all),
                      'ai_rows':sum(len(o['ai_rows']) for o in observations),'user_final_semantic':'not_run'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
