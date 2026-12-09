"""Write final narrative using sealed, audited results; never rerun the search."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def write(path, text):
    with path.open('x', encoding='utf8') as stream:
        stream.write(text.rstrip() + '\n')

def main():
    seal = read(ROOT / 'code-manifest.json')
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    audit = read(ROOT / 'reports/post-run-audit-01.json')
    assert audit['passed'] and not audit['failures']
    assert (ROOT / 'reports/post-evaluation-semantic-review.md').is_file()
    notes = read(ROOT / 'reports/final-report-notes.json')
    selection = read(ROOT / seal['new_tests_run'] / 'selection.json')
    tests = read(ROOT / selection['source_run'] / 'result.json')
    service = read(ROOT / seal['regression_run'] / 'result.json')
    cohort = read(ROOT / 'reports/body-approval-saved-cohort-04.json')
    local = read(ROOT / 'reports/body-approval-diagnostics-after-05.json')
    semantic, evidence = summary['semantic_diagnostics'], summary['evidence_diagnostics']
    recall = audit['holdout']['state_reference_recall']
    dev_recall = audit['development']['state_reference_recall']
    assert tests['passed'] == tests['executed'] == 853 and service['passed'] == service['executed'] == 61
    assert local['counts']['source_state_pairs'] == 12 and cohort['counts']['state_verified'] == 10
    assert cohort['all_query_constraints_preserved'] and cohort['query_constraints_checked'] == 72

    def content(prefix, main_section=False):
        def link(title, path):
            return f'[{title}]({prefix}{path})'
        title = ('## 42. 본문 승인 근거 12쌍 보완과 새 가상 자료의 세 검색 비교' if main_section
                 else '# 본문 승인 근거 12쌍 보완 — 2026-11-18-03')
        lines = [title, '',
            '> **네 작업 0/4 완료: ① 검색 오류 보완 진행 중. ② 검토 체계 범용성 검증·③ 실제 사용자 효용 확인·④ 운영 준비는 미착수. 이번 요청 100/100은 이 보완·평가·기록 회차의 완료다.** 첫 작업 전체가 완료된 것은 아니며, 프로젝트 전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다.', '',
            '사용자가 이번에 지정한 범위는 직전 평가의 본문 승인 근거 누락 12쌍이다. 직전 평가를 개발용으로 전환하고, 코드와 입력을 고정한 뒤 새 가상 자료에서 세 검색을 각각 한 번 실행했다. 네 작업의 범위는 ' + link('이전 진행 정리의 원문', 'reports/four-workstreams-source.md') + '에서 확인했다.', '',
            '### 진행한 부분과 남은 네 작업', '',
            '| 작업 | 이번 결과를 반영한 상태 |', '| --- | --- |',
            '| ① 현재 검색 오류 보완 | 진행 중. 고정 12쌍의 본문 상태는 추출했지만 업무 연결 2쌍, 새 문장 해석·근거 회수·조건·무정답 처리가 남음 |',
            '| ② 검토 체계의 범용성 검증 | 미착수. 다른 아이디어 유형, 필요한 역할 선택, 단일 에이전트 대비 효용 등 |',
            '| ③ 실제 사용자 효용 확인 | 미착수. 허용된 실제 문서·질문, 전체 사용자 작업 시간·편의 비교 등 |',
            '| ④ 실서비스 운영 준비 | 미착수. 실제 AI 연결 비용, 강제 종료 내구성, 규모·인증·배포 검증 등 |', '',
            '기존에 완료한 검토 체계 0.9 설계·가상 실행·P1-R 로컬 시제품 구현은 유지한다. 이번 합성 검색 실험은 나머지 세 작업의 검증을 대신하지 않는다.', '',
            '### 개발 전환과 실제 보완', '',
            '기존 2026-11-18-02의 holdout 원본을 보존하고 새 폴더의 dev로 복사했다. 직전 dev는 permission-query-dev로 보존했다. 기존 828개 시험 ID·의미 기대값을 유지했고, 시험 파일 40개의 지정된 fixture 경로·합성 수치 변경만 허용했다. 검색 점수식, 기존 질문 상태 출력, 완료 범위 및 공식 의미 검사 정의는 바꾸지 않았다.', '',
            '본문 전용 문법은 종결된 허가·허락·결재·불허, 안건 반려, 문서로 통보한 허가를 읽는다. 행위자·이유·조건·날짜를 원문 인용에 남기며, 접수·결제·계획·풍문·가정·의문·부정된 보고를 실제 승인과 구분한다. 이유 구문에 다른 업무의 독립 술어가 끼어들면 보류한다. 원문 전체를 읽고 각 문장의 종결 부호를 확인해 줄바꿈이나 같은 문장의 반복으로 문맥을 잃지 않게 했다.', '',
            '| 고정 개발 대상 | 수정 전 | 최종 실제 결과 |', '| --- | ---: | ---: |',
            '| 본문 승인·거절 상태 추출 | 0/12쌍 | 12/12쌍 |',
            '| 같은 업무와 인용 상태까지 확인 | 0/12쌍 | 10/12쌍 |',
            '| 업무에 연결된 고유 근거 ID | 0/10개 | 10/10개 |',
            '| 공개 질문 제약 출력 보존 | 기준 72개 | 72/72개 |', '',
            '12쌍은 질문 9개·문서 9개·고유 근거 10개로 구성된다. AN003의 잔교등이라는 축약명을 본문의 수변잔교 야간 안전등과 연결할 단서가 없어 두 쌍은 제외 근거로 남았다. 같은 원문 근거가 명시적 업무명을 쓰는 다른 질문에서는 회수되므로 고유 근거 10개 회수와 10/12쌍 회수는 모순이 아니다.', '',
            '| 질문 | 문서/근거 | 본문 상태 | 업무·상태 연결 |', '| --- | --- | --- | --- |']
        for row in cohort['rows']:
            state = {'approved': '승인', 'not_approved': '미승인'}[row['expected_state']]
            lines.append(f"| {row['task_id']} | {row['doc_id']}/{row['evidence_id']} | {state} 추출 | {'확인' if row['state_verified'] else '보류: 축약명 연결 단서 부족'} |")
        lines += ['',
            f"같은 개발 자료의 개선 검색 첫 정답은 47→48/60, 상위 3개는 54/60으로 유지됐다. 첫 정답 변화는 AN044 한 건이다. 전체 정답 상태 근거 회수는 2/56→{dev_recall['recalled_claims']}/{dev_recall['reference_claims']}이며, 상태 질문 형식 일치는 20/42로 그대로다. 이 개발 전후 비교가 이번 보완의 직접 대조다.", '',
            notes['development_limit'], '',
            '근거를 회수했다는 것은 전체 질문의 이유·승인 이력·날짜·모든 조건에 답했다는 뜻이 아니다. ' + link('개발 기록', 'DEVELOPMENT.md') + ', ' + link('실제 12쌍 및 72개 제약 대조', 'reports/body-approval-saved-cohort-04.json') + '.', '',
            '### 새 가상 자료와 실행 조건', '',
            '- 문서 36개(AO001–AO036), 질문 72개(AP001–AP072), 6묶음·소유자 3명. 정답 있음 60개, 없음 12개.',
            '- 원문 작성·원문만 읽는 메타데이터 작성·질문 작성·독립 정답 검토를 분리했다. 질문 ID는 seed2026111803으로 섞었다.',
            '- 독립 검토자는 task_id·actor·query 세 필드로 첫 판단 72개와 후보 문서 판정 864쌍을 저장한 뒤 작성자 정답을 확인했다. 첫 판단 정답 인정 84쌍에서 최종 83쌍으로 한 판정이 조정됐고 인용 경계 4건도 설명했다. 세 검토본은 원본과 바이트 단위로 동일하다.',
            '- 코드 고정 → 최초 root 새 내용 열람·PDF 추출 확인 → 입력 고정 → 본문·기존 메타데이터·개선 검색 각 1회 → 원출력 고정 → 저장 결과 감사 1회 순서다.',
            '- 세 방식의 원문·질문·소유자·시계·할당량·순환 실행 순서는 같았다. 총 432요청(등록108·처리108·검색216)을 저장했다. 서비스 실행 중 실시간 AI 호출은 0이며, 작성 에이전트가 만든 고정 메타데이터를 재생했다.', '',
            '접근 분리는 에이전트 지침과 보존된 기록으로 관리했으며 운영체제가 열람을 강제 차단한 것은 아니다. 구조·정답 검토 통과를 실제 사용자 효용 검증으로 해석하지 않는다. ' + link('입력 사전 검사', 'holdout/authoring/qa-preflight-01.json') + ', ' + link('독립 첫 판단과 최종 대조', 'holdout/authoring/qa-adjudication.md') + '.', '',
            '### 새 자료의 세 검색 결과', '',
            '| 검색 방식 | 첫 결과 정답 | 상위 3개 정답 | 평균 역순위 | 무정답 오탐 |',
            '| --- | ---: | ---: | ---: | ---: |']
        for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
            values = summary['arms'][arm]
            total, empty = summary['answerable_total'], summary['unanswerable_total']
            lines.append(f"| {label} | {values['hit1_correct']}/{total} ({100 * values['hit1_correct'] / total:.2f}%) | {values['hit3_correct']}/{total} | {values['mrr']:.6f} | {values['false_positive']}/{empty} |")
        lines += ['',
            '평균 역순위는 첫 정답의 순위가 앞설수록 높아지는 지표다. 실행 오류는 세 방식 모두 0건이다. 기존 메타데이터 대비 개선 검색은 첫 정답을 9개 얻고 2개 잃어 순증 7개였다. 9개 개선 중 단독 최고점 6개, 동점 최고점 3개(AP034·AP038·AP048)다. 첫 정답을 잃은 AP062는 1→4위, AP069는 1→2위였으며 후자는 정답이 최고점 동점에 남았다. AP049도 5→12위로 내려갔다.', '',
            '**추가 효용은 이 자료의 정답 문서 순위에서 관찰됐다.** 새 자료의 개선 검색은 이전 회차부터 누적된 방식이므로 이 차이 전체를 이번 본문 보완의 효과로 귀속하지 않는다. 무정답 오탐 12/12와 아래 근거 해석 한계도 함께 남았다. ' + link('72질문 전수 순위', 'reports/holdout-query-results.md') + ', ' + link('동점·집계 원본', 'reports/post-run-audit-01.json') + '.', '',
            '### 순위와 구분한 의미 정확성', '',
            f"상태 질문 형식·요구 상태는 {semantic['form_correct']}/{semantic['form_total']}개가 주석과 일치했다. 승인 조건 4/10, 승인 여부 문의 1/7, 완료 조건 3/9, 완료 여부 문의 4/6이다. 업무 초점 진단은 일치23·미확정7·잘못된 대상4이며 그 대상은 상태 질문32개와 기타2개를 포함한34개다.", '',
            f"정답 문서의 업무·상태 속성·명시 완료 범위까지 확인한 근거 회수는 {recall['recalled_claims']}/{recall['reference_claims']}, 인용 상태 확인은 {recall['state_verified_claims']}/{recall['reference_claims']}다. 분모는 상태 질문25개 안의 질문/근거42쌍이며 원문 전체 근거55개의 수와 다르다. 빠진41쌍 중31쌍은 관찰·제외 근거가 모두 없고10쌍은 업무 연결에서 제외됐다. 31쌍 중18쌍은 질문의 상태 속성부터 없었고, 13쌍은 상태 속성이 있어도 원문 관찰을 내지 못했다.", '',
            '사용한 인용 관찰은3개이고 모두 같은 업무로 확인됐다. 인용 상태는2개 일치·1개 검증 불가, 완료 인용 범위는2개 일치·1개 불일치다. 질문의 완료 요청 범위는15개 중4개 일치·11개 불일치다. 관찰3개에서 다른 업무가0개였다는 결과는 일반적인 업무 연결 정확성을 입증하지 않는다. 또한 non-gold 문서 supported 1건을 곧바로 다른 업무 오인으로 부르지 않는다. 같은 업무의 다른 범위·상태 근거일 수 있다.', '',
            notes['heldout_cases'], '',
            '새 자료의 1/42와 이전 자료의 2/56은 서로 다른 질문·근거 구성이라 직접 회귀율로 비교할 수 없다. 이번 코드가 같은 이전 자료에서 2/56→12/56으로 늘어난 사실과, 새 문장에서는 회수가 낮은 사실을 별도로 기록한다. 형식 검사·재계산 감사 통과와 의미 정확성은 다르다. ' + link('독립 사후 의미 검토', 'reports/post-evaluation-semantic-review.md') + ', ' + link('모든 근거의 누락·제외 위치', 'reports/holdout-scope-results.md') + '.', '',
            '### 시험·감사·원본 보존', '',
            f"최종 실제 검색 시험 {tests['passed']}/{tests['executed']}, 서비스 시험 {service['passed']}/{service['executed']}을 통과했다. 기존828개에 신규25개를 더한 검색 시험이다. 명세 검토37개와 별도 품질 검토16개 대조도 통과했다. 시험 선택본은 실제 full-tests-04 원출력의 바이트 복사이며 새로운 시험 실행으로 세지 않았다.", '',
            f"실제 저장 결과 감사는 단1회 수행해 {audit['checks']:,}개 검사, 실패0건이었다. 원래 독립 판정 함수19개는 이전 감사와 동일하고, 감사 준비 시험61개를 먼저 통과했다. 감사에서 검색·서비스 및 서비스의 점수 계산 함수를 호출한 횟수는0회이며 보존된 출력에서 독립적으로 수치와 의미 주석 일치를 검사했다. 검사 전후 스냅샷 {audit['saved_file_snapshot']['before_count']:,}개가 동일했다.", '',
            f"기존 실행 파일 {audit['counts']['prior_files']:,}개를 해시 원장으로 대조했고 코드77개·새 입력62개·원출력1,372개를 고정했다. 추가 시험이 읽는 진단 모듈3개와 사전 진단 JSON1개도 후보 전후 해시 및 별도 복사본으로 보존했다. 주 문서는1–41절과 이전 변경 이력을 유지하며42절과 상단 진행 상태를 추가한다.", '',
            '실패를 지우지 않았다. 후보01·02의 명세 실패, 후보03의 품질 실패, 각 RED/GREEN 원출력과 소스 스냅샷을 보존했다. 초기 서비스 시험의 잘못된 실행 위치도 기록했고, 실제 서비스 시험은 올바른 위치에서 별도 수행했다. 새 평가 원본·정답·코드는 결과를 본 뒤 수정하지 않았으며 비교를 재실행하지 않았다.', '',
            link('시험·개발 상세', 'DEVELOPMENT.md') + ' · ' + link('감사 절차와 한계', 'POST-RUN-AUDIT.md') + ' · ' + link('최종 코드 검토', 'reports/code-final-review.json') + ' · ' + link('실제 감사', 'reports/post-run-audit-01.json') + ' · ' + link('최종 보존·링크 검사', 'reports/delivery-verification-01.json') + '.', '',
            '### 남은 보완점과 다음 작업', '',
            notes['next_work'], '',
            '나머지 세 작업은 별도 후속 범위다. 검토 시스템의 다른 아이디어 유형·역할 선택·단일 에이전트 대비 효과, 허용된 실제 사용자 문서·작업 시간, 실서비스 AI 비용·복구·보안·규모 검증을 이번 합성 검색 결과로 완료 처리하지 않는다.', '',
            '자료: ' + link('코드 고정', 'code-manifest.json') + ' · ' + link('입력 고정', 'holdout-manifest.json') + ' · ' + link('원출력 고정', 'reports/raw-output-manifest.json') + ' · ' + link('1회 실행 표지', 'reports/holdout-attempt.json') + ' · ' + link('수치 대조', 'reports/report-numbers-check-01.json') + '.', '']
        return '\n'.join(lines)

    write(ROOT / 'README.md', content(''))
    write(ROOT / 'reports/main-section42.md', content('ai-review-runs/2026-11-18-03/', True))
    post = [
        '# 저장 결과 감사 — 실제 1회', '',
        f"감사 원본 [post-run-audit-01.json](reports/post-run-audit-01.json)은 {audit['checks']:,}개 검사, 실패0건이다. 실제 검색이나 서비스를 다시 실행하지 않았다. 이 통과는 저장된 수치·경로·주석 비교 계산의 검증이며, 질문과 원문을 모두 올바르게 이해했다는 판정이 아니다.", '',
        '기존 핵심 판정 함수19개의 구문 트리를 유지한 감사 도구를 새 입력 열람 전 준비했다. 준비 시험61개와 기준828개를 통과했고, 실제 비교 후 코드·입력·원출력 고정 및 모든 작성자 쓰기 중단을 확인한 다음 --execute --released --attempt 1을 한 번 실행했다.', '',
        f"감사 전후 저장 파일 {audit['saved_file_snapshot']['before_count']:,}개의 스냅샷이 같았다. 기존 원본24,402개·보호 코드77개·입력62개·원출력1,372개의 경로·크기·해시를 확인했다. 실제 요청432개/응답432개/검색216개, 질문72개, 문서36개를 재구성했다.", '',
        '최종 시험은 [full-tests-04](reports/full-tests-04/result.json)의853/853이고 선택본은 [new-tests-final-04](reports/new-tests-final-04/selection.json)의 바이트 복사다. 서비스 시험은 [regression-05](reports/regression-05/result.json)의61/61이다. 정확한 명세 검토 경로·SHA-256을 명시 참조하며 하위 폴더 탐색과 첫 QA의 명시/누락 reviewed_tasks 처리 규칙을 유지했다.', '',
        '최종 감사 참조는 원보고서에 기록된 preparation_path와 preparation_sha256을 따라 준비본을 찾는다. 파일명을 특정 회차로 하드코딩하지 않는다. 최종 시험의 추가 의존성은 [전후 일치와 복사본](reports/test-support-source-manifest-04.json)으로 연결했고, 기준828개 실행의 도구와 로그는 [기준 실행 출처](reports/baseline-execution-provenance.json)에 별도로 보존했다.', '',
        '독립성의 범위: 서비스·검색·공식 점수/의미 집계 함수를 재호출하지 않고 별도 감사 구현으로 저장 자료를 재계산했다. 다만 근거 주석·질문 정답의 의미 진실과 에이전트의 기록 밖 열람까지 수학적으로 보증하지 않는다. 새 의미 오류·누락은 [사후 의미 검토](reports/post-evaluation-semantic-review.md)와 [최종 결과](README.md)에 별도로 기록했다.', '',
        '- [감사 준비](reports/post-run-audit-preparation-01.json)',
        '- [감사 도구 이관](reports/audit-migration.json)',
        '- [원래 판정과 실행 아티팩트 참조](reports/audit-final-reference.json)',
        '- [실제 감사 Markdown](reports/post-run-audit-01.md)',
        '- [최종 전달 검증](reports/delivery-verification-01.json)', '',
    ]
    write(ROOT / 'POST-RUN-AUDIT.md', '\n'.join(post))
    print({'documents_written': 3, 'search_calls': 0, 'service_calls': 0})

if __name__ == '__main__':
    main()
