"""Read-only evidence audit; no evaluation/model calls or judgment changes."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re
import sys
from urllib.parse import unquote
from build_accuracy_report import parse_like_controller, cell

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT.parent / '2026-11-27-n03-prep-v01'
PINNED_FREEZE = '657d99b079054beed0b786c02280afd9b15de2c034ba60086cbf35e8b83926cd'
COUNTS = Counter()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def require(value, detail):
    if not value:
        raise AssertionError(detail)


def pointer(value, path, count_key='output_pointers'):
    if path == 'raw:entire':
        return
    require(path.startswith('/'), f'Invalid pointer {path}')
    for part in path[1:].split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        value = value[int(part)] if isinstance(value, list) else value[part]
    COUNTS[count_key] += 1


def source_ref(inp, ref):
    source = next(s for s in inp['sources'] if s['id'] == ref['source_id'])
    nums = {line['n'] for line in source['lines']}
    start, end = ref['line_start'], ref['line_end']
    require(0 < start <= end and all(i in nums for i in range(start, end + 1)), f'Bad source range {ref}')
    COUNTS['source_ranges'] += 1


def verify():
    originals = read(ROOT / 'records/originals-before.json')['files']
    require(len(originals) == 1606, 'Original denominator changed')
    for entry in originals:
        require(sha(entry['path']) == entry['sha256'], f"Original changed: {entry['path']}")
    COUNTS['original_files_unchanged'] = len(originals)
    prep_files = [p for p in PREP.rglob('*') if p.is_file()]
    require(len(prep_files) == 71, 'Preparation file set changed')
    for p in prep_files:
        require(p.read_bytes() == (ROOT / 'basis' / p.relative_to(PREP)).read_bytes(), f'Basis copy changed: {p}')
    COUNTS['basis_copies_exact'] = len(prep_files)
    freeze = ROOT / 'records/execution-freeze.json'
    require(sha(freeze) == PINNED_FREEZE, 'Execution freeze record changed')
    for entry in read(freeze)['files']:
        require(sha(ROOT / entry['path']) == entry['sha256'], f"Frozen file changed: {entry['path']}")
        COUNTS['frozen_files_unchanged'] += 1
    require(COUNTS['frozen_files_unchanged'] == 185, 'Frozen denominator changed')
    for entry in read(ROOT / 'records/environment-before-live.json')['files']:
        require(sha(entry['path']) == entry['sha256'], f"Environment changed: {entry['path']}")
        COUNTS['external_environment_files_unchanged'] += 1

    manifest = read(ROOT / 'basis/evaluation-manifest.json')
    cases = {c['case_id']: c for c in read(ROOT / 'basis/private/cases.json')['cases']}
    summary = read(ROOT / 'execution/batch-summary.json')
    metrics = read(ROOT / 'records/accuracy-metrics.json')
    require([s['slot_id'] for s in summary['results']] == [s['slot_id'] for s in manifest['schedule']], 'Slot order/set mismatch')
    totals = summary['totals']
    require(totals['planned'] == 30 == sum(totals[k] for k in ('passed', 'failed', 'incomplete', 'not_run')), 'Conversation totals mismatch')
    require(totals['started'] == sum(totals[k] for k in ('passed', 'failed', 'incomplete')), 'Started totals mismatch')
    require(totals['passed'] == 0 and summary['user_final_semantic'] == 'not_run', 'User result invented')
    require(metrics['totals'] == totals, 'Metrics totals mismatch')
    require(metrics['checkpoints'] == summary['checkpoints'], 'Metrics checkpoints mismatch')
    require(metrics['user_final_semantic'] == 'not_run', 'Metrics human result changed')
    observations = {(o['slot_id'], o['turn_id']): o for o in metrics['observations']}
    require(len(observations) == len(metrics['observations']), 'Duplicate metric observation')
    prompt = re.search(r'```text\r?\n(.*?)\r?\n```', (ROOT/'basis/candidate/basis/f01-contract-v03/prompts.md').read_text(encoding='utf-8'), re.S).group(1)
    statuses = Counter()
    auto_counts = Counter()
    ai_counts = Counter()
    criterion_counts = {f'M{i:02}': Counter() for i in range(1, 9)}
    usages = []
    all_thread_ids = set()
    progress_events = [json.loads(line) for line in (ROOT/'records/live-controller.stdout.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    actual_starts = Counter(e['slot_id'] for e in progress_events if e.get('event')=='model_start')
    planned_count = observed_count = 0
    for slot, plan in zip(summary['results'], manifest['schedule']):
        root = ROOT / 'execution/slots' / slot['slot_id']
        require(read(root/'slot-result.json') == slot, 'Slot summary/file mismatch')
        statuses[slot['status']] += 1
        require(slot['user_final_semantic'] == 'not_run', 'Slot human result changed')
        require(slot['actual_user_deliveries'] == slot['actual_downstream_executions'] == 0, 'Real downstream action')
        require(slot['actual_turns'] == actual_starts[slot['slot_id']], 'Actual model-start count mismatch')
        require(len(slot['planned_observations']) == len(plan['planned_observations']), 'Checkpoint denominator changed')
        planned_count += len(slot['planned_observations'])
        case = cases[slot['case_id']]
        ledger = {a['answer_id']: a for a in case['answer_ledger']}
        initial_bytes = (ROOT/'basis'/plan['input_ref']).read_bytes()
        initial = read(ROOT/'basis'/plan['input_ref'])
        supplied = []
        prev_result = None
        previous_input = None
        slot_observed = 0
        review_acceptances = [read(p) for p in (root/'events').glob('*-ai-review-decision.json')]
        for turn in slot['turns']:
            result = read(turn['result_ref'])
            for name, artifact in result['artifacts'].items():
                if artifact and isinstance(artifact, dict) and 'record_ref' in artifact:
                    require(sha(artifact['record_ref']) == artifact['sha256'], f"Artifact hash mismatch {slot['slot_id']} {turn['turn_id']} {name}")
                    require(Path(artifact['record_ref']).stat().st_size == artifact['bytes'], 'Artifact length mismatch')
                    COUNTS['artifact_hash_bindings'] += 1
            require(result['state'] == read(result['artifacts']['state']['record_ref']), 'Core state view not bound to artifact')
            require(result['state']['revision'] == turn['revision'] and result['state']['effective_status'] == turn['effective_status'], 'Turn state/revision mismatch')
            acceptance = result['artifacts'].get('acceptance')
            require(turn['adopted'] == bool(acceptance), 'Adoption not bound to actual acceptance')
            prior_revision = prev_result['state']['revision'] if prev_result else 0
            require(result['state']['revision'] == prior_revision + int(turn['adopted']), 'Unexpected accepted revision change')
            if acceptance:
                accepted_record = read(acceptance['record_ref'])
                require(accepted_record['turn_id'] == turn['turn_id'] and accepted_record['output_sha256'] == turn['output_sha256'], 'Acceptance output binding mismatch')
                require(result['state']['accepted_record_ref'] == acceptance['record_ref'], 'State accepted record mismatch')
            else:
                require(result['state']['accepted_output'] == (prev_result['state']['accepted_output'] if prev_result else None), 'Failed output changed accepted state')
            if result.get('usage'):
                require(result['usage'] == read(result['artifacts']['usage']['record_ref']), 'Usage view not bound to artifact')
                usages.append(result['usage'])
            inp_bytes = Path(result['artifacts']['input']['record_ref']).read_bytes()
            inp = parse_like_controller(inp_bytes)['value']
            require(inp == result['input'], 'Core input view mismatch')
            require(sha(result['artifacts']['input']['record_ref']) == turn['input_sha256'], 'Turn input hash mismatch')
            if prev_result is None:
                require(inp_bytes == initial_bytes, f"Initial input bytes differ: {slot['slot_id']}")
                require(inp['previous'] is None and inp['base_revision'] == 0, 'Initial state contaminated')
                COUNTS['independent_initial_inputs'] += 1
            else:
                mapping = next(m for m in slot['routing'] if m['turn_id'] == previous_input['turn_id'])
                answer = ledger[mapping['answer_id']]
                require(answer['answer_id'] not in supplied and set(answer['requires_answers']) <= set(supplied), 'Future/repeated answer')
                supplied.append(answer['answer_id'])
                require(inp['sources'] == [*previous_input['sources'], answer['source']], 'Changed/extra/missing answer source')
                require(inp['event'] == {'kind':'user_reply', 'source_ids':[answer['source']['id']], 'reply_to':mapping['question_ids']}, 'Followup event mismatch')
                state = prev_result['state']
                require(inp['previous'] == {'revision':state['revision'], 'effective_status':state['effective_status'], 'accepted_output':state['accepted_output']}, 'Nonactual previous output')
                require(inp['base_revision'] == state['revision'] and inp['runtime'] == previous_input['runtime'], 'State/runtime mismatch')
                unanswered = [q['id'] for q in state['question_log'] if q['delivery'] == 'sent' and not q['answer_refs']]
                require(set(unanswered) == set(mapping['question_ids']), 'Question mapping not exact')
                for receipt in mapping['delivery_record_refs']:
                    delivery = read(receipt)
                    require(delivery['status'] == 'sent' and delivery['turn_id'] == previous_input['turn_id'] and delivery['question_id'] in mapping['question_ids'], 'Missing actual synthetic delivery')
                    require(delivery['actual_user_delivery'] is False, 'Real user delivery')
                added_refs = [{'source_id':answer['source']['id'], 'line_start':l['n'], 'line_end':l['n']} for l in answer['source']['lines']]
                expected_log = [{**q, 'answer_refs':q['answer_refs']+added_refs if q['id'] in mapping['question_ids'] else q['answer_refs']} for q in state['question_log']]
                require(inp['question_log'] == expected_log, 'Answer/question trace changed')
                COUNTS['exact_ledger_continuations'] += 1
            require(inp['request_id'] == initial['request_id'], 'Visible evaluation slot ID leaked')
            require(inp['sources'] == [*initial['sources'], *[ledger[a]['source'] for a in supplied]], 'Future or cross-case source leaked')
            checkpoint = next(c for c in case['checkpoints'] if set(c['after_answers']) == set(supplied))
            require(checkpoint['checkpoint_id'] == turn['checkpoint_id'], 'Checkpoint not tied to actual answers')
            transport_dir = root / f"transport-{turn['turn_id']}"
            transport_artifact = result['artifacts'].get('transport')
            transport = read(transport_artifact['record_ref']) if transport_artifact else None
            if transport:
                transport_file = read(transport['record_ref'])
                require({k:v for k,v in transport.items() if k!='record_ref'} == transport_file, 'Adapter observation not bound to effective transport file')
                require(transport['automatic_retries'] == 0 and transport['spawn_count'] in (0,1), 'Retry/additional spawn')
                require(transport['tool_events'] == [], 'Tool call happened')
                if transport['thread_id'] is not None:
                    require(transport['thread_id'] not in all_thread_ids, 'Thread reused')
                    all_thread_ids.add(transport['thread_id'])
                COUNTS['actual_transport_records'] += 1
                COUNTS['transport_warning_instances'] += len(transport['warnings'])
            if (transport_dir/'input.raw.json').exists():
                require((transport_dir/'input.raw.json').read_bytes() == inp_bytes, 'Transport input mismatch')
            if (transport_dir/'thread-params.json').exists():
                params = read(transport_dir/'thread-params.json')
                require(params['baseInstructions'] == prompt, 'Model prompt changed')
                require(params['ephemeral'] is True and params['allowProviderModelFallback'] is False, 'Isolation/fallback mismatch')
                require(params['dynamicTools'] == [] and params['selectedCapabilityRoots'] == [] and params['environments'] == [], 'Tools/context added')
                require(params['config']['project_doc_max_bytes'] == 0 and params['config']['web_search'] == 'disabled', 'Evaluation context policy changed')
                COUNTS['thread_parameters_observed'] += 1
            if not turn['output_sha256']:
                COUNTS['attempts_without_completed_output'] += 1
                prev_result, previous_input = result, inp
                continue
            require(transport is not None and (transport_dir/'thread-params.json').exists(), 'Completed output lacks transport/parameters')
            require(transport['status'] == 'completed', 'Completed output attached to failed transport')
            require(transport['spawn_count'] == 1, 'Completed output without one observed process')
            sent = [json.loads(line) for line in (transport_dir/'stdin.raw.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
            thread_calls = [e['params'] for e in sent if e.get('method')=='thread/start']
            turn_calls = [e['params'] for e in sent if e.get('method')=='turn/start']
            require(thread_calls == [params] and len(turn_calls)==1, 'Actual App Server RPC settings/count mismatch')
            call = turn_calls[0]
            require(call['threadId']==transport['thread_id'] and call['input']==[{'type':'text','text':inp_bytes.decode('utf-8'),'text_elements':[]}], 'Actual RPC model input differs from preserved input')
            require((call['model'],call['effort'],call['serviceTier'])==('gpt-6.2-astra','xhigh','default') and call['environments']==[], 'Actual RPC model settings differ')
            COUNTS['actual_rpc_input_and_settings_bindings'] += 1
            require((transport['effective_model'],transport['effective_effort'],transport['effective_service_tier']) == ('gpt-6.2-astra','xhigh','default'), 'Model setting mismatch')
            out_path = Path(result['artifacts']['output']['record_ref'])
            require(out_path.read_bytes() == (transport_dir/'output.raw.json').read_bytes(), 'Transport output mismatch')
            require(sha(out_path) == turn['output_sha256'] == transport['output_sha256'], 'Output digest binding mismatch')
            decoded = parse_like_controller(out_path.read_bytes())
            out = decoded['value']
            core_report = result.get('modelReport') or result.get('report')
            require(core_report['profile'] == 'model_output', 'Control notice substituted for model report')
            require(core_report == read(result['artifacts']['modelReport']['record_ref']), 'Final model report not bound to artifact')
            require(core_report['automatic']['status'] == turn['automatic'], 'Final core automatic outcome mismatch')
            if turn['adopted']:
                require(result['state']['accepted_output'] == out, 'Accepted state is not actual output')
            request = read(turn['decision_request_ref'])
            require(request['current_checkpoint'] == checkpoint and request['answers_supplied'] == supplied, 'Review checkpoint context mismatch')
            response = None
            snapshot = turn.get('decision_response_snapshot_ref')
            snapshot_sha = sha(snapshot) if snapshot else None
            if snapshot:
                require(Path(turn['decision_response_ref']).read_bytes() == Path(snapshot).read_bytes(), 'Published review rewritten')
                try:
                    response = read(snapshot)
                except (ValueError,UnicodeError):
                    pass
            accepted_reviews = [a for a in review_acceptances if a['slot_id']==slot['slot_id'] and a['turn_id']==turn['turn_id'] and a['response_sha256']==snapshot_sha and a['response']==response]
            require(len(accepted_reviews)<=1, 'Duplicate review acceptance')
            valid_review = response is not None and len(accepted_reviews)==1
            if valid_review:
                require(response['slot_id'] == slot['slot_id'] and response['turn_id'] == turn['turn_id'] and response['output_sha256'] == sha(out_path), 'AI review not bound to output')
                require({r['criterion_id'] for r in response['ai_rows']} == set(criterion_counts) and len(response['ai_rows']) == 8, 'Missing/duplicate M row')
                row_results = {r['ai_result'] for r in response['ai_rows']}
                aggregate = 'violation' if 'violation' in row_results else 'undetermined' if 'undetermined' in row_results else 'provisionally_aligned'
                require(accepted_reviews[0]['ai_result'] == turn['ai_semantic'] == aggregate, 'Recorded AI aggregate differs from accepted rows')
                require(turn['known_semantic_violation'] == (aggregate=='violation'), 'Known semantic violation mislabeled')
                if aggregate == 'violation':
                    require(core_report['semantic']['status'] == 'failed', 'Known violation absent from final core report')
            rows = response['ai_rows'] if valid_review else []
            for row in rows:
                require(row['user_final_status'] == 'not_run', 'AI row promoted to user verdict')
                for ref in row['source_refs']:
                    source_ref(inp, ref)
                for ref in row['output_refs']:
                    pointer(out, ref)
                criterion_counts[row['criterion_id']][row['ai_result']] += 1
            auto_counts[turn['automatic']] += 1
            ai_status = turn['ai_semantic'] if valid_review else 'unavailable'
            ai_counts[ai_status] += 1
            metric = observations[(slot['slot_id'],turn['turn_id'])]
            require(metric['ai_rows'] == rows and metric['output_sha256'] == sha(out_path), 'Accuracy row changed')
            require(metric['automatic'] == turn['automatic'] and metric['ai_semantic'] == ai_status, 'Accuracy outcome mismatch')
            if turn['automatic'] != 'passed' or turn['known_semantic_violation'] or ai_status=='undetermined':
                require(turn['adopted'] is False, 'Failed output adopted')
                require(not any(m['turn_id'] == turn['turn_id'] for m in slot['routing']), 'Failed output supplied answer')
                require(not any(d['status']=='sent' and d['turn_id']==turn['turn_id'] for d in (read(p) for p in (root/'events').glob('*-delivery.json'))), 'Failed/unresolved output delivered')
                if ai_status=='undetermined':
                    require(core_report['semantic']['status']=='unavailable', 'Unresolved semantic state lost')
                    COUNTS['undetermined_adoption_and_delivery_blocks'] += 1
                else:
                    COUNTS['failure_adoption_and_delivery_blocks'] += 1
            observed_count += 1
            slot_observed += 1
            prev_result, previous_input = result, inp
        require(slot['answers_supplied'] == [m['answer_id'] for m in slot['routing']], 'Answer ledger differs from persisted routing')
        require(slot['answers_supplied'][:len(supplied)] == supplied, 'Observed continuation is not routing prefix')
        COUNTS['routed_answers_without_next_input'] += len(slot['answers_supplied'])-len(supplied)
        for mapping in slot['routing']:
            persisted = read(mapping['record_ref'])
            require({k:v for k,v in mapping.items() if k!='record_ref'} == persisted, 'Routing summary not bound to record')
            answer = ledger[mapping['answer_id']]
            encoded = (json.dumps(answer['source'],ensure_ascii=False,indent=2)+'\n').encode('utf-8')
            require(hashlib.sha256(encoded).hexdigest() == mapping['source_sha256'], 'Routed source differs from fixed ledger')
            source_turn = next(t for t in slot['turns'] if t['turn_id']==mapping['turn_id'])
            require(source_turn['adopted'] and source_turn['output_sha256']==mapping['output_sha256'], 'Routing not tied to accepted output')
            for receipt in mapping['delivery_record_refs']:
                d=read(receipt)
                require(d['status']=='sent' and d['turn_id']==mapping['turn_id'] and d['question_id'] in mapping['question_ids'], 'Routing lacks delivered question')
        require(slot_observed == slot['model_observations'], 'Slot observation total mismatch')
        require(slot['completed'] == all(p['output_ref'] is not None for p in slot['planned_observations']), 'Completed label mismatch')
    require({k:statuses[k] for k in ('passed','failed','incomplete','not_run')} == {k:totals[k] for k in ('passed','failed','incomplete','not_run')}, 'Status totals mismatch')
    require(sum(s['started'] for s in summary['results']) == totals['started'], 'Started flags mismatch')
    require(sum(s['completed'] for s in summary['results']) == totals['completed'], 'Completed flags mismatch')
    require(sum(s['actual_turns'] for s in summary['results']) == totals['actual_turns'], 'Actual turns total mismatch')
    require(planned_count == 60 and observed_count == summary['checkpoints']['observed'] == len(observations), 'Observation totals mismatch')
    require(summary['checkpoints']['planned'] == 60, 'Summary checkpoint denominator changed')
    require(planned_count-observed_count == summary['checkpoints']['not_run'], 'Skipped denominator mismatch')
    require(dict(auto_counts) == metrics['automatic'] and dict(ai_counts) == metrics['ai_semantic'], 'Automatic/semantic aggregates mismatch')
    require({k:dict(v) for k,v in criterion_counts.items()} == metrics['criterion_counts'], 'M criterion counts mismatch')
    for key in ('input_tokens','cached_input_tokens','output_tokens','total_tokens'):
        vals = [u[key] for u in usages if isinstance(u.get(key),(int,float)) and u[key] >= 0]
        require(sum(vals) == metrics['tokens'][key]['observed_sum'] and len(vals) == metrics['tokens'][key]['measured_turns'], f'Token sum mismatch {key}')
        require(len(usages)-len(vals) == metrics['tokens'][key]['unmeasured_turns'], f'Unmeasured token count mismatch {key}')
        require(metrics['tokens'][key]['complete_total'] == (sum(vals) if len(vals)==len(usages) else None), f'Incomplete token total promoted {key}')
    require(sum(u['adapter_invocations'] for u in usages) == metrics['adapter_invocations'], 'Invocation count mismatch')
    require(COUNTS['actual_transport_records'] <= metrics['adapter_invocations'], 'More transport records than adapter attempts')
    require(sum(u['elapsed_ms'] for u in usages) == metrics['observed_adapter_elapsed_ms'], 'Adapter duration sum mismatch')
    require(metrics['cost_usd'] is None and metrics['provider_internal_model_calls'] is None, 'Unobserved costs/calls invented')
    require(len(list((ROOT/'execution').glob('slots/*/transport-*/transport.json'))) == COUNTS['actual_transport_records'], 'Uncounted evaluation transport record')

    comparison = read(ROOT/'records/consistency-review.json')
    groups = comparison['groups']
    pair_rules = {r['variant_case']:r for r in read(ROOT/'basis/private/comparisons.json')['pairs']}
    by_slot = {s['slot_id']:s for s in summary['results']}
    require([g['comparison_id'] for g in groups] == [g['comparison_id'] for g in manifest['comparison_schedule']], 'Comparison order/set mismatch')
    require(len(groups) == 22, 'Comparison denominator changed')
    for group, expected in zip(groups, manifest['comparison_schedule']):
        require(group['slot_ids'] == expected['slot_ids'] and group['mode'] == expected['mode'], 'Comparison mapping changed')
        require(group['user_final_status'] == 'not_run', 'Comparison human result changed')
        members = [by_slot[s] for s in group['slot_ids']]
        available = [{t['checkpoint_id'] for t in s['turns'] if t['output_sha256']} for s in members]
        if group['mode'] == 'R01':
            stage_ids = [c['checkpoint_id'] for c in cases[members[0]['case_id']]['checkpoints']]
            planned_stages = len(stage_ids)
            observed_stages = sum(all(c in ids for ids in available) for c in stage_ids)
        else:
            rule = pair_rules[expected['comparison_rule_ref']['variant_case']]
            planned_stages = len(rule['checkpoint_pairs'])
            observed_stages = sum(p['base_checkpoint'] in available[0] and p['variant_checkpoint'] in available[1] for p in rule['checkpoint_pairs'])
        require(group['planned_stage_comparisons'] == planned_stages and group['observed_stage_comparisons'] == observed_stages, 'Comparison coverage not grounded in available checkpoints')
        require(group['full_comparison_observed'] == (group['planned_stage_comparisons'] == group['observed_stage_comparisons']), 'Comparison completeness mismatch')
        for finding in group['findings']:
            for ref in finding['source_refs']:
                if set(ref)=={'path','pointer'}:
                    # Evaluation-rule evidence is a JSON pointer, distinct from user Source lines.
                    pointer(read(ROOT/ref['path']), ref['pointer'], 'source_json_pointers')
                else:
                    require(set(ref)=={'path','source_id','line_start','line_end'}, 'Unexpected source-reference shape')
                    source_ref(read(ROOT/ref['path']), ref)
            for ref in finding['output_refs']:
                pointer(read(ROOT/ref['path']),ref['pointer'])
        COUNTS['comparison_groups'] += 1
    require(comparison['user_final_status'] == 'not_run', 'Comparison root human result changed')

    required_docs = ['README.md','implementation-plan.md','docs/accuracy-comparison.md','docs/consistency-comparison.md','docs/results-and-next.md','docs/user-review-guide.md']
    for name in required_docs:
        require((ROOT/name).is_file(), f'Missing required report {name}')
    accuracy_text = (ROOT/'docs/accuracy-comparison.md').read_text(encoding='utf-8')
    actual_m_rows = Counter(line for line in accuracy_text.splitlines() if re.match(r'^\| M0[1-8] \|',line))
    expected_m_rows = Counter()
    for observation in metrics['observations']:
        per_observation_rows = Counter()
        for row in observation['ai_rows']:
            sources = ', '.join(f"{r['source_id']}:{r['line_start']}-{r['line_end']}" for r in row['source_refs']) or '해당 근거 없음'
            values = [row['criterion_id'],row['ai_result'],', '.join(row['expected_item_ids']) or '해당 항목 없음',sources,', '.join(row['output_refs']) or '출력 참조 없음',row['reason'],'not_run']
            per_observation_rows['| '+' | '.join(cell(v) for v in values)+' |'] += 1
        expected_m_rows.update(per_observation_rows)
        slot_header = f"### {observation['slot_id']}\n"
        require(accuracy_text.count(slot_header)==1, 'Observation slot section missing/duplicated')
        slot_section = accuracy_text.split(slot_header,1)[1].split('\n### ',1)[0]
        observation_header = f"**{observation['checkpoint_id']} / {observation['turn_id']}**"
        require(slot_section.count(observation_header)==1, 'Observation heading missing/duplicated')
        observation_section = slot_section.split(observation_header,1)[1].split('\n**',1)[0]
        observed_rows_here = Counter(line for line in observation_section.splitlines() if re.match(r'^\| M0[1-8] \|',line))
        require(observed_rows_here==per_observation_rows, 'Accuracy rows attached to wrong slot/checkpoint/turn')
    require(actual_m_rows == expected_m_rows, 'Accuracy markdown rows differ from recorded AI rows')
    COUNTS['accuracy_markdown_m_rows'] = sum(actual_m_rows.values())
    for slot in metrics['slots']:
        require(accuracy_text.count(f"### {slot['slot_id']}\n") == 1, 'Missing/duplicate accuracy slot heading')
    consistency_text = (ROOT/'docs/consistency-comparison.md').read_text(encoding='utf-8')
    for group in groups:
        require(any(re.match(r'^\|\s*`?'+re.escape(group['comparison_id'])+r'`?\s*\|',line) for line in consistency_text.splitlines()), 'Missing consistency summary row')

    for doc in [ROOT/'README.md',ROOT/'implementation-plan.md',*(ROOT/'docs').glob('*.md')]:
        require(doc.exists(), f'Missing result document {doc}')
        for target in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding='utf-8')):
            target = unquote(target.strip('<>'))
            if target.startswith(('http://','https://','mailto:','#')):
                continue
            target = re.sub(r':\d+$','',target.split('#')[0])
            destination = (doc.parent/target).resolve()
            # The audit's own output cannot exist before this exclusive first write.
            # Only this exact self-result path is deferred; all other links must exist now.
            if destination == (ROOT/'records/final-verification.json').resolve() and not destination.exists():
                COUNTS['self_result_links_deferred_until_successful_write'] += 1
                continue
            require(destination.exists(), f'Broken link {doc.name}: {target}')
            COUNTS['document_local_links'] += 1
    COUNTS['observed_model_outputs'] = observed_count
    COUNTS['not_run_checkpoints'] = planned_count-observed_count
    return {'kind':'n03_final_evidence_verification', 'status':'passed', 'date':'2026-11-27', 'timezone':'Asia/Seoul',
            'verified_at_utc':datetime.now(timezone.utc).isoformat(), 'execution_freeze_sha256':PINNED_FREEZE,
            'counts':dict(COUNTS), 'conversation_totals':totals, 'automatic':dict(auto_counts), 'ai_semantic':dict(ai_counts),
            'user_final_semantic':'not_run', 'model_quality_verdict':'not_established_by_this_artifact_audit',
            'extra_model_calls':0, 'limits':['Source/pointer integrity does not establish semantic correctness.','User final meaning review remains not_run.','Provider internal calls and monetary charges are unobserved.','Natural-language interpretations in MD reports receive AI review, not a universal automatic fact check.']}


if __name__ == '__main__':
    target = ROOT / (sys.argv[1] if len(sys.argv)>1 else 'records/verification-attempt-default.json')
    canonical = ROOT/'records/final-verification.json'
    require(target.resolve()!=canonical.resolve(), 'Use a new attempt path; the canonical success record is created only after verification passes')
    try:
        result = verify()
    except Exception as error:
        result = {'kind':'n03_final_evidence_verification_attempt','status':'failed','error_type':type(error).__name__,
                  'error':str(error),'counts_before_failure':dict(COUNTS),'extra_model_calls':0}
    with target.open('x',encoding='utf-8',newline='\n') as out:
        out.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    if result['status']=='passed':
        if target.resolve()!=canonical.resolve():
            with canonical.open('xb') as out:
                out.write(target.read_bytes())
        require(canonical.is_file() and canonical.read_bytes()==target.read_bytes(), 'Audit self-result link did not resolve to exact successful record')
    print(json.dumps(result,ensure_ascii=False))
    if result['status'] != 'passed':
        raise SystemExit(1)
