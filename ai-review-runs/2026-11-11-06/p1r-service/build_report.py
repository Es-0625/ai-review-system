"""Assemble measured results and append the authorized MD record after verification."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parents[2]
BUNDLE = ROOT.parent / 'bundle'
PREFIX = 'ai-review-runs/2026-11-11-06/p1r-service'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--unit-run', default='unittest-01')
    parser.add_argument('--smoke-run', default='smoke-01')
    args = parser.parse_args()
    unit_path = ROOT / 'reports' / args.unit_run
    acceptance = unit_path / 'acceptance'
    smoke_path = ROOT / 'reports' / args.smoke_run
    unit = read(unit_path / 'result.json')
    grouped = read(acceptance / 'summary.json')
    metrics = read(acceptance / 'metrics.json')
    smoke = read(smoke_path / 'result.json')
    environment = read(ROOT / 'reports/environment.json')
    input_result = read(ROOT / 'reports/input-validation.json')
    assert unit['failed'] == unit['skipped'] == 0 and unit['executed'] == unit['passed']
    assert grouped['failed'] == grouped['skipped'] == 0 and grouped['executed'] == grouped['passed'] == 35
    assert smoke['passed'] and input_result['pass']
    # Recompute headline numbers from the actual per-item records.
    queries = read(acceptance / 'retrieval.json')
    extraction = read(acceptance / 'extraction.json')
    assert len(queries) == 72 and len(extraction) == 120
    assert sum(q['correct'] for q in queries) == metrics['retrieval']['correct']
    for name, samples in [('query', queries), ('ingest_to_ready', extraction)]:
        row = next(m for m in metrics['latency'] if m['metric'] == name)
        durations = sorted(s['elapsed_ms'] for s in samples)
        assert durations[math.ceil(.95 * len(durations)) - 1] == row['p95_ms']
    assert metrics['extraction']['passed'] == 120 and metrics['extraction']['failed_attempts'] == 0
    assert metrics['unsupported']['passed'] == 12 and metrics['updates']['passed'] == 24
    assert metrics['recorded_replay']['passed'] == 120 and metrics['recorded_replay']['keys_match']
    for name in ('service-spec-rereview.md', 'harness-spec-rereview.md', 'harness-boundary-evidence.md', 'quality-review.md', 'quality-rereview.md'):
        assert (ROOT / 'reports' / name).is_file(), f'missing review: {name}'
    preserve = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'preserve.py')], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    assert preserve.returncode == 0, preserve.stdout + preserve.stderr
    preservation = read(ROOT / 'reports/preservation.json')
    scenario_rows = read(acceptance / 'scenario-summary.json')
    assert len(scenario_rows) == 16 and all(s['passed'] for s in scenario_rows)
    unit_rel = unit_path.relative_to(ROOT).as_posix()
    acceptance_rel = acceptance.relative_to(ROOT).as_posix()
    smoke_rel = smoke_path.relative_to(ROOT).as_posix()
    unverified = [
        {'item': '실제 고객 수요·사용 의향', 'value': None, 'reason': '합성 계정과 문서만 사용했다.'},
        {'item': '사람의 문서 정리·검색 작업 시간 절감', 'value': None, 'reason': '사람 대상 전후 비교를 수행하지 않았다.'},
        {'item': '실시간 AI 추론 품질·지연·비용', 'value': None, 'reason': '작성된 메타데이터 응답을 재생하는 provider다.'},
        {'item': '실제 운영 원가·예약·사업성', 'value': None, 'reason': '프로그램 로컬 시험으로 측정할 수 없다.'},
        {'item': '실제 문서에서의 추가 검색 효용', 'value': None, 'reason': '이번 과제는 본문만 검색해도 72/72다.'},
        {'item': '강제 종료·전원 차단 중 파일/DB 내구성', 'value': None, 'reason': '정상 예외의 파일 롤백은 검증했지만, 삭제한 파일의 복구본은 메모리에만 있으며 영속 복구 저널이 없다.'},
        {'item': '다중 프로세스·다른 호스트·운영 보안', 'value': None, 'reason': '지정된 Windows 단일 프로세스 범위이며 고정 가상 토큰이다. 네트워크 관측도 Python 경로에 한정된다.'},
    ]
    remaining = [
        '강제 종료/전원 차단에도 파일과 DB를 함께 복구해야 한다면 영속 복구 저널을 설계하고 실제 프로세스 중단 시험을 추가한다.',
        '중복 표현·모호한 질의·비슷한 문서가 있는 별도 자료로 본문 검색 대비 메타데이터의 추가 효용을 평가한다.',
        '실제 사용자 작업 시간·수요·원가 및 실시간 AI 연결은 별도 입력·수집 계획으로 검증한다.',
        '다른 호스트 재현과 큰 보관량에서 메모리/디스크 실패·롤백 성능은 추가 시험이 필요하다.',
    ]
    commands = [
        {'command': 'python -m venv .venv', 'cwd': str(ROOT), 'exit_code': 0, 'output_file': 'reports/environment.json'},
        {'command': environment['installation']['command'], 'cwd': str(ROOT), 'exit_code': 0, 'output_file': 'reports/environment.json'},
        {'command': '.venv/Scripts/python.exe -I -X utf8 ../bundle/verify-bundle.py --output ./reports/input-validation.json', 'cwd': str(ROOT), 'exit_code': 0, 'output_file': 'reports/input-validation.json'},
        {'command': subprocess.list2cmdline(unit['command']), 'cwd': unit['cwd'], 'exit_code': unit['exit_code'], 'output_file': f'{unit_rel}/unittest.log'},
        {'command': smoke['command'], 'cwd': smoke['cwd'], 'exit_code': smoke['exit_code'], 'output_file': f'{smoke_rel}/responses.jsonl'},
        {'command': '.venv/Scripts/python.exe -X utf8 preserve.py', 'cwd': str(ROOT), 'exit_code': preserve.returncode, 'output_file': 'reports/preservation.json'},
    ]
    suites = [
        {'suite': 'input_assets', 'executed': 17, 'passed': 17, 'failed': 0, 'skipped': 0, 'report_path': 'reports/input-validation.json'},
        {'suite': 'input_contracts', 'executed': 29, 'passed': 29, 'failed': 0, 'skipped': 0, 'report_path': 'reports/input-validation.json'},
        {'suite': 'input_s12_static', 'executed': 32, 'passed': 32, 'failed': 0, 'skipped': 0, 'report_path': 'reports/input-validation.json'},
        {'suite': 'service_unittest', **{k: unit[k] for k in ('executed', 'passed', 'failed', 'skipped')}, 'report_path': f'{unit_rel}/result.json'},
        {'suite': 'acceptance_case_groups', **{k: grouped[k] for k in ('executed', 'passed', 'failed', 'skipped')}, 'report_path': f'{acceptance_rel}/summary.json', 'counting_note': 'unittest에 포함된 실행의 세부 집계다. 테스트 수와 합산하지 않는다.'},
        {'suite': 'cli_smoke_requests', 'executed': 9, 'passed': 9, 'failed': 0, 'skipped': 0, 'report_path': f'{smoke_rel}/result.json'},
    ]
    sources = sorted(p for directory in ('doc_service', 'tests') for p in (ROOT / directory).glob('*.py'))
    sources += [ROOT / name for name in ('acceptance.py', 'run_tests.py', 'run_smoke.py')]
    code_manifest = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p), 'bytes': p.stat().st_size} for p in sources]
    write(ROOT / 'reports/implementation-source-manifest.json', code_manifest)
    report = {
        'input': {'case_id': 'DOC-203', 'context_version': 4, 'prompt_id': 'P1-R-implementation-1', 'bundle_manifest_sha256': environment['bundle_manifest_sha256']},
        'implementation_status': 'complete',
        'completion_scope': '제공된 고정 합성 계정/PDF, 오프라인 Windows 단일 프로세스와 명시된 예외 복구 범위의 시제품 구현·시험',
        'commands': commands, 'tests': suites,
        'retrieval': {**metrics['retrieval'], 'per_task_result_path': f'{acceptance_rel}/retrieval.json'},
        'latency': metrics['latency'], 'extraction': metrics['extraction'], 'unsupported': metrics['unsupported'],
        'metadata': metrics['metadata'], 'recorded_replay': metrics['recorded_replay'], 'updates': metrics['updates'],
        'body_only_contrast': metrics['body_only_contrast'],
        'scenario_results': [{'id': s['id'], 'status': 'passed' if s['passed'] else 'failed', 'evidence': [f'{acceptance_rel}/{p}' for p in s['evidence']]} for s in scenario_rows]
                            + [{'id': r['id'], 'status': 'passed' if r['passed'] else 'failed', 'evidence': [f"{acceptance_rel}/{r['id']}.json"]} for r in grouped['results'] if r['id'] != 'corpus' and (not r['id'].startswith('S') or '-' in r['id'])],
        'synthetic_reference': {'case': 'C v4 authored fixtures, gold and recorded_ai_response', 'past_retrieval_counts': [58, 64, 70],
                                'past_counts_used_as_runtime_output': False, 'live_ai': False, 'new_c_v4_review_pipeline_run': False,
                                'historical_ready_true_scope': 'C v3, not a new C v4 decision'},
        'unverified': unverified, 'remaining': remaining, 'preservation': preservation,
        'development_failures': {'initial_spec_findings': 'reports/service-spec-review.md', 'initial_reproductions': ['reports/spec-review-repro.json', 'reports/spec-review-atomicity.json'],
                                 'spec_resolution': 'reports/service-spec-rereview.md', 'initial_harness_findings': 'reports/harness-spec-review.md',
                                 'harness_resolution': ['reports/harness-spec-rereview.md', 'reports/harness-boundary-evidence.md'],
                                 'red_logs_preserved': [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / 'reports').glob('*red*.txt'))]},
        'quality_review': {'initial': 'reports/quality-review.md', 'resolution': 'reports/quality-rereview.md'},
    }
    write(ROOT / 'reports/implementation-result.json', report)
    query_ms, ingest_ms = (next(m['p95_ms'] for m in metrics['latency'] if m['metric'] == name) for name in ('query', 'ingest_to_ready'))
    summary = fr'''# P1-R 로컬 문서 정리 시제품

C v4 최종 구현 프롬프트로 실제 구현하고 로컬 시험을 마쳤다. 고정 합성 계정 P01–P12와 제공 PDF를 다루는 **오프라인 JSON-lines 명령줄 서비스**다. AI 메타데이터는 기록 응답을 재생하며 실시간 모델 호출은 없다. 기존 입력 묶음·ZIP·검토 원본은 그대로 보존했다.

## 실제 결과

| 확인 | 결과 |
|---|---|
| 전체 unittest | {unit['passed']}/{unit['executed']}, 실패·건너뜀 0 |
| 수용 검사 묶음 | 35/35; 전체 unittest에 포함된 상세 집계 |
| 접근·복구 | S01–S16 모두 통과; 상세 접근 4개·취소/만료 20개 순서의 원래 요청 115개와 추가 대조 실행 |
| PDF 추출·실제 원문 바이트 | 120/120 |
| 미지원 스캔·암호화 거부 | 12/12; 비PDF·빈/부분 추출·크기/쪽수 경계는 별도 회귀 검사 |
| 기록 응답 재생 일치 | 120/120; 없는 버전 키는 REPLAY_ENTRY_MISSING |
| 제목·분류·태그 gold 일치 | 114/120 (95%), 114/120 (95%), 112/120 (93.33%) |
| 검색 | {metrics['retrieval']['correct']}/72 (100%); 문턱 69/72 |
| 수정·조회·색인 반영 | 24/24, 각각 10초 이내 |
| 검색 p95 | {query_ms:.4f}ms / 2000ms, N=72·69번째 값 |
| 등록→명시적 처리 ready p95 | {ingest_ms:.4f}ms / 5000ms, N=120·114번째 값 |
| 실제 CLI 사용 예 | 9/9; 재시작 후 데이터 유지도 unittest에서 확인 |
| 과거 파일 보존 | {preservation['checked']:,}개 SHA-256 일치 |

측정 환경은 Windows x64, CPython 3.12.10, PyMuPDF 1.28.2다. 지연은 실제 단조 시계로 측정했고 요청/응답 기록 시간을 포함한다. 등록 측정은 ingest 시작부터 별도 process의 ready 응답까지이며 인터프리터 시작 시간은 제외한다. 모든 대상 표본을 포함했고 실패 시도는 0이었다. **본문만 같은 방식으로 검색해도 72/72**여서 이 자료로 메타데이터의 추가 효용을 입증할 수 없다. 메타데이터 정확도는 제공 기록 응답의 gold 비교 결과이며 실시간 AI 평가가 아니다.

[전체 결과 JSON](reports/implementation-result.json), [시험 로그]({unit_rel}/unittest.log), [실제 측정]({acceptance_rel}/metrics.json), [질의별 결과]({acceptance_rel}/retrieval.json), [CLI 원본 요청]({smoke_rel}/requests.jsonl)·[응답]({smoke_rel}/responses.jsonl)을 함께 확인한다. 입력 사전 검사 17/17·29/29·32/32는 [별도 보고](reports/input-validation.json)이며 서비스 시험 결과와 합산하지 않는다.

## 실행

현재 서비스 폴더에 전용 `.venv`가 설치되어 있다. 아래 PowerShell은 이 서비스 폴더에서 실행한다. `run_smoke.py`가 제공 요청을 UTF-8 bytes로 전달하고 새 상태·보고 디렉터리를 만든다. 같은 이름의 보고 폴더가 있으면 새 이름을 사용한다.

```powershell
Set-Location -LiteralPath '{ROOT}'
& '.\.venv\Scripts\python.exe' -X utf8 run_smoke.py --output reports/manual-smoke-01
& '.\.venv\Scripts\python.exe' -X utf8 run_tests.py --output reports/manual-tests-01
```

직접 JSON 한 줄씩 입력하려면 다음과 같이 실행한다. `.state-interactive-01`은 사용자가 선택한 새 상태 경로이며 입력 묶음 경로를 상태 경로로 지정할 수 없다.

```powershell
& '.\.venv\Scripts\python.exe' -X utf8 -m doc_service --assets '../bundle/assets' --state-dir './.state-interactive-01' --provider recorded --clock '2026-11-11T00:00:00Z'
```

```json
{{"request_id":"demo-ingest","token":"synthetic-P01-token","op":"ingest","args":{{"path":"assets/pdf/D001.pdf","client_document_id":"D001"}}}}
{{"request_id":"demo-process","token":"synthetic-P01-token","op":"process","args":{{"doc_id":"D001","expected_version":1}}}}
{{"request_id":"demo-search","token":"synthetic-P01-token","op":"search","args":{{"query":"프로젝트001"}}}}
```

처음 등록은 received/v1이며 process 후 ready/v1이 된다. 가상 토큰은 P01–P12, 관리자 토큰은 tick/revoke 전용이다. 실제 인증 서비스가 아니다. 일반 오류는 JSON의 `ok=false`, 잘못된 envelope/UTF-8/시작 설정은 문서 내용 없는 진단과 종료 코드 2다.

다른 폴더/호스트에서 준비하려면 서비스 소스와 C v4 `bundle`을 형제 폴더로 함께 배치하고 CPython 3.12.10 Windows x64를 먼저 설치한다. 새 가상 환경에 다음처럼 오프라인 설치한다. 다른 호스트에서의 실제 재현은 아직 시험하지 않았다.

```powershell
python -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install --no-index --no-deps --require-hashes --find-links '../bundle/wheels' -r '../bundle/requirements-lock.txt'
& '.\.venv\Scripts\python.exe' -I -X utf8 '../bundle/verify-bundle.py' --output './reports/new-input-validation.json'
```

## 구현 연결

- `doc_service/__main__.py` → `dispatcher.py`: 같은 경로로 JSON-lines와 시험 요청을 처리한다. 공개 op는 ingest/get/list/process/search/edit/undo/delete/undelete/backup/restore/tick/revoke다.
- `repository.py`, `auth.py`: SQLite 소유권·요청 성공 이력·원문 blob·가상 토큰 회수와 경로 경계를 관리한다. 등록 100개/월, 검색 1000회/월, 보관 원문 500MiB가 기본 한도다. 월은 주입 UTC 달력 월이며 백업 사용량은 별도다.
- `ingest.py`, `extract.py`, `provider.py`, `jobs.py`, `search.py`: 원문 등록→PDF 추출→정확한 문서/버전의 기록 응답→ready 색인. 금 표준 정답을 provider로 사용하지 않는다.
- `lifecycle.py`, `recovery.py`: 수정·단일 취소, 삭제·삭제 취소, 30일 원문/24시간 삭제/7일 백업·수정 취소 경계, 현재 삭제·회수 원장을 우선하는 계정 복원이다. 복원은 시계·원래 등록 시각을 되돌리지 않고 새 버전을 만든다.
- S12는 실제 최초 완료 봉투를 복사하고 정상 커밋한 뒤 편집한다. 같은 완료 함수에 옛 봉투를 두 번 전달해 `stale_ignored`와 전체 상태 불변을 확인했다. 같은 버전의 중복은 `duplicate_ignored`다.

시험 전용 훅은 `Service.hooks`로 실제 경계에 연결한다. `ingest_after_staging`, `provider_before`, `index_before`, `completion_observer`, `restore_before_promote`를 사용하며 공개 op/args로 노출하지 않는다. 테스트가 권한·취소·완료 결과를 대신 결정하지 않는다.

구현 선택: 소유자 필드가 없는 12개 미지원 시험 파일은 시험용 P01에만 허용했다. 지원 문서의 소유권은 원래 allowlist를 그대로 사용한다. 같은 허용 PDF를 새 client ID로 등록하면 실제 문서 ID는 새 UUID이며, 이 UUID의 기록 provider 항목은 없으므로 처리 시 fallback 없이 실패한다. 기존 성공 요청의 응답 내용이 삭제로 지워져도 성공 여부와 내용 없는 처리 영수증은 남아 재실행을 막는다.

## 발견하고 수정한 문제

1. 삭제로 응답 내용이 지워진 성공 요청을 재실행하던 오류: 성공 표시와 내용 없는 처리 영수증을 따로 보관해 복원 재적용·만료 문서 재등록을 막았다.
2. 파일 삭제 실패 후 DB가 이미 커밋되던 오류: 파일 정리를 커밋 전에 수행하고 예외 시 삭제한 bytes/모드와 DB를 함께 복구한다. 실제 읽기 전용 파일로 다중 파일 롤백과 재시도를 검증했다.
3. 상태 폴더의 junction/심볼릭 링크를 통한 루트 밖 쓰기: 실제 파일 접근 경계에서 중간 경로까지 검사한다.
4. 잘못된 UTF-8이 traceback·코드 1로 끝나던 오류: 입력 디코딩을 처리 범위 안으로 옮겨 코드 2로 정리했다.
5. JSON escape로 들어온 잘못된 유니코드가 응답 출력에서 예외를 일으키던 오류: 문자열 값과 키의 유니코드 유효성을 먼저 검사한다. 한글·정상 이모지 대조도 시험한다.

[초기 명세 검토](reports/service-spec-review.md)와 [재검토](reports/service-spec-rereview.md), [초기 품질 검토](reports/quality-review.md)·[품질 재검토](reports/quality-rereview.md)를 남겼다. 초기 재현 스크립트의 종료 코드 0은 **결함 재현에 성공했다는 의미**이며 서비스 통과가 아니다. 원래 실패 JSON과 RED 로그를 삭제하지 않았다. 시험 자체의 누락도 [초기 검토](reports/harness-spec-review.md)·[보완 검토](reports/harness-spec-rereview.md)·[경계 실행 근거](reports/harness-boundary-evidence.md)에 기록했다. 실제 bytes·기록 응답의 오답 보존·삭제 파일 제거·변경 단어 검색·실패 전후 상태·중간 증거 보존을 강화했다.

## 남은 범위

정상 예외의 롤백과 주어진 실패 주입은 검증했다. 그러나 파일 복구본은 메모리에만 있어, 파일 삭제와 DB 커밋 사이에 프로세스가 강제 종료되거나 전원이 끊기면 일관성을 보장하지 않는다. 이 요구가 생기면 영속 복구 저널과 실제 강제 종료 시험이 먼저 필요하다. 큰 보관량의 롤백 메모리/디스크 부하도 미측정이다.

실제 사용자 수요·작업 시간, 실시간 AI 품질/원가, 애매한 실제 문서에서의 효용, 다중 프로세스·공개 배포·운영 보안은 확인하지 않았다. 네트워크 0회는 실제 서비스 경로의 Python socket/DNS 계측 결과이며 OS 격리 검증이 아니다. 다음 시험에는 비슷한 문서·중복 표현·애매한 질의를 포함해 본문 검색 대비 차이를 먼저 확인하는 것이 적절하다.

C v3의 과거 ‘구현 준비 true’, C v4 입력 묶음 검사, 이번 서비스 시험 통과는 서로 다른 결과다. C v4 조정·여섯 검토 에이전트의 전체 판단을 새로 실행한 것은 아니다.
'''
    (ROOT / 'README.md').write_text(summary, encoding='utf-8')
    section = f'''## 29. C v4 프롬프트로 P1-R 로컬 시제품 실제 구현·검증

2026-11-11, Asia/Seoul. 사용자 요청에 따라 [최종 구현 프롬프트](ai-review-runs/2026-11-11-06/bundle/implementation-prompt.md)와 변경하지 않은 C v4 자료를 사용해 별도 `p1r-service` 폴더에 실제 서비스를 구현했다. [서비스 안내]({PREFIX}/README.md)와 [기계 판독 결과]({PREFIX}/reports/implementation-result.json)에 코드·재현 명령·실측·남은 범위를 연결했다. 기존 검토 시스템 0.9 규약이나 C v4 입력을 수정하지 않았다.

### 실제 구현 범위

Windows 단일 프로세스의 오프라인 JSON-lines CLI다. 13개 공개 명령으로 등록·명시적 처리·조회/목록/검색·수정/단일 취소·삭제/삭제 취소·백업/복원·주입 시계·토큰 회수를 구현했다. SQLite 소유권/버전/이력, 계정별 불변 원문, 실제 PDF 추출, `(doc_id,version)`별 기록 metadata provider, ready 문서 색인을 연결했다. 원래 등록 기한·삭제 원장·회수 토큰·현재 시계는 복원으로 되돌리지 않는다.

C v3의 구현 준비 true는 과거 판단이고, C v4 입력 검사는 인계 자료의 정합성이다. 이번에는 실제 코드·요청·저장 상태를 시험했다. **C v4의 새 조정·6개 검토 전체 실행이나 실시간 AI 연결을 수행했다는 뜻은 아니다.**

### 검증·측정 결과

| 구분 | 실제 결과 |
|---|---|
| 입력 검사 | 자료 17/17·계약 29/29·정적 S12 32/32; 서비스 검사와 별도 |
| 전체 unittest | {unit['passed']}/{unit['executed']}; 실패·건너뜀 0 |
| 수용 검사 묶음 | 35/35; 위 unittest에 포함된 상세 집계 |
| 접근·복구 | S01–S16 통과, 상세 접근 4개·취소/만료 20개와 S12 실행 |
| 추출·원문 bytes/name/hash | 120/120 |
| 미지원 문서 | 12/12 거부; 비PDF·빈/부분 추출·쪽수/bytes 경계는 별도 회귀 |
| 기록 응답 일치 | 120/120; 없는 버전의 fallback 금지 확인 |
| 제목·분류·태그 정확도 | 114/120·114/120·112/120, 각각 95%·95%·93.33% |
| 실제 검색 | {metrics['retrieval']['correct']}/72, 100%; 수용 문턱 69/72 |
| 실제 수정·조회·색인 반영 | 24/24, 모두 10초 이내 |
| 검색 p95 | {query_ms:.4f}ms, N=72·69번째 값; 문턱 2000ms |
| 등록→ready p95 | {ingest_ms:.4f}ms, N=120·114번째 값; 문턱 5000ms |
| CLI 예시 | 9/9; 실제 원본 요청/응답과 저장 PDF 확인 |

측정은 CPython 3.12.10/PyMuPDF 1.28.2의 새 오프라인 venv에서 수행했다. 지연은 실제 단조 시계, nearest-rank `ceil(0.95*N)`로 계산했다. 등록은 ingest 시작부터 별도 process ready 응답까지이며 인터프리터 시작은 제외한다. 기록 입출력 비용은 포함하고 실패 표본을 제거하지 않았다. [전체 시험]({PREFIX}/{unit_rel}/result.json), [상세 수용 검사]({PREFIX}/{acceptance_rel}/summary.json), [측정 원자료]({PREFIX}/{acceptance_rel}/metrics.json), [CLI 기록]({PREFIX}/{smoke_rel}/result.json)에 근거가 있다.

**같은 기본 엔진으로 본문만 검색해도 72/72였다.** 제공 문서의 고유 식별 단서가 검색을 쉽게 하므로 이번 성공률은 AI 메타데이터의 추가 효용을 입증하지 않는다. 기록 응답의 실제 오분류는 그대로 유지하여 gold와 비교했으며 실제 AI 추론 성능으로 해석하지 않는다. 과거 합성 58/72·64/72·70/72를 서비스 반환값으로 복사하지 않았다.

### 검토에서 발견한 오류와 보완

초기 수용 검사는 통과했지만 독립 명세 검토에서 네 오류를 실제 재현했다. 삭제로 캐시 응답을 지운 뒤 성공한 복원/등록이 재실행되는 문제, 복원 중 파일 삭제 실패가 DB 커밋 이후 발생하는 문제, 상태 폴더 junction을 통한 외부 경로 쓰기, 잘못된 UTF-8이 코드 1/traceback으로 끝나는 문제였다.

성공 이력과 내용 없는 영수증을 분리했고 파일 삭제를 DB 커밋 전으로 옮겨 예외 시 bytes/모드와 DB를 복구한다. 실제 읽기 전용 파일로 앞선 삭제까지 되돌리고 재시도하는 것을 확인했다. 경로 중간 요소의 junction/링크 검사와 입력 디코딩 경계도 보완했다. 최종 품질 검토에서는 JSON escape의 잘못된 유니코드가 응답 출력을 중단시키는 다섯 번째 오류를 추가 재현하여 입력 값·키 검사로 수정했고, 정상 한글/이모지 대조를 확인했다. [초기 실패]({PREFIX}/reports/service-spec-review.md)·[수정 재검증]({PREFIX}/reports/service-spec-rereview.md)·[초기 품질 검토]({PREFIX}/reports/quality-review.md)·[품질 재검토]({PREFIX}/reports/quality-rereview.md)를 보존했다.

시험 코드에서도 일곱 보완 항목을 발견했다. 저장된 해시 필드만 믿지 않고 원문 bytes를 직접 비교하고, gold 일치와 기록 응답 그대로의 재생을 분리했다. 만료 파일의 실제 제거, 변경 전에는 없던 단어의 검색, 복원/취소 뒤 추가·제거 단어의 색인, 정확한 10쪽·5MiB 양성 경계를 검사한다. 예외·실패 요청과 중간 측정·S12 완료 봉투·실패 상태는 임시 저장소 정리 전에 남긴다. [시험 검토]({PREFIX}/reports/harness-spec-review.md)와 후속 증거를 함께 보존했다.

### 보존과 남은 보완점

이전 실행 파일 {preservation['checked']:,}개의 SHA-256이 모두 일치한다. 변경 전 주 MD는 [사본]({PREFIX}/reports/main-before.md)에 있고, C v4 bundle/ZIP/과거 에이전트 원본은 수정하지 않았다. 새 코드·상태·보고서는 별도 서비스 폴더에만 작성했다. [보존 검사]({PREFIX}/reports/preservation.json)와 [검증한 소스 원장]({PREFIX}/reports/implementation-source-manifest.json)을 남겼다. 개발 RED 로그와 최초 결함 재현도 지우지 않았다.

남은 중요 한계는 **강제 종료·전원 차단 중 파일/DB 내구성**이다. 현재 파일 롤백은 메모리 복구본으로 정상 예외를 처리하며 영속 복구 저널이 없다. 파일 삭제와 DB 커밋 사이의 강제 종료는 일관성을 보장하지 않으므로 이 요구가 필요하면 저널과 실제 프로세스 중단 시험을 추가해야 한다. 대용량 롤백의 메모리/디스크 부하, 다른 호스트·다중 프로세스·운영 보안도 미검증이다.

다음 효용 검증은 비슷한 문서·중복 표현·모호한 질의를 갖춘 별도 자료에서 본문 검색과 메타데이터 검색을 비교하는 작업이다. 실제 수요·사람 작업 시간·실시간 AI 품질/원가도 별도로 측정해야 한다. **이번 범위의 고정 합성 입력을 위한 로컬 시제품 구현·시험은 완료했으며 실제 서비스 출시나 현실 효용 검증 완료를 뜻하지 않는다.**

'''
    (ROOT / 'reports/section-29.md').write_text(section, encoding='utf-8')
    before_path = ROOT / 'reports/main-before.md'
    main_path = MAIN / 'ai-review-system-design.md'
    original_bytes = before_path.read_bytes()
    assert main_path.read_bytes() == original_bytes, 'main MD changed since snapshot; do not overwrite'
    original = original_bytes.decode('utf-8').replace('\r\n', '\n')
    updated = original.replace('- 최신 확인: S05/S06', '- C v4 인계 확인: S05/S06', 1)
    marker = '\n## 1. 사용자가 제시한 방향과 설계의 상태'
    latest = f'\n- 최신 확인: C v4 최종 프롬프트로 별도 폴더에 P1-R 로컬 시제품을 구현했다. 전체 시험 {unit["passed"]}/{unit["executed"]}, 검색 72/72·추출 120/120·갱신 24/24 및 독립 오류 수정 결과는 29절에 있다. 실시간 AI·실제 효용·강제 종료 내구성의 미검증/미보장 범위는 별도 기록했다.\n'
    updated = updated.replace(marker, latest + marker, 1)
    updated = updated.replace('- 확인 범위: 개념·GitHub', '- 초기 확인 범위(0.8까지): 개념·GitHub', 1)
    progress = '\n이번 후속 요청에서는 C v4 프롬프트로 P1-R 로컬 시제품을 실제 구현하고 시험했다. 구현·실측·발견한 오류와 수정·보존·남은 내구성/현실 효용 과제는 29절과 [서비스 안내](' + PREFIX + '/README.md)에 있다. 앞선 미실행 문단은 각 당시의 기록으로 보존한다.\n\n'
    updated = updated.replace('## 12. 이 문서를 이어서 기록하는 방법', progress + '## 12. 이 문서를 이어서 기록하는 방법', 1)
    updated = updated.replace('- 상태: 0.9의 failed/unavailable', '- 이전 상태(C v4 인계 시점): 0.9의 failed/unavailable', 1)
    updated = updated.replace('- 13.2·13.5·13.7·13.8의 JSON은', '- 상태: 0.9 공통 검토 규약은 유지한다. C v4 입력에 대한 실제 로컬 시제품 구현·검증은 29절에 별도 기록했으며 C v4 모델 전체 재판정은 수행하지 않았다.\n- 13.2·13.5·13.7·13.8의 JSON은', 1)
    updated = updated.replace('실제 출력은 14–28절의 실행 기록에서', '실제 출력은 14–29절의 실행 기록에서', 1)
    updated = updated.replace('## 변경 이력', section + '\n## 변경 이력', 1)
    change = f'| 2026-11-11 | C v4 최종 프롬프트로 별도 P1-R 로컬 시제품을 구현하고 29절에 결과를 기록했다. | 전체 시험 {unit["passed"]}/{unit["executed"]}, 상세 수용 35/35·S01–S16, 실제 추출 120/120·검색 72/72·갱신 24/24·CLI 9/9. 독립 검토의 캐시 재실행·복원 원자성·경로·UTF-8 오류 수정, 기존 {preservation["checked"]:,}개 파일 보존. 기록 provider 범위이며 본문 검색도 72/72; 현실 효용·실시간 AI·강제 종료 내구성은 미검증/미보장. |\n\n'
    assert '\n\n[source-code-review]:' in updated
    updated = updated.replace('\n\n[source-code-review]:', '\n' + change + '[source-code-review]:', 1)
    main_path.write_bytes(updated.replace('\n', '\r\n').encode('utf-8'))
    write(ROOT / 'reports/main-update.json', {'before_sha256': digest(before_path), 'after_sha256': digest(main_path),
          'allowed_changes': ['current status labels/summary', 'section 11 append', 'section 13 current-status metadata', 'new section 29', 'new change-log row'],
          'section_29_sha256': digest(ROOT / 'reports/section-29.md')})
    print(json.dumps({'implementation_status': 'complete', 'unittest': unit['passed'], 'acceptance_groups': 35, 'main_document_updated': True}))

if __name__ == '__main__':
    main()
