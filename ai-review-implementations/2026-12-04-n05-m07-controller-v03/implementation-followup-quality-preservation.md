# 품질 검토 후속 수정: 기본 오류와 저장된 보고서 참조 보존

2026-12-04 · Asia/Seoul. 현재 코드의 전체 로컬 검증은 **850/850 통과**이며 증명은 `records/local-checks/000003-local-check.json`이다. 이 문서의 코드 해시·증명·프로브 설정이 이전 두 구현 문서의 해당 값을 대체한다. 과거 실패·검사·설정·증명은 삭제하거나 덮어쓰지 않았다.

독립 품질 검토의 C10 결함 두 건을 수정했다. 원재현은 `records/quality-review-20261204/000001-results.json`과 `000002-publication-results.json`에 있다. 수정 전 provider/runner/검사 코드, 관련 문서와 이전 프로브 설정, 검토 실패 결과 사본은 `records/pre-quality-fix-1/`에 보존했다.

## 변경한 동작

Q01: 전송이 이미 실패한 뒤 `raw_preserved` 관찰 콜백도 실패하면, 이전에는 콜백 오류가 전송의 기본 오류를 덮었다. provider는 이제 콜백 실패를 `observer_errors`에 별도로 보존하고 기본 전송 오류를 먼저 반환한다. 콜백만 실패한 경우에도 검증·응답 채택·보고서 작성을 막는다. 행과 `controller-failure` 기록 모두 관찰 오류를 보유하며, 이미 저장한 raw/wire 참조와 관찰한 호출 수를 유지한다. 취소 시 기존 취소 우선순위를 유지하고 자동 재시도하지 않는다.

Q02: JSON 보고서를 저장한 뒤 Markdown 저장과 최종 결과 저장이 연달아 실패하면, 이전에는 이미 보존한 JSON 참조를 null로 덮었다. runner는 이제 `unadopted_report`와 `unadopted_report_markdown`에 기존 참조가 있으면 유지하며, 두 보고서가 모두 저장된 뒤 최종 결과만 저장할 수 없는 경우에도 두 참조를 남긴다. `report`와 `report_markdown`은 null이고 상태는 failed이므로 보고서 성공이나 채택으로 표시하지 않는다. 먼저 발생한 오류와 후속 `persistence_error`도 구분한다.

변경한 제품 코드는 새 controller의 provider/runner 두 파일뿐이다. 새 회귀는 기존 controller 검사 파일에 추가했다. 기존 0.3 관계·승인 규칙과 runtime 설정은 변경하지 않았고, 호환 계획이 고정한 파일의 추가 변경이 없어 repin도 필요하지 않았다.

## 회귀 검사와 전체 증명

다섯 가지 새 검사는 전송+관찰 동시 실패, 관찰 단독 실패, 전송+관찰 실패 중 취소, Markdown+최종 결과 저장 동시 실패, 두 보고서 저장 후 최종 결과 저장 실패를 확인한다. 보존한 참조의 실제 바이트와 해시를 읽고, 실패 캐시가 다시 전송하지 않는지도 확인한다. 모두 합성 전송을 사용했으며 실제 모델 호출은 0회다.

| `records/test-runs/` 기록 | 결과 |
|---|---|
| `controller-quality-red-1796372419057-bd89bd3d.json` | 수정 전 48개 중 43 통과, 새 회귀 5 실패 |
| `controller-quality-focused-1796372521466-e004ecbd.json` | controller 48개 + 준비 근거 18개, 66/66 통과 |
| `controller-quality-full-1796372598101-abd01987.json` | 전체 **850/850 통과**, exit 0, 실제 모델 호출 0 |

전체 검사 전후 후보 SHA-256은 동일하다.

```text
463c1bb7e64c38da7956c9bdf368c18dd514e9b50168f27d7e818ef72b3d705c
```

전체 검사 명령은 적용본 루트에서 다음과 같았다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs controller-quality-full
```

최신 증명 `records/local-checks/000003-local-check.json`은 위 전체 기록의 정확한 바이트에 묶인다. 이전 증명 000001/000002는 보존했다. 변경 전/후 파일과 새 문서·검사·설정 descriptor는 `records/controller-quality-fix-1-files.json`에 기록한다. 이번 수정 후 후보 코드를 동결했으며 문서와 증거 목록 정리만 이어서 수행했다.

## 조정 에이전트의 실제 환경 점검

새 설정은 `records/controller-environment-config-after-quality-fix.json`이며 출력 대상은 `records/controller-environment-after-quality-fix`다. 현재 요청 원문과 전체 증명 000003에 묶이고 `probeOnly: true`를 유지한다. 이전 두 설정과 출력 경로를 재사용하지 않는다.

```powershell
# 실행 위치: 이 적용본 루트. 조정 에이전트가 후속 독립 검토를 확인한 뒤 실행.
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config-after-quality-fix.json
```

구현자는 실제 환경 프로브·인증 관측·모델 평가/생성·turn/start를 실행하지 않았다. 실제 프로브 결과와 후속 독립 검토 상태는 조정 에이전트가 기록한다. 이 수정은 실제 평가 권한을 부여하지 않으며 환경 준비와 평가 실행 권한은 계속 별도다.
