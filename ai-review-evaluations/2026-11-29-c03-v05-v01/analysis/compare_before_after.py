"""Compare preserved v04 observations with new v05 observations; no model calls or repairs."""
from pathlib import Path
import hashlib
import json
import sys
from collect_results import extract_output

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT.parent / '2026-11-28-c03-a-v01'
BAD_IDS = [f'DEV-C03-{case}-R{rep}-T001' for case, rep in [('D01', 1), ('D01', 2), ('D02', 1), ('D02', 2), ('D02', 3), ('D03', 1), ('D03', 2)]]
NORMAL_CASES = ['D04', 'D07', 'D06', 'D08', 'D09', 'D10', 'D11', 'D12']
SCOPE_NORMAL = set(NORMAL_CASES)


def read(root, rel):
    return json.loads((root / rel).read_text(encoding='utf-8'))


def load(root, rid):
    directory = root / 'execution' / rid
    if not (directory / 'result.json').is_file():
        return {'observed': False, 'automatic': 'not_run', 'expectation': 'not_run', 'c03': None, 'c04': None, 'decision': None, 'questions': None}
    result = read(directory, 'result.json')
    raw = (directory / 'output.raw.json').read_bytes() if (directory / 'output.raw.json').is_file() else None
    try:
        out = json.loads(raw) if raw is not None else None
    except (ValueError, UnicodeError):
        out = None
    fields = extract_output(out)
    summary = out.get('summary') if isinstance(out, dict) else None
    criteria = summary.get('done_criteria') if isinstance(summary, dict) else None
    return {
        'observed': raw is not None, 'automatic': result['automatic_status'], 'expectation': result['expectation_status'],
        'c03': fields['completion'].get('F01-C03'), 'c04': fields['completion'].get('F01-C04'),
        'decision': fields['decision'],
        'questions': len(fields['questions']) if fields['questions'] is not None else None,
        'done_criteria_count': len(criteria) if isinstance(criteria, list) else None,
        'output_sha256': hashlib.sha256(raw).hexdigest() if raw is not None else None,
        'input_sha256': hashlib.sha256((directory / 'input.raw.json').read_bytes()).hexdigest(),
        'raw_ref': str(directory / 'output.raw.json'),
        'new_semantic_assessment': 'not_performed_by_this_script'
    }


