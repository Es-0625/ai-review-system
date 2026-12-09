"""Independent spec probes; reads one service tree, writes only this review dir."""
from pathlib import Path
import argparse
import json
import sys

OUT = Path(__file__).resolve().parent


def cases():
    rows = []

    def add(name, query, body, states=None, targets=None, ambiguous=None):
        row = dict(name=name, query=query, body=body)
        if states is not None:
            row['expected_states'] = states
        if targets is not None:
            row['expected_targets'] = targets
        if ambiguous is not None:
            row['expected_ambiguous'] = ambiguous
        rows.append(row)

    for target in ('가정통신문', '가상계좌', '미확인 차량', '수량 추정 시스템'):
        add('ordinary_name_' + target, target + ' 점검 완료 여부',
            target + ' 점검을 마쳤다고 보고했다.', ['done'])
    for prefix in ('만약 ', '가정상 ', '확인되지 않은 주장에 따르면 ', '아마 '):
        add('unsettled_prefix_' + prefix, '푸른 표찰 배포 완료 여부',
            prefix + '푸른 표찰 배포를 마쳤다고 담당자가 보고했다.', ['uncertain'])
    for actor in ('현장 담당자', '가상의 담당자', '존재하지 않는 담당자', '상상 속 담당자'):
        expected = 'done' if actor == '현장 담당자' else 'uncertain'
        add('direct_actor_' + actor, '푸른 표찰 배포 완료 여부',
            '푸른 표찰 배포를 마쳤다고 ' + actor + '가 보고했다.', [expected])
        add('heading_actor_' + actor, '푸른 표찰 배포 완료 여부',
            '푸른 표찰 배포\n마쳤다고 ' + actor + '가 보고했다.', [expected])
        add('alias_actor_' + actor, '푸른 표찰 배포 완료 여부',
            '푸른 표찰 배포를 소라라고 부른다. 소라를 마쳤다고 ' + actor + '가 보고했다.',
            [expected])
        add('adjacent_actor_' + actor, '푸른 표찰 배포 완료 여부',
            '푸른 표찰 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 ' + actor + '가 보고했다.',
            [expected])
        add('continuation_actor_' + actor, '푸른 표찰 배포 완료 여부',
            '푸른 표찰 배포는 승인됐지만 마쳤다고 ' + actor + '가 보고했다.', [expected])

    add('name_heading_control', '가정통신문 배포 완료 여부',
        '가정통신문 배포\n마쳤다고 보고했다.', ['done'])
    add('name_alias_regression', '소라 완료 여부',
        '가정통신문 배포를 소라라고 부른다. 가정통신문 배포를 마쳤다고 보고했다.', ['done'])
    add('name_adjacent_control', '가정통신문 배포 완료 여부',
        '가정통신문 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 담당자가 보고했다.', ['done'])
    add('name_donor_regression', '가정통신문 배포 완료 여부',
        '가정통신문 배포를 마쳤다고 보고했다. 앞 세 묶음 배포를 완료했다.', ['done', 'done'])
    add('receipt_positive', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다는 현장 담당자의 보고가 접수됐다.', ['done'])
    add('receipt_denied', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다는 현장 담당자의 보고가 접수되지 않았다.', ['uncertain'])
    add('receipt_hypothetical_actor', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다는 상상 속 담당자의 보고가 접수됐다.', ['uncertain'])
    add('comma_denial', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다고 담당자가 보고했다, 사실로 확인되지 않았다.', ['uncertain'])
    add('hypothesis_tail', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다고 담당자가 보고했다고 가정하자.', ['uncertain'])
    add('future_report', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다고 담당자가 보고할 예정이다.', ['uncertain'])
    add('case_and_quotes', 'BLUE 표찰 배포 완료 여부',
        'BLUE 표찰 배포를 마쳤다고 담당자가 보고했다.”', ['done'])

    body = '푸른 보관함 이관은 승인됐다. 달빛 목록 편성은 승인되지 않았다.'
    add('independent_requests',
        '푸른 보관함 이관의 승인 여부를 확인해줘, 달빛 목록 편성의 승인 여부도 확인해줘.',
        body, [], [], True)
    add('independent_requests_context_prefix_bypass',
        '푸른 보관함 이관의 승인 여부를 확인해줘, 그리고 보고를 받은 뒤 달빛 목록 편성의 승인 여부를 확인해줘.',
        body, [], [], True)
    add('independent_requests_quoted_topic',
        '"푸른 보관함 이관"의 승인 여부를 확인해줘, "달빛 목록 편성"의 승인 여부도 확인해줘.',
        body, [], [], True)
    add('independent_requests_quoted_inquiry',
        '"푸른 보관함 이관의 승인 여부"를 확인해줘, "달빛 목록 편성의 승인 여부"도 확인해줘.',
        body, [], [], True)
    add('reference_object_direct', '푸른 보관함 이관 승인 여부',
        '푸른 보관함 이관을 참고한 달빛 목록 편성은 승인됐다.', [])
    add('reference_subject_positive', '푸른 보관함 이관 승인 여부',
        '달빛 목록 편성을 참고한 푸른 보관함 이관은 승인됐다.', ['approved'])
    add('reference_conjunction_object', '푸른 보관함 이관 승인 여부',
        '달빛 목록 편성은 푸른 보관함 이관을 참고하여 승인됐다.', [])
    add('reference_conjunction_subject', '푸른 보관함 이관 승인 여부',
        '푸른 보관함 이관은 달빛 목록 편성을 참고하여 승인됐다.', ['approved'])
    add('reference_then_continuation', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 참고한 달빛 표찰 배포는 승인됐지만 마쳤다고 담당자가 보고했다.', [])
    add('reference_alias_rejected', '소라 배포 완료 여부',
        '푸른 표찰 배포를 소라라고 부른다. 푸른 표찰 배포를 참고한 달빛 표찰 배포를 마쳤다고 담당자가 보고했다.', [])
    add('reference_carry_rejected', '푸른 표찰 배포 완료 여부',
        '푸른 표찰 배포를 참고한 달빛 표찰 배포는 열 묶음을 다룬다. 앞 세 묶음 배포를 마쳤다고 담당자가 보고했다.', [])
    add('unknown_alias_not_invented', '소라 배포 완료 여부',
        '푸른 표찰 배포를 마쳤다고 담당자가 보고했다.', [])
    add('partial_report_whole_query', '푸른 표찰 열 묶음 전체 배포를 완료한 자료',
        '푸른 표찰 열 묶음 중 앞 세 묶음 배포를 마쳤다고 담당자가 보고했다.', ['done'])
    rows[-1]['expected_fit'] = ['unknown']
    rows[-1]['expected_extent'] = ['part']
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('service_root', type=Path)
    parser.add_argument('output_name')
    args = parser.parse_args()
    path = OUT / args.output_name
    assert path.parent == OUT and not path.exists()
    sys.path.insert(0, str(args.service_root.resolve()))
    from doc_service.search_intent import query_constraints, target_evidence
    rows = []
    for case in cases():
        requirements = query_constraints(case['query'])
        evidence = target_evidence(requirements, case['body'])
        observations = evidence['observations']
        actual = {
            'states': [item['observed_state'] for item in observations],
            'targets': requirements['target_terms'],
            'ambiguous': requirements.get('focus_ambiguous', False),
            'fit': [item['fit']['status'] for item in observations],
            'extent': [item['claim_scope']['extent'] for item in observations],
        }
        failures = {key: {'expected': value, 'actual': actual[key[9:]]}
                    for key, value in case.items()
                    if key.startswith('expected_') and actual[key[9:]] != value}
        rows.append({**case, 'requirements': requirements, 'evidence': evidence,
                     'actual': actual, 'passed': not failures, 'failures': failures})
    result = {'service_root': str(args.service_root.resolve()), 'count': len(rows),
              'passed': sum(row['passed'] for row in rows), 'rows': rows}
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(json.dumps({key: result[key] for key in ('service_root', 'count', 'passed')}, ensure_ascii=False))
    for row in rows:
        if not row['passed']:
            print(json.dumps({'name': row['name'], 'failures': row['failures']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
