"""Read-only source/output index; never substitutes for semantic adjudication."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import sys

here = Path(__file__).resolve().parent
report = here.parent
workspace = report.parents[1]
run = workspace / 'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-actual-v03'
prefix_check = sys.argv[1:] == ['--check-prefix']
assert prefix_check or not sys.argv[1:], 'Only --check-prefix is accepted'
if not prefix_check:
    assert (run / 'driver-summary.json').is_file(), 'Wait for the actual terminal receipt'
sources = {}
entries = []
unavailable = []


def read(path):
    path = Path(path).resolve()
    relative = path.relative_to(workspace.resolve()).as_posix()
    data = path.read_bytes()
    sources[str(path)] = {'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    return json.loads(data)


def bound(ref):
    path = Path(ref['record_ref']).resolve()
    result = read(path)
    saved = sources[str(path)]
    assert saved['sha256'] == ref['sha256'] and saved['bytes'] == ref['bytes'], str(path)
    return result


def pointer(value, location):
    assert location.startswith('/')
    for part in location[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def text_at(source_map, original_id, start, end):
    lines = {line['n']: line['text'] for line in source_map[original_id]['lines']}
    assert start <= end
    return [{'line': number, 'text': lines[number]} for number in range(start, end + 1)]


def write_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(value)


validations = sorted((run / 'execution/records').glob('*slot-validation.json'))
slots = set()
for path in validations:
    validation = read(path)
    slot = validation['slot']
    assert slot['slot_id'] not in slots
    slots.add(slot['slot_id'])
    conversation = bound(validation['conversation'])
    for turn_number, turn in enumerate(conversation['turns'], 1):
        outcome = bound(turn['outcome_ref'])
        identity = {'slot_id': slot['slot_id'], 'case_id': slot['case_id'], 'repeat': slot['repeat'],
                    'arm': slot['arm'], 'turn_number': turn_number, 'checkpoint_ids': turn['checkpoint_ids'],
                    'conversation_validity': validation['validity']['status']}
        if slot['arm'] == 'candidate':
            artifacts = outcome.get('artifacts', {})
            ai = outcome.get('report', {}).get('review_status', {}).get('ai', {})
            if not all(artifacts.get(key) for key in ['input', 'output']) or not ai.get('response_record'):
                unavailable.append({**identity, 'reason': 'No bound F01 input/output/meaning response'})
                continue
            input_data = bound(artifacts['input'])
            output = bound(artifacts['output'])
            meaning = bound(ai['response_record'])
            assert meaning['input_sha256'] == artifacts['input']['sha256']
            assert meaning['output_sha256'] == artifacts['output']['sha256']
            source_map = {source['id']: source for source in input_data['sources']}
            rows = []
            for row in meaning['ai_rows']:
                excerpts = [{'source_id': ref['source_id'],
                             'lines': text_at(source_map, ref['source_id'], ref['line_start'], ref['line_end'])}
                            for ref in row['source_refs']]
                output_values = [{'pointer': ref, 'value': pointer(output, ref)} for ref in row['output_refs']]
                assert row['user_final_status'] == 'not_run'
                rows.append({'criterion_family': 'F01-understanding', 'criterion_id': row['criterion_id'],
                             'ai_status': row['ai_result'], 'reason': row['reason'],
                             'source_excerpts': excerpts, 'output_values': output_values, 'user_final': 'not_run'})
            state = output['decision']['status']
            state_detail = {'decision': output['decision'], 'next_action': output['next_action'],
                            'unknowns': output['unknowns'], 'completion': output['completion']}
            output_ref = artifacts['output']
            ai_status = ai['status']
        else:
            review = outcome.get('semantic_review', {})
            if not outcome.get('input_ref') or not outcome.get('raw_output_ref') or not review.get('artifact'):
                unavailable.append({**identity, 'reason': 'No bound baseline input/output/meaning response'})
                continue
            input_data = bound(outcome['input_ref'])
            output = bound(outcome['raw_output_ref'])
            receipt = bound(review['artifact'])
            if not receipt.get('raw_ref'):
                unavailable.append({**identity, 'reason': 'No bound baseline meaning raw response'})
                continue
            meaning = bound(receipt['raw_ref'])
            assert meaning['input_sha256'] == outcome['input_ref']['sha256']
            assert meaning['output_sha256'] == outcome['raw_output_ref']['sha256']
            source_map = {source['id']: source for source in input_data['sources']}
            id_map = {item['internal_source_id']: item['original_id'] for item in input_data['source_id_map']}
            rows = []
            for row in meaning['understanding']:
                excerpts = []
                for quote in row['source_quotes']:
                    original_id = id_map[quote['source_id']]
                    lines = text_at(source_map, original_id, quote['line'], quote['line'])
                    assert quote['quote'] in lines[0]['text']
                    excerpts.append({'source_id': original_id, 'internal_source_id': quote['source_id'],
                                     'lines': lines, 'quoted_text': quote['quote']})
                output_values = []
                for quote in row['output_quotes']:
                    value = pointer(output, quote['pointer'])
                    assert isinstance(value, str) and quote['quote'] in value
                    output_values.append({'pointer': quote['pointer'], 'value': value, 'quoted_text': quote['quote']})
                rows.append({'criterion_family': 'baseline-understanding', 'criterion_id': row['check_id'],
                             'ai_status': row['status'], 'reason': row['reason'],
                             'source_excerpts': excerpts, 'output_values': output_values, 'user_final': 'not_run'})
            assert meaning['user_final'] == 'not_run' and meaning['approval_expanded'] is False
            state = output['status']
            state_detail = {'blockers': output['blockers'], 'resume_conditions': output['resume_conditions'],
                            'reason': output['reason']}
            output_ref = outcome['raw_output_ref']
            ai_status = review['ai_status']
        entries.append({**identity, 'state': state, 'state_detail': state_detail,
                        'question_count': len(output['questions']), 'questions': output['questions'],
                        'ai_status': ai_status, 'rows': rows,
                        'output_source': sources[str(Path(output_ref['record_ref']).resolve())],
                        'user_final': 'not_run'})

for source in sources.values():
    data = (workspace / source['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest() == source['sha256'] and len(data) == source['bytes']
counts = Counter((row['criterion_family'], row['ai_status']) for entry in entries for row in entry['rows'])
summary = {'observed_slot_validations': len(slots), 'indexed_turns': len(entries),
           'indexed_meaning_rows': sum(len(entry['rows']) for entry in entries),
           'unavailable_turns': len(unavailable), 'verified_source_files': len(sources),
           'new_model_calls': 0, 'originals_modified': False}
if prefix_check:
    print(json.dumps({'mode': 'read_only_prefix_check_no_save', **summary}))
else:
    value = {'schema_version': 'M1-WHOLEFLOW-UNDERSTANDING-INDEX-0.1', **summary,
             'row_counts': [{'family': family, 'ai_status': status, 'rows': count}
                           for (family, status), count in sorted(counts.items())],
             'turns': entries, 'unavailable': unavailable, 'sources': list(sources.values()),
             'semantic_adjudication': 'not_performed_by_this_collector',
             'N05_review_rows': 'excluded; use the separate review evidence',
             'unique_correction_problems': None, 'user_final': 'not_run',
             'R3_B': 'undetermined', 'approval_expanded': False, 'M1_complete': False}
    write_new(report / 'wholeflow-understanding-v01.json', json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    lines = ['# 전체 대화의 요청 이해 근거 색인 0.1', '',
             '**원문·출력 위치를 연결한 읽기 전용 색인이다. 사용자 의미 확인이나 새 평가가 아니다.**', '',
             '| 항목 | 관측 수 |', '|---|---|']
    lines.extend('| ' + key + ' | ' + str(summary[key]) + ' |'
                 for key in ['observed_slot_validations', 'indexed_turns', 'indexed_meaning_rows', 'unavailable_turns'])
    lines += ['', 'F01의 M01–M08과 기준선 B-M01–M08을 별도 기준군으로 보존했다. N05 보고서 의미 판정은 이 색인의 범위 밖이다. 보류·범위 밖 상태에도 도착 원문, 출력 근거, 보류 이유·재개 조건을 확인할 수 있다.', '',
              '자료 해시, 참조 행·출력 위치, 기준선 인용의 포함 관계를 확인했다. 인용이 존재한다는 사실은 의미 정확성을 확정하지 않는다. AI 판정과 사유는 원값이며 새로운 정답으로 승격하지 않는다. 누락된 의미 응답은 unavailable에 남기고 오류 0으로 처리하지 않는다.', '',
              '기준 위반 행 수는 원인별 중요한 수정 문제 수와 다르다. 이 수집기는 같은 원인인지 판정하지 않으며 기존 승인 범위를 새 출력에 확대하지 않는다. R3-B undetermined, 전체 user_final not_run, M1_complete false를 유지한다.', '',
              '[원문·출력 위치·AI 판정 JSON](wholeflow-understanding-v01.json)', '']
    write_new(report / 'wholeflow-understanding-v01.md', '\n'.join(lines))
    print(json.dumps({'mode': 'terminal_index_saved', **summary}))