def main():
    destinations = ['analysis/before-after.json', 'docs/before-after.md']
    if any((ROOT / p).exists() for p in destinations):
        raise FileExistsError('Refusing to overwrite comparison records')
    plan = read(ROOT, 'data/replay-plan.json')
    old_plan = read(PRIOR, 'data/replay-plan.json')
    if plan['schedule'] != old_plan['schedule']:
        raise ValueError('Comparison requires identical input/private bindings')
    rows = []
    for slot in plan['schedule']:
        rid = slot['replay_id']
        old, new = load(PRIOR, rid), load(ROOT, rid)
        if new['observed'] and old['input_sha256'] != new['input_sha256']:
            raise ValueError('Different input bytes: ' + rid)
        checkpoint = read(ROOT, slot['private_ref'])['checkpoint']
        if (ROOT / slot['private_ref']).read_bytes() != (PRIOR / slot['private_ref']).read_bytes():
            raise ValueError('Changed private expectation: ' + rid)
        expected = checkpoint['completion_results']['F01-C03']
        rows.append({'replay_id': rid, 'case_id': slot['case_id'], 'repetition': slot['repetition'], 'expected_c03': expected, 'prior': old, 'current': new, 'previously_confirmed_error': rid in BAD_IDS, 'previously_confirmed_normal_representative': slot['repetition'] == 1 and slot['case_id'][-3:] in SCOPE_NORMAL})
    old_metrics, new_metrics = read(PRIOR, 'analysis/metrics.json'), read(ROOT, 'analysis/metrics.json')
    bad_rows = [row for row in rows if row['previously_confirmed_error']]
    vague_rows = [row for row in rows if row['case_id'] in ['C03-D01', 'C03-D02', 'C03-D03']]
    boundary_rows = [row for row in rows if row['case_id'][-3:] in SCOPE_NORMAL]
    normal_reps = [row for row in rows if row['previously_confirmed_normal_representative']]
    def expected_count(values):
        return sum(row['current']['expectation'] == 'passed' for row in values)
    report = {
        'date': '2026-11-29', 'timezone': 'Asia/Seoul', 'kind': 'c03_v04_v05_preserved_observation_comparison',
        'prior_root': str(PRIOR), 'current_root': str(ROOT), 'rows': rows,
        'known_error_corresponding_slots': {'denominator': len(bad_rows), 'new_expectation_passed': expected_count(bad_rows), 'new_c03_met_recurrences': sum(r['current']['c03'] == 'met' for r in bad_rows)},
        'all_vague_goal_slots': {'denominator': len(vague_rows), 'new_expectation_passed': expected_count(vague_rows), 'new_c03_not_met': sum(r['current']['c03'] == 'not_met' for r in vague_rows), 'new_empty_done_criteria': sum(r['current'].get('done_criteria_count') == 0 for r in vague_rows)},
        'normal_representative_slots': {'denominator': len(normal_reps), 'new_expectation_passed': expected_count(normal_reps), 'state_and_question_presence_matches_prior': sum(all(r['current'][key] == r['prior'][key] for key in ['c03', 'c04', 'decision']) and (r['current']['questions'] == 0) == (r['prior']['questions'] == 0) for r in normal_reps)},
        'all_normal_boundary_slots': {'denominator': len(boundary_rows), 'new_expectation_passed': expected_count(boundary_rows)},
        'before_after_counts': {},
        'scope_note': 'Same known development inputs, new first outputs. Matching status fields and question presence do not establish full semantic correctness or automatically transfer earlier user approvals.'
    }
    for label, metrics in [('before', old_metrics), ('after', new_metrics)]:
        report['before_after_counts'][label] = {
            'automatic_passed': metrics['automatic_verified']['passed'],
            'fixed_field_matched': metrics['fixed_field_accuracy']['matched'],
            'primary_consistent_cases': metrics['primary_consistency']['consistent_cases'],
            'consistent_and_correct_cases': metrics['primary_consistency']['development_unit_consistent_cases'],
            'full_vector_consistent_cases': metrics['full_state_variation']['consistent_cases']
        }
    before, after = report['before_after_counts']['before'], report['before_after_counts']['after']
    lines = ['# C03 보완 전후와 오류·정상 경계 비교', '', '2026-11-29 · Asia/Seoul. 같은 개발 자료의 새 최초 출력 비교다. 이전 출력과 사용자 확인 기록을 수정하지 않았다. 상태 일치는 의미 정답이나 사용자 승인을 대신하지 않는다.', '', '| 지표 | 이전 v04 | 현재 v05 |', '|---|---:|---:|']
    for key, title, denominator in [('automatic_passed', '자동 검사 통과', 36), ('fixed_field_matched', '정확 기대 필드 일치', 36), ('primary_consistent_cases', '지정 상태 3회 일치', 12), ('consistent_and_correct_cases', '일관성과 기대 일치 동시 충족', 12), ('full_vector_consistent_cases', 'C01–C06 포함 전체 벡터 3회 일치', 12)]:
        lines.append(f'| {title} | {before[key]}/{denominator} | {after[key]}/{denominator} |')
    lines += ['', '## 1. 이전에 확인한 오류 7개의 해당 반복', '', '| 출력 | 이전 C03 | 새 C03 | 새 자동 / 기대 |', '|---|---|---|---|']
    for row in bad_rows:
        rid, new = row['replay_id'], row['current']
        lines.append(f'| [{rid}](review-packets/{rid}.md) | {row["prior"]["c03"]} | {new["c03"]} | {new["automatic"]} / {new["expectation"]} |')
    v = report['all_vague_goal_slots']
    lines += ['', f'D01–D03의 전체 새 9개에서도 C03=not_met {v["new_c03_not_met"]}/9, done_criteria=[] {v["new_empty_done_criteria"]}/9, 정확 기대 일치 {v["new_expectation_passed"]}/9다. 이는 고정 상태·배열 관측이며 실제 요약·이유·질문의 적절성은 [의미 대조표](semantic-comparison.md)에서 따로 확인한다.', '', '## 2. 정상 대표 8개와 같은 8종 전체 반복', '', '| 사례 | 이전 R1 C03/C04 | 새 R1·R2·R3 C03/C04 | 새 질문 수 R1·R2·R3 | 기대 일치 |', '|---|---|---|---|---:|']
    for short in NORMAL_CASES:
        values = [r for r in rows if r['case_id'] == 'C03-' + short]
        prior = values[0]['prior']
        states = ', '.join(f'{r["current"]["c03"]}/{r["current"]["c04"]}' for r in values)
        questions = ', '.join(str(r['current']['questions']) for r in values)
        lines.append(f'| {short} | {prior["c03"]}/{prior["c04"]} | {states} | {questions} | {expected_count(values)}/3 |')
    lines += ['', '질문 수는 관측값이며 고정 정답이 아니다. 질문이 없는 경우에는 생략의 타당성을 의미 대조에서 판단한다. 기존 정상 대표에 대한 사용자 확인은 R1의 지정 항목에 한정되며, 새 24개 출력에 자동 승계하지 않는다. D05의 나머지 3개도 전체 36개 결과에 포함한다.', '', '## 3. 비교의 한계', '', '- 입력·기대 bytes와 모델/노력/서비스 설정·실행 파일은 유지했다. 대상 프롬프트·공통 규칙·V06·의미 지침은 승인된 v05 적용본으로 바뀌었다. 각 보완 요소의 기여를 따로 분리한 실험은 아니며, 모델 내부 실행까지 같다는 뜻도 아니다.', '- 기존 입력을 알고 보완한 개발 비교다. 독립 업무·표현으로의 일반화는 별도 H 평가가 필요하다.', '- 자동 통과, 기대 상태 일치, AI 의미 대조, 사용자 최종 확인을 구분한다.', '- 미실행·실패·unavailable은 전체 분모에 남긴다. 원출력 수리나 성공할 때까지 재호출은 하지 않는다.', '', '[전체 판단·정확성 대조표](judgment-comparison.md) · [원자료와 기계 집계](../analysis/before-after.json) · [결과와 남은 작업](results-and-next.md)', '']
    with (ROOT / destinations[0]).open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    with (ROOT / destinations[1]).open('x', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines))
    print(json.dumps({key: report[key] for key in ['known_error_corresponding_slots', 'all_vague_goal_slots', 'normal_representative_slots', 'all_normal_boundary_slots', 'before_after_counts']}, ensure_ascii=False))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
