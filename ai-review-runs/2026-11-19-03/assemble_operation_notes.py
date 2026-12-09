"""Assemble reviewed prose; immutable execution records remain the numeric source."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))


def main():
    audit = read('reports/post-run-audit-01.json')
    summary = read('reports/holdout-01/summary.json')
    cohort = read('reports/approval-operation-saved-cohort-02.json')
    qa = read('holdout/authoring/qa-adjudication.json')
    assert audit['passed'] and audit['checks'] == 21632
    assert [summary['arms'][a]['hit1_correct'] for a in ('body', 'metadata', 'improved')] == [34, 37, 48]
    assert [summary['arms'][a]['hit3_correct'] for a in ('body', 'metadata', 'improved')] == [50, 52, 57]
    assert audit['holdout']['state_reference_recall']['recalled_claims'] == 4
    assert audit['holdout']['state_reference_recall']['state_verified_claims'] == 3
    assert audit['holdout']['state_reference_recall']['reference_claims'] == 69
    assert cohort['counts']['AR009_wrong_operation_used'] == 0
    assert cohort['counts']['AR071_source_grant_recovered'] == 1
    assert qa['accounting']['final_accepted'] == 74 and len(qa['changes']) == 5
    assert read('reports/full-tests-02/result.json')['passed'] == 889
    assert (ROOT / 'reports/post-evaluation-semantic-review.md').is_file()
    notes = {
      'cohort_path': 'reports/approval-operation-saved-cohort-02.json',
      'qa_notes': (
        '독립 첫 판단72건·같은 소유자 후보864쌍을 먼저 저장하고 해시를 확인한 뒤 작성자 정답을 공개했다. '
        '작성자는73쌍, 독립 판단과 최종 검토본은74쌍을 허용했다. 차이는 AT058의 짧은 ‘보존본 이동’ 질문 한 건이다. '
        '질문에 내부 이동·승인 상태라는 한정이 없으므로 외부 반출을 거절한 AS014도 관련 이동 결정 기록으로 허용했다. '
        '이를 외부 이동의 실행 또는 허가 근거로 인정한 것은 아니다. '
        'AT002의 이유에서도 창가 두 개 ‘만’ 완료됐다는 과도한 한정을 제거했다. '
        '작성본의 질문 주석2행·5필드를 별도 검토본에서 바꿨고, 실제 질문 문장·원문·메타데이터·참조55개·초점72행은 그대로다. '
        '독립 첫 수락 집합과 최종 수락 집합은 동일하며, 사유의 범위 한정 정정도 기록했다. '
        '[정답·주석 대조](holdout/authoring/qa-adjudication.json) · '
        '[검색 전 구조·출처 검사](holdout/authoring/preflight-qa-reviewed-01.json)'),
      'ranking_notes': (
        '기존 메타데이터 대비 첫 정답 개선14건·악화3건으로 순증11건(18.33%포인트)이다. '
        '개선14건 중13건은 개선 검색의 단독1위이며 AT059만2문서 동점이다. '
        '첫 정답을 잃은 AT016·AT069는 각각3·5문서 최고점 동점 안에 정답이 남았고, AT057은 정답 아닌 문서가 단독1위다. '
        '정답 있음60건은 세 방식 모두 반환 목록에 정답을 포함했다. '
        '정답 없음12건에는 세 방식 모두 비어 있지 않은 목록을 반환했다. '
        'AT048과 AT042는 순위가 좋아졌지만 아래 의미 오류가 남았으므로 순위 개선을 정확한 근거 사용으로 해석하지 않는다.'),
      'semantic_notes': (
        '실제 사용 관찰8개를 원문·질문의 세부 작업까지 대조하면7개는 같은 동작이고 AT048 한 개는 다른 동작이다. '
        'AT048은 냉수 배관 연결을 불허한 이유를 묻는데 AS026/EY040의 온수 배관 연결 승인을 연결했다. '
        '이 인용은 참고 관찰에만 있고 후보의 상태·요건 표시는 unknown이다. '
        '확정 승인으로 답했다고 확대하지 않지만, 질문에 맞지 않는 인용 연결은 남은 오류다. '
        '정답 AS035의 순위가3→1위로 개선돼도 이를 해결하지 못했다. '
        'AT042/AS022/EY035는 일곱 묶음 전량을 옮겼다고 인수증에 서명한 실제 보고를 찾았지만 uncertain으로 판단해 요구조건을 unknown으로 표시했다. '
        '원문 상태가 맞은 사용 인용은7/8이고, AT007·AT046 두 인용만 supported로 표시했다. '
        '미확정·예정 인용을 찾은 AT005·AT032·AT050은 상태를 uncertain으로 유지했으며 실제 완료의 증거가 아니다.\n\n'
        '기존69쌍을 별도로 사후 수동 대조하면 핵심 주장41쌍, 같은 동작의 전체/부분 범위 보조11쌍, 다른 동작17쌍이다. '
        '핵심41쌍은 미관찰34·결합 제외3·사용4, 범위 보조11쌍은10·1·0, 다른 동작17쌍은15·2·0으로 나뉜다. '
        '17쌍을 정답 근거 누락으로 간주하면 회수 실패를 과대 집계한다. '
        '동작이 다른 결정도 ‘같은 날’ 해석을 위한 날짜 보조일 수 있으므로 동작 일치와 질문 전체 조건을 별도로 검토했다. '
        '이 분류는 사후 진단이며 사전 정답·기존 지표를 교체하거나 새 성능 지표로 소급하지 않았다.\n\n'
        '질문 형식·요구 상태 일치는16/48이다. 승인 필터6/7·승인 문의3/17·완료 필터7/13·완료 문의0/11이다. '
        '업무 초점은9일치·37미해결·2다른 대상이고, 완료 요청 범위는9/24 일치다. '
        '여기서도 질문 해석 실패, 본문 미관측, 결합 제외, 원문 상태 오판을 각각 구분한다.'),
      'review_notes': (
        '후보01은 검색883/883·서비스61/61·명세16/16을 통과했지만 품질 검토에서 두 회귀를 발견했다. '
        '새로 연결된 의문문을 승인·거부 사실로 승격했고, 기존 신청자·장소 사용 허가 연결을 새 작업 규칙이 막았다. '
        '후보01의 보호 파일·시험 의존성87개와 실패 보고를 보존한 뒤 후보02에서 수정했다. '
        '후보02의 독립 명세 대조는 기존16개와 추가8개가 통과했다. '
        '품질의 동일35개 원기대 대조는33개 일치, 나머지2개는 이전04부터 판단을 보류하던 ‘사용이’ 문형이다. '
        '새로 발생했던 회귀9사례는 모두 복구됐으며, 이35개를 원기대35/35 통과로 표시하지 않는다. '
        '최초 탐색의 기대 불일치도 판정 이유와 함께 모두 남겼다. '
        '서비스 로그의 의도된 시간 초과·파싱 실패 대조와 전체61개 시험의 통과를 구분했다.'),
      'remaining_notes': (
        '1. **AT048의 냉수/온수 작업 혼동**을 다음 직접 대조로 삼는다. 이번의 명시적 소유격 문형 밖에서도 실제 질문 작업을 보존하고, '
        '같은 업무·동작 범주라는 이유로 다른 대상의 승인을 관찰에 넣지 않아야 한다. 문의에서 unknown으로 남기는 것과 잘못된 인용 자체를 제외하는 것은 별개다.\n'
        '2. **AT042의 서명된 실제 이송 보고**를 예정·요청·전언과 구분해야 한다. 같은 수량과 전체 범위를 맞춰도 원문 상태를 uncertain으로 오판하는 문제가 남았다.\n'
        '3. **AR071의 별칭 연결**은 미해결이다. 다른 문서의 공식명·별칭 관계를 쓰려면 그 관계를 뒷받침하는 원문, 같은 소유자·버전·충돌 여부를 별도로 검증해야 한다. '
        '이번에는 사전 근거 목록을 서비스 정답표로 주입하거나 이름의 공통 일부만으로 연결하지 않았다.\n'
        '4. 무정답12/12의 반환 제어, 질문 형식32/48 불일치, 배경/지시어·전체/부분 범위·시점/조건은 남아 있다. '
        '규칙이 인식하는 서명 조건도 서명 완료를 증명하는 경로는 구현하지 않았다. '
        '원문 승인 추출은 제한된 문형·업무명·역할 표기에 의존하므로 모든 자연어로 일반화됐다고 보지 않는다. '
        '기존 업무 단위 참조 지표와 질문 작업 단위 지표를 분리하는 평가 규약도 후속 과제다. '
        '이 후속 수정·새 평가·실제 사용자 검증은 이번에 실행하지 않았다.'),
      'development_notes': (
        '이번 변경은 `service/doc_service/body_approval.py`, `service/doc_service/search_intent.py`와 '
        '`tests/test_approval_operation.py`18개 시험이다. 기존871개 시험 ID·의미 기대값, '
        '검색 점수식·완료 범위·공식 의미 검사 소스는 유지했다. [이관 검증](reports/audit-migration.json) · '
        '[최종 변경 경계](reports/boundary-candidate-02.json).\n\n'
        '| 실행 | 검색 시험 | 서비스 시험 | 개발 비교 | 독립 검토 |\n'
        '| --- | ---: | ---: | --- | --- |\n'
        '| 수정 전 기준 | 871/871 | — | 직전04 평가 그대로 개발용 복사 | 기존42개 시험 파일 의미 유지 |\n'
        '| 후보01 | 883/883 | 61/61 | dev-01 | 명세 통과 후 품질 실패 |\n'
        '| 후보02 | 889/889 | 61/61 | dev-02 | 명세·품질 통과 |\n\n'
        '개발 비교는 두 후보 모두 본문37/60·52/60, 기존46/60·56/60, 개선48/60·57/60(첫 정답·상위3개)이다. '
        '원래 질문72개와 기준 검색 원응답144개는 동일하며 AR009 근거 제외와 AR071 원문 회수만 성공으로 구분했다. '
        '[두 실제 사례 전후](reports/approval-operation-saved-cohort-02.json) · '
        '[수정 전 진단](reports/approval-operation-before.json) · [최종 진단](reports/approval-operation-after-02.json).\n\n'
        '첫 RED에서는 누락 인용에 직접 접근한 검사 오류1건을 수정해 실제 의미 실패를 드러냈다. '
        '다음 탐색에서는 EX011의 목록 인용과 실제 전체 문장 구간을 동일시한 검사 기대를 정정했고, '
        '업무명 내부 소유격을 잘못 나누던 실제 구현 오류도 보완했다. 실패와 당시 소스는 '
        '[시도별 스냅샷](reports/attempts)에 남아 있다. '
        '[초기 RED](reports/approval-operation-red.log) · [초기 GREEN](reports/approval-operation-green.log) · '
        '[품질 회귀 RED](reports/approval-operation-red-02.log) · [최종 GREEN](reports/approval-operation-green-02.log). '
        '시험 메서드 수와 실패한 부분 대조 수를 혼동하지 않는다.\n\n'
        '[품질 실패01](reports/quality-review-01/review.md)의 의문문·사용 허가 회귀를 수정하기 전에 '
        '[후보01 원본87개](reports/candidate-01-archive/manifest.json)를 보존했다. '
        '[명세02](reports/spec-review-02/review.md) · [품질02](reports/quality-review-02/review.md) · '
        '[최종 코드 검토](reports/code-final-review.json)에 전체 원기대·미일치·판정 근거를 기록했다. '
        '원래부터 미지원인 사용이 문형2건은 회귀 복구와 별도로 남겼다.\n\n'
        '시험 의존성8개는 실제 후보02 실행 전후 해시를 비교해 [별도 사본](reports/test-support-source-manifest-02.json)으로 보존했다. '
        '이관 중 셸/조회 명령 오류3건은 이관 기록에, 문서 생성 도구의 실행 전 구문 오류1건은 '
        '[문서 도구 초안](reports/document-helper-attempt-01/syntax-failure.txt)에 보존했다. '
        '어느 것도 실패한 검색 평가를 성공으로 대체한 기록이 아니다. '
        '모든 새 평가 결과는 최초 입력과 코드 고정 후1회 실행에서 나왔다.'),
      'audit_notes': (
        '실제 저장 결과 감사1회: **통과, 21,632개 검사, 실패0개**. 서비스·검색·서비스 점수 계산 호출은0회다. '
        '[원본 JSON](reports/post-run-audit-01.json) · [원본 Markdown](reports/post-run-audit-01.md) · '
        '[최종 참조](reports/audit-final-reference.json).\n\n'
        '이전 파일29,800개, 보호 코드79개, 새 입력61개, 원출력788개를 확인했다. '
        '432요청/432응답은 등록108·처리108·검색216이며 세 검색 방식의 질문72개가 각각 한 번 실행됐다. '
        '실행 실패0개, 실시간 AI 호출0개다. PDF36개의 추출 문장과 토큰이 원문과 같았다. '
        '감사 전후 저장 파일1,993개의 스냅샷 해시가 동일했다.\n\n'
        '기존 핵심 판정 함수19개의 소스를 유지했고 감사 준비 시험61개를 통과한 뒤 실제 감사를 수행했다. '
        '개발 전환·원본·동결·순서·응답 연결·계산·검사 증빙을 확인하는 검사다. '
        '사람의 문장 의미를 보장하지 않으므로 AT048의 작업 혼동과 AT042의 상태 오판은 감사 통과와 함께 보고한다.\n\n'
        '기존 참조 지표4/69, 상태 일치3/69의 분모에는 질문과 다른 동작17쌍이 들어 있다. '
        '[별도 사후 의미 검토](reports/post-evaluation-semantic-review.md)는 핵심41·범위 보조11·다른 동작17을 구분했으며 '
        '원본 정답과 지표를 고쳐 통과 수를 높인 것이 아니다. 독립 검토와 시험 통과를 실제 사용자 효용으로 일반화하지 않는다.')
    }
    destination = ROOT / 'reports/final-operation-notes.json'
    with destination.open('x', encoding='utf8') as stream:
        json.dump(notes, stream, ensure_ascii=False, indent=2)
    print({'notes_saved': True, 'search_calls': 0})


if __name__ == '__main__':
    main()
