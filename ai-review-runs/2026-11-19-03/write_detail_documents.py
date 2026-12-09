"""Render this iteration's narrative from saved results and reviewed notes."""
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
    notes = read(ROOT / 'reports/final-report-notes.json')
    audit_ref = read(ROOT / 'reports/audit-final-reference.json')
    audit = read(ROOT / audit_ref['path'])
    held = read(ROOT / 'reports/holdout-01/summary.json')
    dev = read(ROOT / seal['development_run'] / 'summary.json')
    tests = read(ROOT / seal['new_tests_run'] / 'result.json')
    selection = read(ROOT / seal['new_tests_run'] / 'selection.json')
    service = read(ROOT / seal['regression_run'] / 'result.json')
    cohort = read(ROOT / notes['cohort_path'])
    assert tests['success'] and tests['executed'] == tests['passed']
    assert service['executed'] == service['passed'] == 61
    assert cohort['query_constraints_checked'] == 72 and cohort['all_query_constraints_preserved']
    verdict = '통과' if audit['passed'] else f"실패 {len(audit['failures'])}건 보존"

    def content(prefix='', main_section=False):
        def link(title, path):
            return f'[{title}]({prefix}{path})'
        lines = ['## 43. AP047 승인 근거 보완·AP064 미결정 검사와 새 세 검색 비교' if main_section else '# AP047 승인 근거와 AP064 미결정 검사 — 2026-11-18-04', '',
            '> **남은 네 작업 0/4 완료: ① 검색 오류 보완 진행 중. ② 검토 체계 범용성 검증·③ 실제 사용자 효용·④ 운영 준비 미착수. 이번 요청 100/100은 이 보완·검사·새 평가·기록 회차의 완료다.** 전체 프로젝트 비율은 완료 기준·가중치가 없어 산정하지 않는다.', '',
            '| 남은 큰 작업 | 현재 상태 |', '| --- | --- |',
            '| ① 검색 오류 보완 | 진행 중. 이번 승인 근거 보완 후에도 질문 해석·근거 연결·범위·시점·무정답 처리가 남음 |',
            '| ② 검토 체계 범용성 검증 | 미착수. 다른 아이디어 유형·역할 선택·단일 에이전트 대비 비교 |',
            '| ③ 실제 사용자 효용 | 미착수. 사용 허용된 실제 문서·질문·전체 작업 시간과 편의 검증 |',
            '| ④ 실서비스 운영 준비 | 미착수. 실제 AI 비용·장애 복구·규모·인증·배포 |', '',
            '직전03 원본을 보존하고 해당 평가를04/dev로 복사했다. 직전 dev는 body-approval-dev로 보존했다. 기존853개 시험 ID와 의미 기대값을 유지하고41개 원래 시험 파일의 지정된 경로·합성 숫자 변경만 허용했다. 이번 범위는 AP047의 승인2쌍 보완과 AP064의 미결정 검사다. 기존0.9 설계·가상 실행·P1-R 시제품 구현 완료와 위 네 후속 작업은 구분한다.', '',
            '### 원인 재현과 보완', '', notes['implementation'], '',
            '| 개발 대상 | 수정 전 | 실제 최종 결과 |', '| --- | --- | --- |']
        for row in cohort['rows']:
            source = ', '.join(str(s) for s in row['explicit_source_states']) or '추출 없음'
            linked = '같은 업무 인용 사용' if row['same_business_recalled'] else row['stage']
            lines.append(f"| {row['task_id']}/{row['doc_id']}/{row['evidence_id']} | 본문 관찰 누락 | {source}; {linked} |")
        lines += ['', notes['development'], '',
            '질문 제약72개는 직전 저장 출력과 동일하다. 본문 추출, 업무 연결, 인용 상태, 전체 질문 조건 충족을 각각 기록한다. 미결정 인용을 추출해도 지시어의 업무 연결이 해결됐다는 뜻은 아니다. ' + link('실제 저장3쌍 대조', notes['cohort_path']) + ' · ' + link('개발 상세', 'DEVELOPMENT.md') + '.', '',
            '### 새 평가 자료와 동일 실행 조건', '',
            '문서36개(AQ001–AQ036), 질문72개(AR001–AR072), 업무묶음6개·소유자3명이다. 정답 있음60개와 없음12개로 구성했다. 원문·메타데이터·질문 작성과 독립 정답 검토를 분리했다. 메타데이터 작성자는 원문만 읽었고 독립 첫 정답 검토자는 task_id·actor·query3필드와 원문만 읽었다. 질문 ID는 seed2026111804로 작성 단계에서 섞었다.', '',
            notes['qa'], '',
            '코드 고정 → root 최초 새 내용 열람·PDF 생성/추출 확인 → 입력 고정 → 본문·기존 메타데이터·개선 검색 각1회 → 원출력 고정 → 저장 결과 감사 순서다. 세 방식의 문서·질문·소유자·시계·할당량·순환 실행 순서는 같다. 서비스 실행 중 실시간 AI 호출은0회이며 별도 작성한 고정 메타데이터를 재생했다. 접근 분리는 지침과 기록으로 관리했으며 운영체제의 강제 열람 차단은 아니다.', '',
            '### 새 자료의 세 검색 결과', '',
            '| 검색 방식 | 첫 결과 정답 | 상위 3개 정답 | 평균 역순위 | 무정답 오탐 |',
            '| --- | ---: | ---: | ---: | ---: |']
        for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
            v, total, empty = held['arms'][arm], held['answerable_total'], held['unanswerable_total']
            lines.append(f"| {label} | {v['hit1_correct']}/{total} ({100*v['hit1_correct']/total:.2f}%) | {v['hit3_correct']}/{total} | {v['mrr']:.6f} | {v['false_positive']}/{empty} |")
        recall = audit['holdout']['state_reference_recall']
        sem = held['semantic_diagnostics']
        lines += ['', '평균 역순위는 첫 정답이 앞설수록 높은 지표다. 새 자료의 개선 검색은 누적된 개선 방식 전체이며, 기존 메타데이터 대비 차이 전체를 이번 AP047 수정의 효과로 귀속하지 않는다. 이번 패치의 직접 비교는 같은 개발 자료의 전후 결과다.', '',
            f"질문 형식·요구 상태 일치는 {sem['form_correct']}/{sem['form_total']}다. 정답 문서의 업무·상태 속성·명시 범위까지 확인한 근거 회수는 {recall['recalled_claims']}/{recall['reference_claims']}, 인용 상태 검증은 {recall['state_verified_claims']}/{recall['reference_claims']}다. 이 분모는 질문/근거 쌍 수이며 전체 원문 근거 수와 다르다.", '',
            notes['fresh_cases'], '',
            '계산·형식 검사 통과와 원문의 의미를 정확히 이해한 결과를 구분한다. ' + link('전수 순위', 'reports/holdout-query-results.md') + ' · ' + link('근거 단계별 진단', 'reports/holdout-scope-results.md') + ' · ' + link('독립 의미 검토', 'reports/post-evaluation-semantic-review.md') + '.', '',
            '### 시험·감사·원본 보존', '',
            f"최종 실제 검색 시험 {tests['passed']}/{tests['executed']}, 서비스 시험 {service['passed']}/{service['executed']}이다. 기존853개와 신규{tests['executed']-853}개로 구성된다. 시험 선택본은 실제 {selection['source_run']} 원출력의 동일 바이트 복사이며 추가 실행으로 세지 않았다.", '',
            notes['tests'], '',
            f"실제 저장 결과 감사는1회 수행해 {audit['checks']:,}개 검사, {verdict}였다. 기존 핵심 판정 함수19개를 유지하고 감사 준비 시험61개를 먼저 통과했다. 감사 중 서비스·검색·서비스 점수 계산 호출은0회다. 감사 전후 저장 파일 {audit['saved_file_snapshot']['before_count']:,}개의 스냅샷이 동일하다.", '',
            f"기존 파일 {audit['counts']['prior_files']:,}개의 경로·크기·해시를 대조했다. 보호 코드 {len(read(ROOT/'code-manifest.json')['files'])}개, 새 입력 {len(read(ROOT/'holdout-manifest.json')['files'])}개, 원출력 {len(read(ROOT/'reports/raw-output-manifest.json')['files'])}개를 고정했다. 주 문서1–42절과 이전 변경 이력은 보존하고43절 및 상단 진행 상태를 추가했다.", '',
            '실패 시험·후보·검토 기록을 보존한다. 새 평가 결과를 본 뒤 구현·자료·정답을 바꾸거나 성공할 때까지 재평가하지 않았다. ' + link('감사 상세', 'POST-RUN-AUDIT.md') + ' · ' + link('최종 보존·링크 확인', 'reports/delivery-verification-01.json') + ' · ' + link('보고 수치 확인', 'reports/report-numbers-check-01.json') + '.', '',
            '### 남은 보완점', '', notes['remaining'], '',
            '네 큰 작업의 나머지 세 항목은 이번 합성 자료 실험으로 완료 처리하지 않는다. ' + link('네 작업 범위의 기존 기록', 'reports/four-workstreams-source.md') + '.', '']
        return '\n'.join(lines)

    write(ROOT / 'README.md', content())
    write(ROOT / 'reports/main-section43.md', content('ai-review-runs/2026-11-18-04/', True))
    post = ['# 실제 저장 결과 감사1회', '',
        f"검사 {audit['checks']:,}개, {verdict}. 기존 핵심19함수와 감사 준비61개 시험을 유지했다. 수치 재계산·주석 대조·출처 보존의 검증이며 일반적인 의미 이해나 사용자 효용의 증명이 아니다.", '',
        f"검색/서비스/점수 재실행0회. 감사 전후 스냅샷 {audit['saved_file_snapshot']['before_count']:,}개 동일. 기존 원본 {audit['counts']['prior_files']:,}개 보존.", '',
        '- [실제 감사](reports/post-run-audit-01.json)',
        '- [감사 준비](reports/post-run-audit-preparation-01.json)',
        '- [기준853개 출처](reports/baseline-execution-provenance.json)',
        '- [기계적 이관 검증](reports/audit-migration.json)',
        '- [정확한 감사 참조](reports/audit-final-reference.json)',
        '- [추가 시험 의존성](reports/test-support-final-reference.json)',
        '- [독립 의미 검토](reports/post-evaluation-semantic-review.md)', '',
        '동적 preparation_path/sha256과 명세 검토의 하위 폴더 참조, 실제 시험 선택 경로를 사용한다. 한 번의 평가와 한 번의 실제 감사 이후 결과를 소급 변경하지 않았다.']
    write(ROOT / 'POST-RUN-AUDIT.md', '\n'.join(post))
    development = ['# 개발 전환·원인 재현·후보 검증', '',
        '> 네 작업0/4 완료 중 첫 검색 오류 보완의 일부다. 아래 개발 실행은 새 평가 각1회와 구분한다.', '',
        '직전03/holdout의 bundle과 annotations를04/dev로 바이트 그대로 복사했다. 이전 dev는 body-approval-dev로 보존했다. 기존853개 ID를 새 폴더에서 실행했고, 기존41개 시험 파일은 선언된 fixture 경로·감사 합성 수치 외 의미 기대값을 유지했다.', '',
        notes['implementation'], '', notes['development'], '',
        '### RED/GREEN 및 기존 대조 시험 원기록', '',
        '| 실행 | 메서드 수 | 통과 메서드 | 실패 단정 | 실행 오류 |', '| --- | ---: | ---: | ---: | ---: |']
    for folder in sorted((ROOT / 'reports').glob('approval-detail-*')):
        path = folder / 'result.json'
        if folder.is_dir() and path.is_file():
            r = read(path)
            development.append(f"| [{folder.name}](reports/{folder.name}/result.json) | {r['executed']} | {r['passed']} | {len(r['failures'])} | {len(r['errors'])} |")
    development += ['', '한 메서드에 여러 하위 대조 단정이 있으므로 실패 단정 수와 실패 메서드 수는 다를 수 있다. 각 실패 원출력·당시 소스를 보존했다.', '',
        '### 전체 후보 실행', '', '| 후보 전체 시험 | 실행/통과 | 성공 |', '| --- | ---: | --- |']
    for folder in sorted((ROOT / 'reports').glob('full-tests-*')):
        r = read(folder / 'result.json')
        development.append(f"| [{folder.name}](reports/{folder.name}/result.json) | {r['executed']}/{r['passed']} | {r['success']} |")
    development += ['', notes['tests'], '',
        f"최종 개발 실행은 [{seal['development_run']}]({seal['development_run']}/summary.json), 서비스61개는 [{seal['regression_run']}]({seal['regression_run']}/result.json), 실제 전체 시험은 [{selection['source_run']}]({selection['source_run']}/result.json)이다. 선택본 생성은 새 실행이 아니다.", '',
        '- [수정 전3쌍 진단](reports/approval-detail-before.json)',
        f"- [실제 저장 출력3쌍 비교]({notes['cohort_path']})",
        '- [기준853개 실행 출처](reports/baseline-execution-provenance.json)',
        '- [기계적 이관 검증](reports/audit-migration.json)',
        '- [추가 테스트 의존성 봉인](reports/test-support-final-reference.json)',
        '- [최종 코드 검토](reports/code-final-review.json)', '',
        '### 재현 위치와 한계', '',
        '이 실행 폴더에서 기존 Python ../2026-11-11-06/p1r-service/.venv/Scripts/python.exe를 사용했다. -B -X utf8 및 PYTHONDONTWRITEBYTECODE=1을 지정했다. 서비스61개 시험만 service 폴더에서 실행한다. 이미 사용한 결과 경로를 덮어쓰지 않으며 holdout-attempt.json이 있어 새 평가를 재실행하지 않는다.', '',
        '```powershell', "$env:PYTHONDONTWRITEBYTECODE='1'",
        "& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/reproduction-tests-01", '```', '',
        '위 명령은 시험 코드 실행이며 새 평가 자료로 검색을 다시 하는 명령이 아니다. 이번 실행 이후 발견한 새 의미 실패는 코드에 소급 반영하지 않고 README의 남은 보완점에 기록했다.']
    write(ROOT / 'DEVELOPMENT.md', '\n'.join(development))
    print({'documents_written': 4, 'audit_passed': audit['passed']})

if __name__ == '__main__':
    main()
