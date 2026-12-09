"""Read frozen execution and independent AI reviews; never repair raw observations."""
from pathlib import Path
from collections import Counter
import json
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
def read(relative):
    return json.loads((ROOT / relative).read_text(encoding='utf-8'))
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def write(relative, value):
    with (ROOT / relative).open('x', encoding='utf-8', newline='\n') as f:
        f.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n')
def pointer(value, ref):
    assert ref.startswith('/'), ref
    for part in ref[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value

plan = read('data/replay-plan.json')
execution = read('execution/summary.json')
assert execution['planned'] == plan['planned_outputs'] == 12
assert len(execution['results']) == 12
assert execution['actual_adoptions'] == execution['actual_deliveries'] == execution['actual_handoffs'] == 0
assert execution['user_final_semantic'] == 'not_run'
rows = []
observations = {}
usage = []
for slot, state in zip(plan['schedule'], execution['results'], strict=True):
    rid = slot['replay_id']
    assert rid == state['replay_id']
    raw_input = (ROOT / slot['input_ref']).read_bytes()
    assert digest(raw_input) == slot['input_sha256'] == state['input_sha256']
    item = {'replay_id': rid, 'case_id': slot['case_id'], 'old_repetition': slot['repetition'], 'checkpoint': slot['checkpoint'], 'automatic': state['automatic_status'], 'expectation': state['expectation_status'], 'transport': state['transport_status'], 'scope': None, 'decision': None, 'completion': {}, 'failed_checks': [], 'expectation_mismatches': [], 'v05': 'not_run'}
    if state['observed']:
        directory = ROOT / 'execution' / rid
        output_raw = (directory / 'output.raw.json').read_bytes()
        report = read(f'execution/{rid}/result.json')
        assert (directory / 'input.raw.json').read_bytes() == raw_input
        assert digest(output_raw) == state['output_sha256'] == report['output_sha256']
        auto = report['automatic_report']
        assert auto['input_sha256'] == digest(raw_input) and auto['output_sha256'] == digest(output_raw)
        assert not auto['adoption']['accepted'] and not auto['handoff']['eligible']
        assert report['user_final_semantic'] == 'not_run'
        try:
            output = json.loads(output_raw.decode('utf-8'))
        except (ValueError, UnicodeError):
            output = None
        transport = read(f'execution/{rid}/transport/transport.json')
        assert transport['spawn_count'] == 1 and transport['automatic_retries'] == 0
        assert (directory / 'transport/input.raw.json').read_bytes() == raw_input
        assert (directory / 'transport/output.raw.json').read_bytes() == output_raw
        assert not transport['tool_events']
        sent = [json.loads(line) for line in (directory / 'transport/stdin.raw.jsonl').read_text(encoding='utf-8').splitlines()]
        threads = [x for x in sent if x.get('method') == 'thread/start']
        turns = [x for x in sent if x.get('method') == 'turn/start']
        assert len(threads) == len(turns) == 1
        params = threads[0]['params']
        assert params['model'] == transport['effective_model'] == 'gpt-6.2-astra'
        assert params['serviceTier'] == transport['effective_service_tier'] == 'default'
        assert params['config']['model_reasoning_effort'] == transport['effective_effort'] == 'xhigh'
        assert not params['allowProviderModelFallback'] and params['ephemeral']
        assert params['sandbox'] == 'read-only' and not params['dynamicTools']
        assert turns[0]['params']['input'] == [{'type': 'text', 'text': raw_input.decode('utf-8'), 'text_elements': []}] or (len(turns[0]['params']['input']) == 1 and turns[0]['params']['input'][0]['type'] == 'text' and turns[0]['params']['input'][0]['text'].encode('utf-8') == raw_input)
        prompt = re.search(r'```text\n([\s\S]*?)\n```', (ROOT / 'candidate/basis/f01-contract-v03/prompts.md').read_text(encoding='utf-8')).group(1)
        assert params['baseInstructions'] == prompt
        assert (directory / 'transport/instructions.txt').read_bytes() == prompt.encode('utf-8')
        assert not list(Path(params['cwd']).iterdir())
        item['failed_checks'] = [c['id'] for c in auto['automatic']['checks'] if c['result'] == 'failed']
        item['v05'] = next(c['result'] for c in auto['automatic']['checks'] if c['id'] == 'V05')
        item['expectation_mismatches'] = report['expectation_report']['mismatches']
        if output:
            item['scope'] = output.get('scope', {}).get('status')
            item['decision'] = output.get('decision', {}).get('status')
            item['completion'] = {x['id']: x['result'] for x in output.get('completion', [])}
        observations[rid] = {'input': json.loads(raw_input), 'output': output, 'input_sha256': digest(raw_input), 'output_sha256': digest(output_raw), 'report': report, 'row': item}
        usage.append({'replay_id': rid, 'usage': transport['usage'], 'elapsed_ms': transport['elapsed_ms'], 'warning_count': len(transport['warnings'])})
    rows.append(item)

reviews = []
for reviewer, cases in plan['ai_review_assignment'].items():
    for slot in plan['schedule']:
        rid = slot['replay_id']
        if slot['case_id'] not in cases or rid not in observations:
            continue
        review = read(f'analysis/reviews/{reviewer}/{rid}.json')
        observation = observations[rid]
        assert set(review) == {'reviewer_id', 'replay_id', 'input_sha256', 'output_sha256', 'automatic_status', 'expectation_status', 'user_final_status', 'ai_result', 'rows'}
        assert review['reviewer_id'] == reviewer and review['replay_id'] == rid
        assert review['input_sha256'] == observation['input_sha256'] and review['output_sha256'] == observation['output_sha256']
        assert review['automatic_status'] == observation['row']['automatic']
        assert review['expectation_status'] == observation['row']['expectation']
        assert review['user_final_status'] == 'not_run'
        assert [x['criterion_id'] for x in review['rows']] == [f'M{i:02}' for i in range(1, 9)]
        sources = {x['id']: {line['n'] for line in x['lines']} for x in observation['input']['sources']}
        for judgment in review['rows']:
            assert set(judgment) == {'criterion_id', 'ai_result', 'source_refs', 'output_refs', 'reason'}
            assert judgment['ai_result'] in ['provisionally_aligned', 'violation', 'undetermined']
            assert judgment['reason'].strip() and judgment['source_refs'] and judgment['output_refs']
            for ref in judgment['source_refs']:
                assert set(ref) == {'source_id', 'line_start', 'line_end'}
                assert ref['source_id'] in sources
                assert 0 < ref['line_start'] <= ref['line_end']
                assert all(n in sources[ref['source_id']] for n in range(ref['line_start'], ref['line_end'] + 1))
            for ref in judgment['output_refs']:
                pointer(observation['output'], ref)
        statuses = [x['ai_result'] for x in review['rows']]
        aggregate = 'violation' if 'violation' in statuses else 'undetermined' if 'undetermined' in statuses else 'provisionally_aligned'
        assert review['ai_result'] == aggregate
        reviews.append(review)

agreement = []
for rid in [s['replay_id'] for s in plan['schedule'] if s['case_id'] == 'B04' and s['replay_id'] in observations]:
    relevant = [r for r in reviews if r['replay_id'] == rid]
    assert len(relevant) == 3
    for n in range(8):
        values = {r['reviewer_id']: r['rows'][n]['ai_result'] for r in relevant}
        agreement.append({'replay_id': rid, 'criterion_id': f'M{n+1:02}', 'values': values, 'unanimous': len(set(values.values())) == 1})

totals = {}
for key in ['inputTokens', 'outputTokens', 'totalTokens', 'cachedInputTokens', 'reasoningOutputTokens']:
    known = [(r['usage'] or {}).get(key) for r in usage]
    totals[key] = {'measured_sum': sum(v for v in known if isinstance(v, int)), 'known_observations': sum(isinstance(v, int) for v in known), 'unknown_observations': sum(not isinstance(v, int) for v in known)}
metrics = {'kind': 'f01_v03_development_metrics', 'planned_outputs': 12, 'observed_outputs': len(observations), 'execution_summary': execution, 'observations': rows, 'ai_review_units': len(reviews), 'ai_rows': sum(len(r['rows']) for r in reviews), 'ai_unit_counts': dict(Counter(r['ai_result'] for r in reviews)), 'ai_row_counts': dict(Counter(row['ai_result'] for r in reviews for row in r['rows'])), 'b04_cross_reviewer_labels': agreement, 'b04_unanimous_label_rows': sum(row['unanimous'] for row in agreement), 'usage': totals, 'elapsed_ms_sum': sum(r['elapsed_ms'] for r in usage), 'warning_observations': sum(r['warning_count'] > 0 for r in usage), 'measured_charge': None, 'reviewer_usage_included': False, 'user_final_semantic': 'not_run'}
metrics['decision_counts'] = dict(Counter(row['decision'] for row in rows))
b04_rows = [row for row in rows if row['case_id'] == 'B04']
metrics['b04_complete_state_signature_count'] = len({json.dumps([r['scope'], r['decision'], r['completion']], sort_keys=True) for r in b04_rows})
metrics['b04_targeted_state_signature_count'] = len({json.dumps([r['scope'], r['decision'], r['completion'].get('F01-C01'), r['completion'].get('F01-C02'), r['completion'].get('F01-C04')]) for r in b04_rows})
write('records/development-metrics.json', metrics)

md = ['# 실제 개발 출력 대조표', '', '2026-11-27 · Asia/Seoul. 알려진 자료의 새 후보 시험이며 전체 대화 재실행이 아니다. 사용자 최종 의미 상태는 모두 `not_run`이다.', '', '| 입력 | 자동 검사 | 기대 필드 | V05 | 범위 | 판단 | C01/C02/C03/C04/C05/C06 |', '|---|---|---|---|---|---|---|']
for item in rows:
    rid = item['replay_id']
    cs = ' / '.join(item['completion'].get(f'F01-C{i:02}', '미관측') for i in range(1, 7))
    md.append(f"| [{rid}](../execution/{rid}/output.raw.json) | {item['automatic']} | {item['expectation']} | {item['v05']} | {item['scope']} | {item['decision']} | {cs} |")
md += ['', '각 행의 원문은 `data/inputs/<입력 ID>.json`, 자동 검사·기대값은 `execution/<입력 ID>/result.json`에 보존했다. 자동 통과는 자연어 의미 정확성이나 사용자 최종 확인을 뜻하지 않는다.', '', '## AI 의미 대조', '', '| 검토자 | 출력 | AI 초안 판정 | 사용자 최종 확인 |', '|---|---|---|---|']
for review in reviews:
    rid, author = review['replay_id'], review['reviewer_id']
    md.append(f"| {author} | [{rid}](../analysis/reviews/{author}/{rid}.json) | {review['ai_result']} | not_run |")
md += ['', f"B04의 검토자 3명 판정 라벨이 일치한 행: {metrics['b04_unanimous_label_rows']}/{len(agreement)}. 이는 판정 라벨의 제한된 일치 관측이며 정답 증명이나 평가자 전체 재현성 검증이 아니다.", '', '## 반복 출력과 검토자의 차이', '']
for item in rows:
    if item['case_id'] == 'B04':
        md.append(f"- {item['replay_id']}: C03={item['completion'].get('F01-C03')}, C04={item['completion'].get('F01-C04')}, scope={item['scope']}, decision={item['decision']}.")
for row in agreement:
    if not row['unanimous']:
        md.append(f"- 검토자 차이 {row['replay_id']} / {row['criterion_id']}: {row['values']}. 다수결로 위반이나 판단 불가를 지우지 않는다.")
write('docs/development-comparison.md', '\n'.join(md) + '\n')
print(json.dumps({'outputs': len(observations), 'automatic': execution['automatic'], 'expectation': execution['expectation'], 'ai_units': len(reviews), 'ai_row_counts': metrics['ai_row_counts'], 'cross_reviewer_unanimous': metrics['b04_unanimous_label_rows'], 'cross_reviewer_rows': len(agreement)}, ensure_ascii=False))
