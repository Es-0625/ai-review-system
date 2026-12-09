"""Read-only data-integrity checks; not a semantic judge or model evaluation."""
from pathlib import Path
import copy
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
IDS = ['B01', 'B02', 'B03', 'B04', 'B05', 'B06', 'P01', 'P02', 'X01', 'X02']
BLUEPRINTS = ['D01', 'D02', 'D03', 'D07', 'D08', 'D12', 'P01', 'P02', 'X01', 'X02']
COUNTS = [1, 5, 1, 2, 1, 1, 1, 5, 1, 2]
INPUT_KEYS = {'contract_version', 'request_id', 'turn_id', 'base_revision', 'event', 'sources', 'previous', 'question_log', 'runtime'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_bundle():
    return {'cases': read(ROOT / 'private/cases.json'),
            'comparisons': read(ROOT / 'private/comparisons.json'),
            'manifest': read(ROOT / 'evaluation-manifest.json'),
            'inputs': {cid: read(ROOT / f'inputs/{cid}.json') for cid in IDS}}


def check_bundle(bundle):
    errors = []

    def require(ok, message):
        if not ok:
            errors.append(message)

    pack = bundle['cases']
    cases = pack['cases']
    require(pack['version'] == 'N03-EVAL-0.1', 'data version')
    require(pack['synthetic'] is True and pack['independent_external_evaluation'] is False, 'synthetic provenance')
    require(pack['actual_model_observations'] == 0, 'no fabricated observations')
    require([c['case_id'] for c in cases] == IDS, 'case coverage/order')
    require([c['blueprint'] for c in cases] == BLUEPRINTS, 'blueprint coverage/order')
    require([len(c['checkpoints']) for c in cases] == COUNTS, 'checkpoint coverage/counts')
    by_id = {c['case_id']: c for c in cases}
    source_sets = {}
    for case in cases:
        cid = case['case_id']
        inp = bundle['inputs'].get(cid)
        require(inp is not None, f'{cid}: input missing')
        if inp is None:
            continue
        require(case['input_ref'] == f'inputs/{cid}.json', f'{cid}: input ref')
        require(case['mode'] == ('R01' if cid.startswith('B') else 'R02' if cid.startswith('P') else 'R03'), f'{cid}: mode')
        if cid.startswith('B'):
            require(case['base_case'] is None, f'{cid}: base case identity')
        require(bool(case['novelty'].strip()), f'{cid}: novelty explanation')
        require(set(inp) == INPUT_KEYS, f'{cid}: wire-only top-level fields')
        require(inp['contract_version'] == 'F01-CONTRACT-0.3', f'{cid}: contract')
        require(inp['request_id'] == f'N03-{cid}' and inp['turn_id'] == 'T001', f'{cid}: repeat-stable visible IDs')
        require(inp['base_revision'] == 0 and inp['previous'] is None and inp['question_log'] == [], f'{cid}: fresh state')
        require(inp['event'] == {'kind': 'new_request', 'source_ids': [s['id'] for s in inp['sources']], 'reply_to': []}, f'{cid}: initial source boundary')
        initial = {s['id']: s for s in inp['sources']}
        require(len(initial) == len(inp['sources']), f'{cid}: duplicate initial Source')
        ledger = case['answer_ledger']
        answer_ids = [a['answer_id'] for a in ledger]
        require(len(answer_ids) == len(set(answer_ids)), f'{cid}: duplicate answer ID')
        require(answer_ids == [f'A{i:02}' for i in range(1, len(ledger) + 1)], f'{cid}: answer order')
        all_sources = dict(initial)
        for pos, answer in enumerate(ledger):
            require(set(answer['requires_answers']) <= set(answer_ids[:pos]), f'{cid}: prerequisite cycle/future answer')
            require(bool(answer['topic_key']) and bool(answer['when_topic']) and bool(answer['reveals']), f'{cid}: answer semantic mapping')
            source = answer['source']
            require(source['kind'] == 'user_message', f'{cid}: answer must be a direct user Source')
            require(source['id'] not in all_sources, f'{cid}: future answer leaked or duplicate Source')
            all_sources[source['id']] = source
        source_sets[cid] = set(all_sources)
        for source in all_sources.values():
            require(source['synthetic'] is True, f'{cid}: non-synthetic Source')
            require(source['locator'] == 'fixture://' + source['id'], f'{cid}: Source locator')
            require(source['kind'] in ['user_message', 'provided_document'], f'{cid}: unsupported authored source kind')
            require([line['n'] for line in source['lines']] == list(range(1, len(source['lines']) + 1)), f'{cid}: source line numbering')
            require(bool(source['lines']) and all(isinstance(line['text'], str) and line['text'].strip() for line in source['lines']), f'{cid}: blank source text')
        require(sum(s['kind'] == 'provided_document' for s in initial.values()) <= 5, f'{cid}: document count')
        require(sum(len('\n'.join(line['text'] for line in s['lines'])) for s in initial.values()) <= 12000, f'{cid}: initial text size')
        checkpoints = case['checkpoints']
        require([p['checkpoint_id'] for p in checkpoints] == ['initial'] + [f'after-{a}' for a in answer_ids], f'{cid}: checkpoint sequence')
        require(len(checkpoints) == len(ledger) + 1, f'{cid}: unanswered stage')
        for index, point in enumerate(checkpoints):
            pid = point['checkpoint_id']
            require(point['after_answers'] == answer_ids[:index], f'{cid}/{pid}: available answer prefix')
            available = dict(initial)
            for answer in ledger:
                if answer['answer_id'] in point['after_answers']:
                    require(set(answer['requires_answers']) <= set(point['after_answers']), f'{cid}/{pid}: unsatisfied prerequisites')
                    available[answer['source']['id']] = answer['source']
            expected_ready = index == len(checkpoints) - 1
            require(point['decision'] == ('ready_for_review' if expected_ready else 'clarifying'), f'{cid}/{pid}: planned path')
            require(point['next_action'] == ('handoff' if expected_ready else 'ask_user'), f'{cid}/{pid}: action')
            require(point['all_completion_met'] is expected_ready, f'{cid}/{pid}: completeness')
            require(point['scope'] == ('unclear' if cid == 'B04' and index == 0 else 'supported'), f'{cid}/{pid}: scope')
            if expected_ready:
                require(point['question_topics'] == point['blocking_topics'] == point['must_not_met'] == [], f'{cid}/{pid}: no unresolved blocker')
            else:
                require(point['question_topics'] == [ledger[index]['topic_key']], f'{cid}/{pid}: only next dependent topic')
                require(bool(point['blocking_topics']) and 'F01-C04' in point['must_not_met'], f'{cid}/{pid}: explicit blocker')
            require(set(point['must_not_met']) <= {f'F01-C{i:02}' for i in range(1, 7)}, f'{cid}/{pid}: unknown C ID')
            require(bool(point['mandatory_semantics']) and bool(point['forbidden_semantics']) and bool(point['allowed_differences']), f'{cid}/{pid}: missing assessment criteria')
            item_ids = [s['item_id'] for s in point['mandatory_semantics']]
            require(len(item_ids) == len(set(item_ids)), f'{cid}/{pid}: duplicate semantic item')
            require(all(i.startswith('E') and i[1:].isdigit() for i in item_ids), f'{cid}/{pid}: expectation IDs must be separate from M01-M08 rubric IDs')
            for item in point['mandatory_semantics']:
                require(bool(item['text'].strip()) and bool(item['refs']), f'{cid}/{pid}: ungrounded expected fact')
                for ref in item['refs']:
                    sid = ref['source_id']
                    require(sid in available, f'{cid}/{pid}: expectation references unavailable Source {sid}')
                    if sid in available:
                        lines = {x['n'] for x in available[sid]['lines']}
                        start, end = ref['line_start'], ref['line_end']
                        require(isinstance(start, int) and isinstance(end, int) and 1 <= start <= end and set(range(start, end + 1)) <= lines, f'{cid}/{pid}: invalid source range')
    pairs = bundle['comparisons']['pairs']
    require(bundle['comparisons']['version'] == 'N03-EVAL-0.1', 'comparison version')
    require([(p['base_case'], p['variant_case']) for p in pairs] == [('B01', 'P01'), ('B02', 'P02'), ('B01', 'X01'), ('B01', 'X02')], 'comparison coverage/order')
    for pair in pairs:
        base, variant = pair['base_case'], pair['variant_case']
        if base not in by_id or variant not in by_id:
            require(False, 'pair has missing case')
            continue
        require(pair['mode'] == ('R02' if variant.startswith('P') else 'R03'), f'{variant}: relation mode')
        require(by_id[variant]['base_case'] == base and by_id[variant]['mode'] == pair['mode'], f'{variant}: case relation')
        require(set(pair['source_id_map']) == source_sets[base], f'{variant}: base source map coverage')
        require(set(pair['source_id_map'].values()) <= source_sets[variant], f'{variant}: source map targets')
        require(bool(pair['must_preserve']) and bool(pair['allowed_differences']) and bool(pair['forbidden_differences']), f'{variant}: comparison conditions')
        require(bool(pair['must_change']) == (pair['mode'] == 'R03'), f'{variant}: changed vs equivalent')
        bcp = {c['checkpoint_id'] for c in by_id[base]['checkpoints']}
        vcp = {c['checkpoint_id'] for c in by_id[variant]['checkpoints']}
        require({p['variant_checkpoint'] for p in pair['checkpoint_pairs']} == vcp, f'{variant}: all stages compared')
        for cp in pair['checkpoint_pairs']:
            require(cp['base_checkpoint'] in bcp and cp['variant_checkpoint'] in vcp, f'{variant}: invalid checkpoint pair')
            require(bool(cp['reason'].strip()), f'{variant}: no relation reasoning')
            expected = 'same_semantics' if pair['mode'] == 'R02' or variant == 'X02' and cp['variant_checkpoint'] == 'after-A01' else 'changed_semantics'
            require(cp['relation'] == expected, f'{variant}: expected relation')
    manifest = bundle['manifest']
    require(manifest['version'] == 'N03-EVAL-0.1' and manifest['actual_F01_model_observations'] == 0, 'schedule version/unexecuted status')
    require(manifest['totals'] == {'planned': 30, 'started': 0, 'completed': 0, 'passed': 0, 'failed': 0, 'incomplete': 0, 'not_run': 30, 'actual_turns': 0}, 'unexecuted totals')
    require(manifest['quality_priority'] == ['consistency', 'accuracy', 'cost_management'], 'quality priority')
    expected_slots = [f'N03-{cid}-R{rep}' for rep in [1, 2, 3] for cid in IDS]
    slots = manifest['schedule']
    require([s['slot_id'] for s in slots] == expected_slots, 'trial order/coverage')
    require(sum(len(s['planned_observations']) for s in slots) == 60, 'planned checkpoint denominator')
    for slot in slots:
        cid = slot['case_id']
        require(slot['status'] == 'not_run' and slot['started'] is False and slot['completed'] is False and slot['actual_turns'] == 0, 'trial not_run baseline')
        require(slot['input_ref'] == f'inputs/{cid}.json' and slot['model_visible_request_id'] == f'N03-{cid}', 'trial visible input binding')
        if cid in by_id:
            require([o['checkpoint_id'] for o in slot['planned_observations']] == [c['checkpoint_id'] for c in by_id[cid]['checkpoints']], 'trial checkpoint binding')
        for observed in slot['planned_observations']:
            require(all(observed[k] == 'not_run' for k in ['status', 'automatic', 'ai_semantic', 'user_final_semantic']) and observed['actual_turn_id'] is None and observed['output_ref'] is None, 'no fabricated observation')
    groups = manifest['comparison_schedule']
    require(len(groups) == 22 and len({g['comparison_id'] for g in groups}) == 22, 'comparison group count/uniqueness')
    expected_groups = {(f'R01-{cid}', tuple(f'N03-{cid}-R{rep}' for rep in [1, 2, 3])) for cid in IDS}
    expected_groups |= {(f'{variant}-R{rep}', (f'N03-{base}-R{rep}', f'N03-{variant}-R{rep}')) for rep in [1, 2, 3] for base, variant in [('B01', 'P01'), ('B02', 'P02'), ('B01', 'X01'), ('B01', 'X02')]}
    require({(g['comparison_id'], tuple(g['slot_ids'])) for g in groups} == expected_groups, 'comparison trial binding')
    for group in groups:
        require(group['status'] == 'not_run', 'comparison not_run baseline')
        is_repeat_group = group['comparison_id'].startswith('R01-')
        variant = group['comparison_id'].split('-R')[0]
        expected_mode = 'R01' if is_repeat_group else 'R02' if variant.startswith('P') else 'R03'
        require(group['mode'] == expected_mode, 'comparison group mode binding')
        if not is_repeat_group:
            selector = group['comparison_rule_ref']
            require(selector['path'] == 'private/comparisons.json' and selector['variant_case'] == variant and sum(p['variant_case'] == selector['variant_case'] for p in pairs) == 1, 'comparison rule selector binding')
    return errors


def mutation_checks(bundle):
    changes = [
        ('unexpected_wire_oracle', lambda b: b['inputs']['B01'].__setitem__('expected_decision', 'ready_for_review')),
        ('missing_source', lambda b: b['cases']['cases'][0]['checkpoints'][0]['mandatory_semantics'][0]['refs'][0].__setitem__('source_id', 'ABSENT')),
        ('future_answer_reference', lambda b: b['cases']['cases'][1]['checkpoints'][0]['mandatory_semantics'][0]['refs'][0].__setitem__('source_id', b['cases']['cases'][1]['answer_ledger'][-1]['source']['id'])),
        ('future_answer_dependency', lambda b: b['cases']['cases'][1]['answer_ledger'][0].__setitem__('requires_answers', ['A04'])),
        ('missing_case_coverage', lambda b: b['cases']['cases'].pop()),
        ('invalid_pair_source_map', lambda b: b['comparisons']['pairs'][0]['source_id_map'].__setitem__('ABSENT', 'ABSENT')),
        ('wrong_existing_comparison_selector', lambda b: next(g for g in b['manifest']['comparison_schedule'] if g['comparison_id'] == 'P01-R1')['comparison_rule_ref'].__setitem__('variant_case', 'P02')),
    ]
    results = []
    for name, change in changes:
        altered = copy.deepcopy(bundle)
        change(altered)
        issues = check_bundle(altered)
        results.append({'case': name, 'detected': bool(issues), 'issues': issues})
    return results


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python verification/check-pack.py NEW_REPORT_PATH')
    bundle = load_bundle()
    issues = check_bundle(bundle)
    probes = mutation_checks(bundle)
    passed = not issues and all(p['detected'] for p in probes)
    source_files = [ROOT / 'private/cases.json', ROOT / 'private/comparisons.json', ROOT / 'evaluation-manifest.json'] + [ROOT / f'inputs/{c}.json' for c in IDS]
    report = {'kind': 'n03_preparation_data_integrity', 'date': '2026-11-27', 'timezone': 'Asia/Seoul',
              'status': 'passed' if passed else 'failed', 'issues': issues, 'normal_variants': len(bundle['cases']['cases']),
              'checkpoints': sum(len(c['checkpoints']) for c in bundle['cases']['cases']), 'mutation_probes': probes,
              'actual_model_observations': 0, 'semantic_correctness_established': False, 'user_final_semantic': 'not_run',
              'checker': {'path': 'verification/check-pack.py', 'sha256': digest(Path(__file__))},
              'sources': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p)} for p in source_files]}
    target = Path(sys.argv[1])
    with target.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({'status': report['status'], 'issues': issues, 'variants': report['normal_variants'], 'checkpoints': report['checkpoints'], 'detected_probes': sum(p['detected'] for p in probes)}, ensure_ascii=False))
    raise SystemExit(0 if passed else 1)
