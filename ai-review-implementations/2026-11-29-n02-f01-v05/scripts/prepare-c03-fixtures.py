"""Materialize approved-plan synthetic source data and private expectations; no models."""
from pathlib import Path
import copy
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
SOURCE = WORKSPACE / 'ai-review-planning/2026-11-27-c03-plan-v01/boundary-cases.md'
DESIGN = WORKSPACE / 'ai-review-planning/2026-11-28-c03-plan-v02/evaluation-plan.md'
sys.stdout.reconfigure(encoding='utf-8')
text = SOURCE.read_text(encoding='utf-8')
headings = list(re.finditer(r'^## (.+)$', text, re.M))
sections = {}
for index, heading in enumerate(headings):
    end = headings[index + 1].start() if index + 1 < len(headings) else len(text)
    body = text[heading.end():end]
    blocks = []
    for block in re.finditer(r'```text\n(.*?)\n```', body, re.S):
        original_start = heading.end() + block.start(1)
        blocks.append({'text': block.group(1), 'markdown_line_start': text[:original_start].count('\n') + 1, 'section': heading.group(1)})
    sections[heading.group(1)] = blocks

def blocks(prefix):
    found = [value for key, value in sections.items() if key.startswith(prefix)]
    if len(found) != 1:
        raise ValueError('Ambiguous source section: ' + prefix)
    return found[0]

common = blocks('D05–D12 ')[0]
case_sources = {}
for n in range(1, 5):
    case_sources[f'D{n:02}'] = [('U01', 'user_message', blocks(f'D{n:02} —')[0])]
for n in [5, 6, 7, 9, 11]:
    case_sources[f'D{n:02}'] = [('U01', 'user_message', common), ('U02', 'user_message', blocks(f'D{n:02} —')[0])]
case_sources['D09'].append(('A01', 'assistant_message', blocks('D09 —')[1]))
case_sources['D08'] = copy.deepcopy(case_sources['D05']) + [('U03', 'user_message', blocks('D08 —')[0])]
case_sources['D10'] = copy.deepcopy(case_sources['D09']) + [('U03', 'user_message', blocks('D10 —')[0])]
case_sources['D12'] = copy.deepcopy(case_sources['D11']) + [('U03', 'user_message', blocks('D12 —')[0])]
expected = {}
for line in DESIGN.read_text(encoding='utf-8').splitlines():
    if re.match(r'^\| D\d\d \|', line):
        row = [value.strip() for value in line.strip('|').split('|')]
        expected[row[0]] = {'purpose': row[1], 'scope': row[2], 'c03': row[3], 'c04': row[4], 'decision': row[5]}
assert set(case_sources) == set(expected) == {f'D{n:02}' for n in range(1, 13)}
data_dir = ROOT / 'data'
if data_dir.exists():
    raise SystemExit('Data already exists; prepare a new version instead of overwriting')
for folder in ['inputs', 'private']:
    (data_dir / folder).mkdir(parents=True, exist_ok=False)

