"""Bind the final Korean interpretation to the observed, immutable run."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def main():
    notes = read(ROOT / 'reports/development-report-notes.json')
    audit = read(ROOT / 'reports/post-run-audit-01.json')
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    cohort = read(ROOT / notes['cohort_path'])
    qa = read(ROOT / 'holdout/authoring/qa-adjudication.json')
    assert audit['passed'] and audit['checks'] == 21594
    assert [summary['arms'][a]['hit1_correct'] for a in ('body', 'metadata', 'improved')] == [37, 46, 48]
    assert [summary['arms'][a]['hit3_correct'] for a in ('body', 'metadata', 'improved')] == [52, 56, 57]
    assert all(summary['arms'][a]['false_positive'] == 12 for a in ('body', 'metadata', 'improved'))
    assert cohort['counts']['permission_state_verified'] == 2 and cohort['counts']['pending_recalled'] == 0
    assert cohort['counts']['pending_no_definite_approval_or_refusal']
    assert audit['development']['state_reference_recall']['recalled_claims'] == 3
    assert audit['development']['state_reference_recall']['reference_claims'] == 42
    assert audit['holdout']['state_reference_recall']['recalled_claims'] == 0
    assert audit['holdout']['state_reference_recall']['reference_claims'] == 36
    assert len(qa['raw_to_reviewed']) == 16
    assert (ROOT / 'reports/post-evaluation-semantic-review.md').is_file()
    assert read(ROOT / 'reports/code-final-review.json')['passed']
    notes['development'] += ' 같은 AO/AP 자료의 전체 정답 상태 근거 회수는 직전1/42에서 이번3/42로 늘었다. 별도로 작성한 AQ/AR의0/36과 분모·원문이 달라 이를 같은 자료의 회귀율로 비교하지 않는다.'
    notes['qa'] += ' 보정16개는 실제 대상 인용7개, 대상 설명7개, 정답 사유2개다. 허용 정답 집합·질문 본문·상태 형식은 이 보정으로 바뀌지 않았다.'
    notes['fresh_cases'] = (
        '기존 메타데이터 대비 첫 정답을 얻은 질문은4개, 잃은 질문은2개로 순증2개(3.33%포인트)다. '
        'AR002·AR027·AR053의 개선은 최고점 동점(각6·3·2문서)이며, AR005만 단독1위다. '
        '그 AR005도 구매일8월26일 대신 사용자가 배제한9월 장부를 시간 조건으로 읽었다. '
        'AR012는1→5위, AR042는1→2위(정답이 최고점 동점에는 남음), AR058은4→5위가 됐다. '
        '따라서 이 자료에서 문서 반환 순위의 추가 효용은 관찰됐지만, 질문 의미와 시간 조건을 정확히 읽었다는 증거로 보지 않는다.\n\n'
        '새 자료에서 승인 근거0/16, 완료 근거0/20, 합계0/36을 사용했다. '
        '이 중25쌍은 질문에서 상태 종류를 인식하지 못했고, 형식·종류가 맞은11쌍도10쌍 미관측·1쌍 결합 제외였다. '
        '질문 형식 일치는 승인 조건6/10·승인 문의3/7·완료 조건4/11·완료 문의1/6이다. '
        '업무 초점 진단35건은 일치15·미해결19·다른 대상1, 완료 요청 범위는5/17 일치·12/17 불일치다. '
        'AR055의 정답 AQ016은 모든 방식의 반환 목록에서 빠졌다. 개선 방식의 후보 설명12개 안에는 들어 있지만 점수0이었다. '
        '정답 있음60개 중 반환 목록에 정답이 있었던 것은 세 방식 모두59개였으며, 정답 없음12개에는 모두 결과를 반환했다.\n\n'
        '실제 사용 인용2개가 업무 식별자·승인 극성과 일치한 것과 엄격한 정답 상태 근거0/36은 다른 모집단이다. '
        'AR009는 배수판 높이 변경 서명·허가를 묻는 무정답 질문인데 같은 업무의 뒷문 임시 설치 승인을 사용해 조건 지지를 표시했다. '
        '업무 식별자 일치만으로 같은 작업의 승인이라고 판단할 수 없는 실제 오탐이다. '
        'AR066은 허용 정답 문서의 제작 승인일 인용을 사용했지만 날짜 질문이어서 상태 질문36쌍의 분모 밖이다. '
        'AR052는 승인 문의 형식은 맞혔어도 배경의 정산을 행위로 골라 제작 결재 근거를 제외했다. '
        'AR033은 남은 두 장의 위치를 ‘남은’으로 읽어 다른 구역의 완료와 해당 구역의 미완료를 모두 놓쳤다. '
        'AR071은 정답1위·승인 형식·업무 초점이 맞았지만 관장의 명시적 결재 인용을 사용하지 못했다.'
    )
    notes['tests'] = (
        '후보01~04의 실제 전체 시험은 각각867/867·869/869·870/870·871/871이고, 각 후보의 서비스 시험은61/61이었다. '
        '그럼에도 독립 명세 검토에서는 승인 문장 밖의 동명 업무, 조사 도/만, 허구·예시 수식어 경계를 발견했다. '
        '후보01·02·03의 보호 코드와 추가 의존성84개씩을 별도 복사하고 실패 보고·RED/GREEN 원출력을 보존했다. '
        '세 번째 검토에서 이미 탐색했던 여섯 표현이 앞선 보고에서 누락됐음이 확인돼 이를 공개하고 한 번에 보완했다. '
        '이전 실패 보고를 탐색 전체 기록으로 취급하지 않는다. 최종 명세 대조43/43과 별도 품질 통제22/22는 통과했다. '
        '품질 검토의 초기 탐색 기대 불일치11개와 추가적인 보수적 누락도 그대로 남겼다. '
        '그중 기존 질문 처리에서의 모임 대상 축약, 지원하지 않는 관형어, 오늘을 이름 일부로 읽는 한계를 통제 사례와 분리했다. '
        '서비스 로그의 시간 초과·파싱 실패 표시는 의도된 실패 처리 대조이며 서비스61개 시험의 최종 통과 여부와 구분한다.'
    )
    notes['remaining'] = (
        '1. **같은 업무 안의 다른 작업 승인을 막는 검사**가 필요하다. AR009의 배수판 높이 변경과 뒷문 임시 설치는 업무 식별자가 같아도 별개다. '
        '공식 업무·극성 감사 통과와 실제 질문의 행위·조건 충족 검사를 분리하고 이 실제 오탐을 다음 대조로 남긴다.\n'
        '2. **다음의 가장 작은 본문 회수 후보는 AR071/AQ008/EX010 한 쌍**이다. '
        '“유족 확인용 인쇄에는 관장이 결재를 내주셨습니다”에서 대상 행위·결정권자·높임형 결재를 각각 재현할 수 있다. '
        '같은 문서의 다른 업무 승인, 같은 업무의 다른 작업, 결재 검토 중·거절을 대조한다. '
        'AR043·AR049의 불허와 AR056의 기존 허가 취소는 사건 종류를 구분해 별도로 다룬다.\n'
        '3. 상태 종류가 없는25쌍, AR052의 배경 정산 오인, AR033의 구역·수량 결합, AR005의 제외된 날짜 조건, '
        'AR055의 짧은 질문과 점수0 반환 누락, 동점 순서와 무정답 오탐12/12는 남은 과제다. '
        '현재 자료를 차기 개발용으로 사용한다면 다음 평가는 다시 분리된 새 자료로 수행해야 한다. 이번 결과를 본 뒤 추가 수정을 하지 않았다.\n'
        '4. ' + notes['scope_limit'] + ' 품질 검토에서 발견한 오늘·관형어에 따른 보수적 누락과 짧은 이름 검사 시 원문 재탐색 비용도 남았다. '
        '성능·실제 사용자 작업 시간은 측정하지 않았다. 검토 과정에서는 탐색에서 발견한 모든 실패를 최초 보고에 함께 고정하는 절차를 보완할 필요가 있다.'
    )
    with (ROOT / 'reports/final-report-notes.json').open('x', encoding='utf8') as stream:
        json.dump(notes, stream, ensure_ascii=False, indent=2)
    print({'notes_written': True, 'source_audit_checks': audit['checks']})

if __name__ == '__main__':
    main()
