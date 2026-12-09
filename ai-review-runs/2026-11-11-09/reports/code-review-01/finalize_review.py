"""Finalize the independently verified source review without opening held-out inputs."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from run_comparison import protected_code_files
from seal_inputs import require_complete_review


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, data):
    with path.open('x', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    now = datetime.now(timezone.utc).isoformat()
    original = ROOT / 'reports/code-review-01/independent-suite-02'
    unit = read(original / 'result.json')
    boundary = read(ROOT / 'reports/code-review-01/boundary-results-02.json')
    protocol = read(ROOT / 'reports/code-review-01/protocol-results-02.json')
    assert unit['executed'] == unit['passed'] == 79 and not unit['errors'] and not unit['failures'] and not unit['skipped']
    assert unit['code_stable_during_check']
    assert boundary['total'] == boundary['passed'] == 14 and boundary['code_stable_during_check']
    assert protocol['dev_byte_identical'] and all(protocol['legacy_functions_identical'].values())
    assert all(protocol['legacy_metric_functions_identical'].values())
    reviewed = unit['reviewed_source_sha256']
    require_complete_review(reviewed, protected_code_files())
    assert all(reviewed[path] == digest for path, digest in boundary['reviewed_source_sha256'].items())
    assert not (ROOT / 'reports/holdout-first-open.json').exists(), 'Review must precede opening held-out content'
    assert not (ROOT / 'code-manifest.json').exists(), 'This is the initial final review before sealing'

    destination = ROOT / 'reports/new-tests-final'
    destination.mkdir(exist_ok=False)
    copies = []
    for name in ('result.json', 'stdout.txt'):
        source, target = original / name, destination / name
        with target.open('xb') as f:
            f.write(source.read_bytes())
        assert sha(source) == sha(target)
        copies.append({'source': source.relative_to(ROOT).as_posix(), 'destination': target.relative_to(ROOT).as_posix(),
                       'sha256': sha(source), 'bytes': source.stat().st_size,
                       'source_last_write_utc': datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).isoformat()})
    write(destination / 'provenance.json', {
        'copied_at_utc': now, 'rerun': False, 'byte_identical': True, 'files': copies,
        'runner': 'reports/code-review-01/run_unit_suite.py',
        'runner_sha256': sha(ROOT / 'reports/code-review-01/run_unit_suite.py'),
        'invocation': '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe -B -X utf8 reports/code-review-01/run_unit_suite.py reports/code-review-01/independent-suite-02',
        'test_execution_time_basis': 'Original stdout.txt last-write time records completion of the captured unittest output; the harness did not add a separate wall-clock field.',
        'test_output_completed_at_utc': datetime.fromtimestamp((original / 'stdout.txt').stat().st_mtime, timezone.utc).isoformat(),
        'scope': 'Same successful independent 79-test execution; no rerun or derived metric substitution.'})

    write(ROOT / 'reports/code-final-review.json', {
        'passed': True, 'known_blockers': [], 'reviewed_source_sha256': reviewed,
        'reviewed_at_utc': now, 'protected_files': len(reviewed),
        'independent_tests': {'executed': 79, 'passed': 79, 'record': 'reports/new-tests-final/result.json',
                              'original_record': 'reports/code-review-01/independent-suite-02/result.json'},
        'independent_boundaries': {'executed': 14, 'passed': 14, 'record': 'reports/code-review-01/boundary-results-02.json'},
        'preserved_initial_failures': 'reports/code-review-01/boundary-results-01.json',
        'protocol_record': 'reports/code-review-01/protocol-results-02.json',
        'reviewer_opened_09_holdout_content': False,
        'reviewer_executed_development_or_holdout_trial': False,
        'limitations': [
            'Bounded Korean surface rules; this approval does not certify all natural-language expressions.',
            'Existing time matching and scoring are retained; the review does not assert complete event chronology understanding.',
            'Semantic diagnostic totals cover supplied form labels and identified document IDs; gold supported/unavailable counters can overlap for multiple gold documents.',
            'Fresh evaluation outcome and stored-response metric recomputation are a later, separate audit.'
        ]})

    markdown = f'''# 최종 코드 검토

판정: **통과**. 확인된 차단 문제는 없다. 검토 시각은 {now}이며, 보호 파일 {len(reviewed)}개의 경로와 SHA-256은 `code-final-review.json`에 기록했다. 전체 해시 집합을 `require_complete_review`로 재확인했다.

독립 전체 검사는 **79/79 통과**, 오류·실패·건너뜀 0개다. 검사 전후 보호 파일 해시는 동일하다. 실행 원본은 `code-review-01/independent-suite-02/result.json`과 `stdout.txt`이며, `new-tests-final`은 원본과 byte 동일한 사본이다. 사본 경로·해시·시각의 근거는 `new-tests-final/provenance.json`에 남겼다. 전체 검사를 추가로 반복하지 않았다.

초기 경계 검사에서 실패했던 11개 항목을 포함한 **14/14 사례**가 동일한 독립 재현 파일로 통과했다(`code-review-01/boundary-results-02.json`). 최초 실패 원문과 당시 코드 해시도 `boundary-results-01.json`에 유지했다. 알려진 확인 질문은 inquiry 및 null 상태 요구로 판정하며, 명시된 승인·미승인·완료·미완료 요구와 문서 종류는 별도 축으로 남는다. 종류와 상태 조건이 함께 있으면 양쪽 근거를 결합한다. 다른 대상 완료 및 승인한도 같은 부분 문자열을 상태 사실로 승격하지 않는 재현 사례, 동일 대상 긍정 대조, PDF 줄바꿈 대조, unknown 보존, 기존 H040/H053 회귀를 확인했다.

같은 동작·대상과 본문 상태 근거를 연결하는 코드를 읽고, 메타데이터가 본문 상태 근거를 만들지 않는 구조를 확인했다. 기존 서비스 14개 파일 중 변경은 `search_intent.py`이며 `search_scope.py`가 추가되었다. 기존 시간 판정과 점수식 함수, 검색 평가의 evaluate/summarize 함수 AST는 이전 08과 동일하다. 개발 입력 41개 파일은 이전 08 평가 입력과 byte 동일하다(`code-review-01/protocol-results-02.json`).

비교 도구는 동일 PDF·추출문·메타데이터·query·소유자·ready/v1·limit=20을 사용하고, 6개 호출 순열과 기존 baseline 원응답 일치를 검사한다. 실행 실패도 검색 지표와 질문 성격 진단의 분모에 남는다. 의미 진단은 정답 문서의 supported/unknown/unavailable과 지정된 다른 대상의 supported를 별도로 기록한다. 여러 정답이 있는 경우 gold 지원·누락 카운터는 겹칠 수 있으므로 상호배타적 합계로 해석하지 않는다.

동결 보호는 보호 파일의 정확한 경로 집합과 해시를 모두 요구한다. 평가 시도는 exclusive 원장으로 선점하여 다른 출력 경로에서도 두 번째 시도를 막고, 입력 동결도 시도 원장 존재 시 거부한다. 해당 보호와 분모 회귀 검사는 이번 79개 검사에 포함되었다.

이 판정은 요청된 제한적 규칙 보완에 대한 코드·회귀 검토다. 범용 한국어 의미 이해나 새 평가 적중률을 보증하지 않는다. 09/holdout의 원문·질의·정답을 열지 않았고 개발/평가 비교 서비스를 실행하지 않았다. 새 평가 결과와 저장 원응답의 독립 재계산은 후속 감사 범위다.
'''
    with (ROOT / 'reports/code-final-review.md').open('x', encoding='utf8') as f:
        f.write(markdown)
    require_complete_review(reviewed, protected_code_files())
    print(json.dumps({'passed': True, 'protected_files': len(reviewed), 'independent_tests': 79,
                      'independent_boundaries': 14, 'tests_copied_without_rerun': True}, ensure_ascii=False))


if __name__ == '__main__':
    main()