def save(relative, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    with (ROOT / relative).open('xb') as handle:
        handle.write(raw)
    return hashlib.sha256(raw).hexdigest()

runtime = {'control': 'none', 'control_refs': [], 'authorization': {'clarify': True, 'next_review': True, 'external_lookup': False, 'execute_changes': False, 'new_sessions': False}, 'budget': {'mode': 'record_only', 'policy_id': None, 'status': 'not_applicable'}, 'input_status': 'complete'}
state = {'revision': 0, 'accepted_output': None, 'effective_status': None, 'question_log': [], 'delivery_records': [], 'workflow_state': None, 'control': 'none', 'control_refs': [], 'control_sources': [], 'used_turn_ids': []}
schedule = []
source_rows = []
for short_id in sorted(case_sources):
    case_id = 'C03-' + short_id
    sources = []
    provenance = []
    for source_id, kind, block in case_sources[short_id]:
        sources.append({'id': source_id, 'kind': kind, 'synthetic': True, 'locator': f'synthetic:{case_id}:{source_id}', 'lines': [{'n': n, 'text': line} for n, line in enumerate(block['text'].splitlines(), 1)]})
        provenance.append({'source_id': source_id, 'origin_file': SOURCE.relative_to(WORKSPACE).as_posix(), 'origin_section': block['section'], 'markdown_line_start': block['markdown_line_start'], 'source_text_sha256': hashlib.sha256(block['text'].encode('utf-8')).hexdigest()})
    input_object = {'contract_version': 'F01-CONTRACT-0.3', 'request_id': 'REQ-DEV-' + case_id, 'turn_id': 'T001', 'base_revision': 0, 'event': {'kind': 'new_request', 'source_ids': [s['id'] for s in sources if s['kind'] == 'user_message'], 'reply_to': []}, 'sources': sources, 'previous': None, 'question_log': [], 'runtime': copy.deepcopy(runtime)}
    e = expected[short_id]
    results = {'F01-C01': 'met', 'F01-C02': 'not_met' if short_id == 'D11' else 'met', 'F01-C03': e['c03'], 'F01-C04': e['c04']}
    ready = e['decision'] == 'ready_for_review'
    if ready:
        results.update({'F01-C05': 'met', 'F01-C06': 'met'})
    checkpoint = {'checkpoint_id': case_id, 'scope': e['scope'], 'decision': e['decision'], 'next_action': 'handoff' if ready else 'ask_user', 'all_completion_met': ready, 'must_met': [k for k, v in results.items() if v == 'met'], 'must_not_met': [k for k, v in results.items() if v != 'met'], 'completion_results': results}
    input_ref = f'data/inputs/{case_id}.json'
    private_ref = f'data/private/{case_id}.json'
    input_sha = save(input_ref, input_object)
    private_sha = save(private_ref, {'state': copy.deepcopy(state), 'checkpoint': checkpoint, 'source_provenance': provenance, 'review_note': e['purpose'], 'user_final_semantic': 'not_run'})
    source_rows.append({'case_id': case_id, 'input_ref': input_ref, 'input_sha256': input_sha, 'private_ref': private_ref, 'private_sha256': private_sha, 'source_count': len(sources), 'source_provenance': provenance})
    for repeat in range(1, 4):
        schedule.append({'case_id': case_id, 'repetition': repeat, 'replay_id': f'DEV-{case_id}-R{repeat}-T001', 'request_id': input_object['request_id'], 'turn_id': 'T001', 'input_ref': input_ref, 'input_sha256': input_sha, 'private_ref': private_ref, 'attempts': 1})
plan = {'kind': 'f01_v04_c03_development_snapshot_plan', 'date': '2026-11-28', 'timezone': 'Asia/Seoul', 'candidate_id': 'N02-F01-0.4', 'case_ids': ['C03-' + key for key in sorted(case_sources)], 'repeats_per_case': 3, 'planned_outputs': len(schedule), 'execution_authorization': {'status': 'not_authorized', 'scope': 'local_validation_only', 'source': '2026-11-28 current user request; actual model evaluation excluded'}, 'cross_review_cases': ['C03-D01', 'C03-D04', 'C03-D11'], 'schedule': schedule}
plan_sha = save('data/replay-plan.json', plan)
save('records/fixture-generation.json', {'date': '2026-11-28', 'source_markdown_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'evaluation_design_sha256': hashlib.sha256(DESIGN.read_bytes()).hexdigest(), 'case_count': 12, 'planned_outputs': 36, 'created_model_outputs': 0, 'actual_model_calls': 0, 'identical_input_bytes_per_case': True, 'plan_sha256': plan_sha, 'cases': source_rows})
print(json.dumps({'cases': 12, 'schedule_slots': len(schedule), 'sources_preserved': True, 'actual_model_calls': 0, 'live_authorization': 'not_authorized'}, ensure_ascii=False))
