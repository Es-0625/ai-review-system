# C v4 독립 구현 자료 묶음

이 폴더는 P1-R 로컬 문서 정리 시제품의 **구현 입력과 최종 구현 프롬프트**다. 서비스 코드나 서비스 시험 통과 결과는 들어 있지 않다. DOC-203/context_version=4, 인계 자료 버전 P1-R-handoff-1이다. 기존 개정 0.9 검토 체계는 바꾸지 않았으며 이번 C v4에 새 에이전트 전체 실행은 하지 않았다.

시작 문서는 [최종 구현 프롬프트](implementation-prompt.md)다. 구현을 요청할 때 이 파일과 묶음 전체를 함께 전달한다. 이전 실행 폴더나 기존 대화가 없어도 아래 자료와 검사기를 읽을 수 있다.

## 포함 자료

| 파일/위치 | 용도 |
|---|---|
| [사례](../../../PUBLICATION.md#omitted-evidence) | 보존한 E0 수용 기준·합성 관측과 새 E5/E7/E8/E9 연결 |
| [구현 명세](../../2026-11-19-03/bundle/implementation-spec.json) · [실행 계약](../../2026-11-19-03/bundle/runtime-contract.json) | 공개 CLI, 상태·버전, 기록 provider, 환경 |
| [취소·만료 정책](../../2026-11-19-03/bundle/cancellation-retention-policy.json) | 수정/삭제 취소, 확정 필드, UTC 경계, 복원과 만료 우선순위 |
| [자료 묶음](../../2026-11-19-03/bundle/asset-bundle.json) · [파일 원장](../../../PUBLICATION.md#omitted-evidence) | 합성 PDF·gold·작성 기록과 파일 hash |
| [접근 순서](../../../PUBLICATION.md#omitted-evidence) | S05/S06의 정상·다른 계정 대조 4개 순서 |
| [정책 벡터](../../../PUBLICATION.md#omitted-evidence) | 취소·만료·복원 우선순위의 작성된 20개 시험 입력 |
| [S12](../../../PUBLICATION.md#omitted-evidence) · [시험 연결표](scenario-execution-map.md) | 기존 S12 유지 및 S01–S16의 실제 시험 연결 |
| [이전 검토 안내](../../../PUBLICATION.md#omitted-evidence) | C v3의 실제 출력 8개와 검사 보고서 원본 사본 |
| [고정 의존성](../../2026-11-19-03/bundle/requirements-lock.txt) · [wheel 출처](../../2026-11-19-03/bundle/wheel-provenance.json) | 오프라인 설치할 PyMuPDF wheel·버전·SHA-256 |
| [전체 원장](../../../PUBLICATION.md#omitted-evidence) | 원장 자체와 생성 캐시를 제외한 이 묶음 모든 파일의 hash/크기 |

새 계약/벡터는 작성된 명세이며 execution_status=not_executed다. 이전 S05/S06/S11/S13/S14/S15 observed는 합성 라벨로 승계했고 새 순서가 실행됐다는 뜻으로 사용하지 않는다. 상세 S12와 수용 기준·PDF·검색/시간/비용 자료는 유지했다.

## 정책 결정

- S05에는 category/tags와 expected_version을 전달한다. S06은 delete/undelete의 문서 인자와 restore의 계정 snapshot_name을 구분한다. 각 거부 요청에 같은 args의 소유자 성공 대조를 둔다.
- undo는 최근 자기 edit 한 건의 **편집 직전 메타데이터와 확정 필드 집합**을 새 버전으로 복원한다. 취소한 edit는 소비되며 redo·다단계 취소를 추가하지 않는다.
- 수정 7일·삭제 취소 최대 24시간·원래 문서 보관 30일·백업 7일은 각각의 사건 시각에서 계산한다. `[시작, 만료)`라서 정확한 만료 시각부터 만료된다. 삭제 취소/백업 복원이 원래 등록 시각이나 현재 권한/삭제 원장을 되돌리지 않는다.
- 초기 시계와 모든 기간은 합성 시제품을 위한 설계 값이다. 실제 조직의 보관 정책·법적 기준이라고 주장하지 않는다.

## 독립 검사 방법

필수 외부 전제는 **Windows x64 CPython 3.12.10**이다. Python 인터프리터 자체는 이 묶음에 포함하지 않는다. PyMuPDF 1.28.2 Windows wheel은 포함되며 새 가상 환경에서 인터넷 없이 설치한다. 서비스 API key, 모델 가중치, Pillow, 과거 실행 폴더는 필요하지 않다.

묶음을 공백/한글이 있는 임의 경로에 풀고 그 폴더에서 아래를 실행한다. 가상 환경과 검사 출력은 묶음 밖에 만든다.

```powershell
$bundleRoot = (Get-Location).Path
$checkRoot = Join-Path (Split-Path $bundleRoot -Parent) 'p1r-bundle-check'
python -m venv "$checkRoot/.venv"
$checkPython = Join-Path $checkRoot '.venv/Scripts/python.exe'
& $checkPython -m pip install --no-index --no-deps --require-hashes --find-links "$bundleRoot/wheels" -r "$bundleRoot/requirements-lock.txt"
& $checkPython -I -X utf8 "$bundleRoot/verify-bundle.py" --output "$checkRoot/bundle-validation.json"
```

종료 코드 0과 pass=true가 기대 결과다. 전체 원장과 환경을 먼저 확인하고, PDF/작성 기록 검사, 새 요청/정책 검사, 유지된 S12 정적 검사를 차례로 실행한다. `verify-bundle.py`는 Python 파일 읽기를 묶음과 현재 인터프리터/venv 경로로 제한하고 출력은 지정한 외부 파일만 쓴다. 이는 Python open 감사이며 OS 수준 격리나 네이티브 라이브러리의 모든 파일 호출 검사가 아니다.

이 인계 작업에서는 실제 독립 복사본과 새 venv로 설치·검사를 수행하고 외부 프로젝트 파일 읽기 거부와 파일 손상/누락 거부도 별도 실행 기록에 저장한다. 묶음 내부에는 그 실행 결과를 소급해 입력 값으로 넣지 않는다. 독립 재현은 **같은 호스트에서 경로·작업 폴더·가상 환경·이전 자료 폴더 의존성을 분리한 검사**이며 다른 컴퓨터나 OS까지 확인했다는 뜻은 아니다.

검사 통과는 제공 자료의 구조·파일·명시된 계약/경계가 맞는다는 뜻이다. 실제 서비스의 권한·취소·삭제·복원·S12 동작, 현실 수요·사람 작업 시간·운영 비용·실시간 AI 품질은 아직 실행 검증하지 않았다.

## 이전 결과와 새 버전의 구분

[출처 원장](../../2026-11-19-03/bundle/handoff-provenance.json)은 C v3의 실제 준비 true와 새 C v4 자료 보완을 구분한다. reference-review 안의 JSON은 원본 바이트를 유지한 역사 자료이고 그 안의 경로/hash는 당시 실행의 기록이다. 해당 파일을 C v4 검사기의 입력으로 실행하거나, 같은 case_id라는 이유로 context_version을 고쳐 새 판정처럼 만들지 않는다.

현재 기계가 읽는 입력은 루트의 C v4 JSON과 assets다. 변경이 필요하면 새 버전 폴더에서 수정하고 전체 원장·압축 파일·검사 결과도 새로 만든다. 해시를 맞추기 위해 기존 실험 출력이나 관측 값을 수정하지 않는다.
