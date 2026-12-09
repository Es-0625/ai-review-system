"""Generate final Markdown from saved executions and separately reviewed notes."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def main():
    seal = read(ROOT / 'code-manifest.json')
    selected = read(ROOT / seal['new_tests_run'] / 'selection.json')
    tests = read(ROOT / selected['source_run'] / 'result.json')
    regression = read(ROOT / seal['regression_run'] / 'result.json')
    development = read(ROOT / seal['development_run'] / 'summary.json')
    heldout = read(ROOT / 'reports/holdout-01/summary.json')
    audit = read(ROOT / 'reports/post-run-audit-01.json')
    notes = read(ROOT / 'reports/final-operation-notes.json')
    cohort = read(ROOT / notes['cohort_path'])
    recall = audit['holdout']['state_reference_recall']
    prior = len(read(ROOT / 'reports/prior-artifact-ledger.json'))
    assert tests['success'] and tests['executed'] == tests['passed']
    assert regression['executed'] == regression['passed'] == 61
    assert not cohort['changed_query_constraints'] and not cohort['changed_baseline_responses']
    assert audit['passed'] == (not audit['failures'])
    title = 'AR009 작업별 승인 연결·AR071 결재 회수와 새 세 검색 비교'
    progress = ('> **남은 네 작업 0/4 완료: ① 검색 오류 보완 진행 중. '
                '② 검토 체계 범용성 검증·③ 실제 사용자 효용·④ 운영 준비 미착수. '
                '이번 요청 100/100은 이 보완·검사·새 평가·기록 회차의 완료다.** '
                '전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다.')
    table = ['| 검색 방식 | 첫 결과 정답 | 상위 3개 정답 | 평균 역순위 | 무정답 오탐 |',
             '| --- | ---: | ---: | ---: | ---: |']
    for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
        value = heldout['arms'][arm]
        total, absent = heldout['answerable_total'], heldout['unanswerable_total']
        table.append(f"| {label} | {value['hit1_correct']}/{total} ({100 * value['hit1_correct'] / total:.2f}%) "
                     f"| {value['hit3_correct']}/{total} | {value['mrr']:.6f} | {value['false_positive']}/{absent} |")
    dev_text = ' · '.join(f"{label} {development['arms'][arm]['hit1_correct']}/60·{development['arms'][arm]['hit3_correct']}/60"
                         for arm, label in [('body', '본문'), ('metadata', '기존'), ('improved', '개선')])
    content = [progress, '',
        '| 남은 큰 작업 | 상태 |', '| --- | --- |',
        '| ① 검색 오류 보완 | 진행 중. 작업 연결·별칭·본문 회수·조건·무정답 처리가 남음 |',
        '| ② 검토 체계 범용성 검증 | 미착수. 다른 아이디어 유형과 역할 선택·단일 에이전트 대비 검증 |',
        '| ③ 실제 사용자 효용 | 미착수. 허용된 실제 문서와 질문, 전체 작업 시간·편의 검증 |',
        '| ④ 운영 준비 | 미착수. 실제 AI 비용·장애 복구·규모·인증·배포 |', '',
        '직전04 원본을 보존하고 해당 평가를05/dev로 복사했다. 직전 dev는 approval-detail-dev에 보존했다. '
        '이전0.9 설계·가상 에이전트 실행·P1-R 구현 완료와 위 네 후속 작업을 구분한다.', '',
        '### 이번 보완과 실제 개발 결과', '',
        'AR009는 업무명 안의 ‘회수대 교체’만 맞춰 질문의 ‘배수판 높이 변경’과 원문의 ‘뒷문 옆 임시 회수대 설치’를 같은 승인으로 처리했다. '
        '승인 경로에서 명시된 업무명·대상 작업·결정권자를 별도로 비교하도록 보완했다. '
        'AR071은 ‘인쇄에는 관장이 결재를 내주셨습니다’에서 대상 행위, 결정권자, 높임 종결을 분리해 원문 그대로 추출한다. '
        '공개 질문 제약·순위 점수식·본문/기존 메타데이터 검색·완료 범위·기존 공식 의미 지표는 유지했다.', '',
        '| 대상 | 수정 전 | 최종 실제 저장 출력 |', '| --- | --- | --- |',
        '| AR009/AQ026/EX036 | 다른 작업 승인을 사용해 supported | 다른 작업 인용 제외, 원문의 approved 보존, 질문 조건 unknown |',
        '| AR071/AQ008/EX010 | 결재 원문 미관측 | 원문·위치·결정권자·작업 회수, 별칭 연결 미해결로 제외, 질문 조건 unknown |', '',
        '`approved`는 원문에서 확인한 승인, `supported`는 질문 조건을 지지한다는 표시다. '
        '`uncertain`은 원문 사실의 불확실성, `unknown`은 질문 조건 충족을 판단하지 못한 상태다. '
        '원문 상태와 질문 판단은 서로 다른 값이다.', '',
        'AR009의 잘못된 승인 근거 연결은 차단됐지만 관련 문서가 반환되는 무정답 검색 오탐까지 해결한 것은 아니다. '
        'AR071의 정확한 인용 범위는 공백 정규화 원문의 [61,104)와 뒤의 마침표다. '
        '원래 질문의 ‘산숨 목소리 묶음’은 AQ008에 없는 별칭이므로 정식 업무명과 임의로 연결하지 않았다. '
        '정식 업무명으로 바꾼 별도 대조 질문은 supported이며, 같은 문서의 다른 업무 승인 EX011은 제외된다. '
        '이 대조 성공을 원래 질문의 답변 성공으로 세지 않는다. '
        '같은 작업의 승인을 찾아도 별도 서명 완료를 증명하지 못하면 인식된 서명 조건은 unknown으로 남긴다.', '',
        f'동일 개발 자료의 첫 정답·상위3개는 {dev_text}으로 직전과 같았다. '
        '질문 제약72개와 본문/기존 메타데이터 원응답144개도 그대로다. '
        '이번 수정의 직접 효과는 잘못 사용한 승인 근거의 제외와 명시적 원문 회수이며 추가 순위 상승은 관찰되지 않았다. '
        '전체 업무 식별자 기준의 사용 인용 수가2에서1로 줄어든 것은 AR009의 잘못된 작업 연결을 제거했기 때문이다.', '',
        f"[저장 결과 두 사례 대조]({notes['cohort_path']}) · [개발·실패 기록](DEVELOPMENT.md)", '',
        '### 새 자료와 일회 비교', '',
        '문서36개(AS001–AS036), 질문72개(AT001–AT072), 6업무묶음·3소유자, 정답 있음60개·없음12개다. '
        '원문·메타데이터·질문 작성과 독립 정답 검토를 분리했다. '
        '메타데이터 작성자는 원문만, 독립 첫 정답 검토자는 원문과 task_id·actor·query만 읽었다. '
        'ID는 작성 단계의 고정 seed2026111805로 섞었다. 접근 분리는 지침과 기록으로 관리했으며 운영체제의 강제 차단은 아니다.', '',
        notes['qa_notes'], '',
        '코드 고정 → 최초 root 새 내용 열람·PDF 생성/추출 확인 → 입력 고정 → 본문·기존 메타데이터·개선 검색 각1회 → 원출력 고정 → 저장 결과 감사 순서로 실행했다. '
        '세 방식은 같은 문서·질문·소유자·시계·할당량·순환 실행 순서를 사용했다. '
        f"서비스 실행 중 실시간 AI 호출은 {heldout['live_service_ai_calls']}회로, 원문에서 별도로 작성한 고정 메타데이터를 재생했다. "
        '평가 결과를 본 뒤 구현·자료·정답을 바꾸거나 다시 검색하지 않았다.', '',
        *table, '',
        '평균 역순위는 첫 정답이 앞설수록 높은 지표다. 표의 개선 검색은 누적된 개선 방식 전체이며, '
        '기존 메타데이터와의 차이 전체를 이번 두 사례 수정의 효과로 귀속하지 않는다.', '',
        notes['ranking_notes'], '',
        f"기존 업무·상태 속성 기준의 참조 회수는 {recall['recalled_claims']}/{recall['reference_claims']}, "
        f"인용 상태 검증은 {recall['state_verified_claims']}/{recall['reference_claims']}이다. "
        '이 분모는 정답 문서에서 같은 업무·상태 속성에 해당하는 모든 인용이므로 질문한 작업과 다른 인용도 포함한다. '
        '미회수 수 전체를 반드시 필요한 정답 근거의 누락으로 세지 않는다. '
        '업무 ID 일치와 질문한 세부 작업의 일치는 다른 검사다. 이 수치만으로 세부 작업·질문의 모든 조건을 정확히 처리했다고 판단하지 않는다.', '',
        notes['semantic_notes'], '',
        '[전수 순위](reports/holdout-query-results.md) · [근거 단계별 진단](reports/holdout-scope-results.md) · '
        '[별도 의미 검토](reports/post-evaluation-semantic-review.md)', '',
        '### 검증과 원본 보존', '',
        f"최종 실제 검색 시험 {tests['passed']}/{tests['executed']}, 서비스 시험 {regression['passed']}/{regression['executed']}이다. "
        '기존871개 시험 ID와42개 파일의 의미 기대값을 보존하고 지정된 경로·감사 합성 숫자만 이관했다. '
        '선택된 최종 시험본은 실제 실행 원출력의 동일 바이트 복사이며 새 실행으로 세지 않는다.', '',
        notes['review_notes'], '',
        f"저장 결과 감사는1회 수행했고 {audit['checks']:,}개 검사에서 "
        f"{'통과했다' if audit['passed'] else '감사 실패를 보존했다'}. "
        '기존 감사 핵심 함수19개의 소스를 유지했다. 계산·형식·보존 검사 통과와 의미 판단의 정확성을 구분한다. '
        '감사 중 서비스·검색·서비스 점수 계산 호출은0회다.', '',
        f'기존 파일 {prior:,}개의 경로·크기·해시를 대조했다. 주 문서1–43절과 이전 변경 이력을 보존하고44절과 상단 진행 상태를 추가했다. '
        '실패 시험·탐색·검토 기록도 덮어쓰지 않았다. '
        '[감사 상세](POST-RUN-AUDIT.md) · [최종 보존·링크 확인](reports/delivery-verification-01.json) · '
        '[보고 수치 확인](reports/report-numbers-check-01.json)', '',
        '### 남은 보완점과 다음 작업', '',
        notes['remaining_notes'], '',
        '이번 자료는 가상 문서와 고정 메타데이터를 사용한 규칙 시제품 평가다. '
        '실제 사용자 효용·실시간 AI 비용·운영 준비를 입증하지 않는다. '
        '다음 개발에 이 자료를 사용할 경우 새 평가 자료를 다시 분리해야 한다. '
        '[네 작업의 기존 범위](reports/four-workstreams-source.md)', '']
    body = '\n'.join(content)
    (ROOT / 'README.md').write_text('# ' + title + ' — 2026-11-18-05\n\n' + body, encoding='utf8')
    main_body = re.sub(r'\]\((?!https?:|#)([^)]+)\)',
                       lambda match: '](ai-review-runs/2026-11-18-05/' + match[1] + ')', body)
    (ROOT / 'reports/main-section44.md').write_text('## 44. ' + title + '\n\n' + main_body, encoding='utf8')
    (ROOT / 'DEVELOPMENT.md').write_text('# 개발·검증 기록\n\n' + notes['development_notes'] + '\n', encoding='utf8')
    (ROOT / 'POST-RUN-AUDIT.md').write_text('# 저장 결과 감사\n\n' + notes['audit_notes'] + '\n', encoding='utf8')
    print({'documents_written': 4, 'heldout_queries': heldout['tasks'], 'search_calls': 0})


if __name__ == '__main__':
    main()
