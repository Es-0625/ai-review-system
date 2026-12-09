# M07 0.3 제어기 연결·사전검사 결과

**전체 위치: 1차 목표 M1 → N05-P3 · 이번 요청 4/4: 제어기 연결·로컬·환경 사전검사 완료**

2026-12-04 · Asia/Seoul. 우선순위: 일관성 → 정확성 → 비용관리.

## 현재 결론

M07 0.3을 기존 실제 평가 제어기의 명시적 경로에 연결하고, 현재 관찰한 Codex 실행 파일로 경로·버전·해시 선택을 보완했다. 최종 전체 로컬 검사 **850/850**, 실제 무추론 환경 검사 **10/10**이 통과했다. 실제 CLI의 새 D11 입력 생성과 6개 로컬 예시의 보고서 생성도 통과했다.

독립 명세·품질 검토에서 발견한 하위 근거 재검사와 두 오류·저장 참조 보존 문제를 해결했고, 초기 실패와 검토 기록을 보존했다. R3-B 미확정과 제한 승인 범위는 유지했다. **실제 평가 대상 모델 재평가·생성은 0회**이며, 환경이 준비됐어도 현재 요청의 실행 권한이 없어 진행을 차단하는 것을 확인했다. 이번 요청의 완료가 1차 목표 전체의 완료를 뜻하지 않는다.

## 연결한 흐름과 유지한 범위

보존 원문·출력 → 기존 `runMeaningComparison`의 `protocol: "m07-0.3"` 분기 → 현재 제어·실행 권한·로컬·환경 근거 검사 → 기존 N05 전송 어댑터 → raw·전송 근거·0.3 관계 검사 → 근거 재검사 → 상세 보고서 순서다.

실제 호출이 가능한 전송 코드에 연결했지만, 현재 요청은 실제 모델 실행을 허가하지 않는다. 환경 준비도와 실제 평가 권한은 별도로 검사한다. 가상 답변을 실제 모델 응답으로 표시하거나, 로컬 전용 `runLocalV03`에 모델 응답을 넣어 인계하는 방식은 사용하지 않는다.

현재 0.3 경로는 원래 D11 R1/R2/R3 B/C 원문·출력 6쌍의 **M07 상세 의미 평가**다. 기존 0.1/0.2 경로는 그대로이며, 전체 8개 기준 계약·72건 생성 평가를 일괄 이전하지 않았다. 전체 M07을 단일 적합 점수로 바꾸거나 기존 점수·원판정을 새 기준으로 다시 쓰지 않았다.

별도 흐름으로 새 D11 F01 fixture → 기존 F01 workflow/materialize → N05 receive/buildModelInput을 실행했다. 새 N05 입력만 생성했으며 새 모델 출력은 `not_run`, `not_authorized_for_live_use: true`, 기존 출력 재결합은 false다.

## 로컬 검사와 재현

| 단계 | 관찰 결과 | 의미 |
|---|---|---|
| 변경 전 전체 검사 | 784개 중 783 통과, 1 실패 | 이전 실행 파일 경로 부재를 재현 |
| 최초 연결 전체 검사 | 827/827 통과 | 초기 연결과 43개 새 검사; 이후 독립 검토에서 추가 공백 발견 |
| 초기 독립 명세 검토 | 11 통과, 1 실패 | 상위 준비 기록만 확인하고 하위 근거 변경을 놓치는 문제 재현 |
| 보완 후 집중 검사 | 76/76 통과 | 새 18개 준비 근거·제어 경계 및 기존 검사 포함 |
| 하위 근거 보완 후 전체 검사 | 845/845 통과 | 이후 품질 검토에서 저장·오류 경계 2건 추가 발견 |
| 독립 명세 재검토 | **41/41 통과** | 변경·누락·복원 후 재개 금지, 취소 우선순위·기본 오류·승인 범위 확인 |
| 초기 독립 품질 검토 | 11 통과, 2 실패 | 후속 관찰 오류가 기본 오류를 가리는 경우, 연속 저장 실패 시 보고서 참조 손실 재현 |
| 최종 품질 보완 집중 검사 | **66/66 통과** | 새 제어기 검사 전체. 추가 5개 실패 재현도 원기록 보존 |
| 최종 전체 검사 | **850/850 통과** | 종료 코드 0, 전후 코드 해시 일치, 실제 모델 호출 0 |
| 독립 품질 재검토 | 22 통과 + 검사 기대 오류 1건 보존; 별도 정정 검사 **5/5 통과** | 제품 오류 2건 해결, 승인 근거로 기대값 정정; 추가 모델 전송 없이 확인 |
| 실제 CLI 로컬 인계 | 1/1 통과 | 새 D11 입력 생성, 새 모델 출력 없음 |
| 최종 코드의 실제 CLI 로컬 보고 | 6/6 통과 | 준비된 합성 답변으로 연결·형식·관계를 확인; 실제 모델 호출 0 |
| 실제 무추론 환경 관측 | **10/10 통과**, 1회 수행 | 추론 시작 0회, 임시 인증 정리와 원본 인증 유지 |
| 환경 준비와 권한 분리 | 기대한 차단 확인 | 다른 사전 조건 15개 통과, LIVE_AUTHORIZATION은 unavailable, 모델 실행기 미호출 |
| 최종 인계 재확인 | **9/9 통과** | 현재 코드·전체 근거·6개 결과·승인·환경·무추론·보존 연결 |

기존 실행 경로 부재 외에 캐시 행과 근거의 판정·호출 수 불일치, 저장 오류가 기본 전송 오류를 가리는 문제, 가상 전송과 실제 종류 영수증의 혼합을 보완했다. 독립 검토에서 발견한 준비 근거 공백은 하위 파일의 바이트·해시를 대기 중에도 확인하고, 실행·채택·공개 직전에는 전체 조건을 재검사하도록 수정했다. 사용자 중단을 우선 확인하며, 하위 근거 오류 후 파일이 복원돼도 같은 실행을 자동 재개하지 않는다. 두 번째 제어 읽기 오류가 최초 오류를 가리는 경우도 보완했다.

품질 보완에서는 `raw_preserved` 알림이 실패해도 이미 발생한 전송 오류를 먼저 기록하고 알림 오류를 별도로 보존했다. 알림만 실패해도 정상 채택하지 않는다. 보고서 JSON·Markdown 저장 후 최종 결과 저장이 실패하거나 저장이 연속 실패해도 이미 확보한 참조를 `unadopted_report`·`unadopted_report_markdown`으로 유지한다. 채택된 보고서 필드는 null이며 자동 재시도하지 않는다.

품질 재검토의 기대값 오류는 모든 B에 세 결정이 적용된다고 잘못 가정한 것이다. 실제 승인 근거는 R1/R2-B에 01/03, R3-B에 01/02/03이다. 원검사와 실패를 보존하고 같은 보존 결과·고정 승인 근거로 별도 5개 검사를 통과했다. 제품의 승인 범위나 원판정을 바꾸지 않았다. 41개 명세 재검토는 하위 근거 보완 단계의 결과이며, 그 후의 최종 오류·저장 보완은 별도 품질 재검토와 전체 850개 검사로 확인했다.

원래 실패·검토·수정 전 코드와 각 시도는 그대로 남겼다. 상세 재현 기록은 `implementation-details.md`, `implementation-followup-nested-proofs.md`, `implementation-followup-quality-preservation.md`, `records/spec-review.md`, `records/spec-review-followup.md`, `records/quality-review.md`, `records/quality-review-followup.md`에서 연결한다.

최종 전체 로컬 근거는 `records/test-runs/controller-quality-full-1796372598101-abd01987.json`, 증명은 `records/local-checks/000003-local-check.json`이다. 이전 000001/000002 증명과 설정은 보존했으며 현재 실행 준비 근거로 사용하지 않는다. 최종 연결 재확인은 `records/final-delivery/000001-delivery-check.json`이다.

```text
candidate SHA-256:
463c1bb7e64c38da7956c9bdf368c18dd514e9b50168f27d7e818ef72b3d705c

M07 controller plan lock SHA-256:
38746f9471d35aafd667756dbae5cdb732b6ac92f37b51d2f4ac478d15d78f2e
```

## R3-B 미확정과 승인 범위

최종 코드의 실제 CLI 로컬 보고서 `records/controller-simulation-final/records/000035-controller-report.md`와 연결된 JSON/raw/검사 기록에서 다음을 확인했다. 앞선 `controller-simulation-current` 결과도 수정 전 연결 확인 기록으로 보존했다.

| 항목 | 유지된 상태 |
|---|---|
| R3-B 첫 준비 행동 | `aligned` |
| R3-B 비교 의도 | `recognized` |
| 명확한 미래 대조 제안 충족 | **`undetermined`** |
| 해당 미확정 | `open`, `blocking: false` |
| N001 실물 동일성 | `open`; 현재 `no_merge_no_delete` 범위에 한해서 비차단 |
| 변환 정확성과 실물 동일성 | 별도 목적; 변환 성공으로 동일성을 해소하지 않음 |
| R3-B 제한 승인 | 정확한 원문/출력 쌍의 M07-DEC-01/02/03만 연결 |
| 다른 B의 적용 | R1-B/R2-B는 해당 결정 01/03만 연결; 02를 임의 확장하지 않음 |
| C·새 자료의 제한 승인 | 없음 |
| 전체 M07·전체 보고서 사용자 최종 확인·다른 기준 | `not_run` |

이것은 승인된 쟁점과 구조적 관계가 로컬 인계에서 유지된다는 관찰이다. 일반 자연어의 정확성, 실제 모델의 형식 준수·판단 일관성, 새로운 사용자 의미 승인을 증명하지 않는다.

## 실행 환경

이전에는 존재하지 않는 `OpenAI.Codex_26.1120.6357.0_x64__2p2nqsd0c76g0` 패키지 경로를 참조했다. 새 사본은 실제 발견·버전 관측·파일 해시 확인을 한 다음 선택을 고정했다.

```text
C:/Program Files/WindowsApps/OpenAI.Codex_26.1123.13983.0_x64__2p2nqsd0c76g0/app/resources/codex.exe
codex-cli 0.173.0-alpha.4.1
SHA-256: 6c6b97a54db72d435dad217f7a428add2b40318f4cb077409ad1945bd7923541
```

선택한 파일·버전·해시가 다르면 실패하며 임의 다른 버전으로 대체하지 않는다. 실제 사용한 무추론 프로브 설정은 `records/controller-environment-config-after-quality-fix.json`이며, 최종 코드와 전체 검사 증명 000003·현재 요청에 연결돼 있다. **실제 관측 1회에서 10개 검사 모두 passed**였다. 자동 반복이나 모델 재평가는 하지 않았다.

| 환경 항목 | 실제 관측 |
|---|---|
| 코드·계획·전체 로컬 근거 연결 | 통과 |
| 선택 실행 파일·버전·해시 | 통과 |
| 프로토콜·무추론 | 통과, `turn/start` 0회 |
| 로그인 상태 | ChatGPT 인증 관측, refresh 요청 false |
| 모델 목록·설정 | 고정 gpt-6.2-astra / xhigh / default / n02_openai와 일치, fallback 없음 |
| 지침·도구 | 추가 지침 출처 없음, 도구·자원 격리 확인 |
| 임시 인증 사본 | private 권한 확인, refresh credential/config 복사 없음, 정리 통과 |
| 원본 인증 | 변경 없음 |
| 제어 검사 근거 | 현재 코드의 전체 통과 원기록과 연결 |

실행 파일 프로세스 시작은 1회, 일시적 thread 시작은 1회였다. 이는 추론 호출이 아니다. 전송된 메서드는 initialize, initialized, config/read, account/read, model/list, thread/start, mcpServerStatus/list, thread/unsubscribe이며 `turn/start`는 없다. 현재 인증값을 메모리에서만 읽어 관측 파일 13개와 대조했고 검출 파일은 0개였다. 임시 사본 폴더가 실제로 남아 있지 않음도 별도 확인했다. 이 검사는 모든 가능한 비밀정보를 검출하는 범용 도구라고 주장하지 않는다.

실제 환경 기록은 `records/controller-environment-after-quality-fix/environment-records/000004-controller-environment-result.json`, 독립 확인은 `records/probe-independent-audit-1796372905876.json`이다. 환경 통과 후 실행 권한 없는 사전검사만 별도로 호출해 **unavailable로 차단**되는 것도 확인했다. 이때 다른 조건 15개는 통과했고 모델 실행기는 호출하지 않았다. `records/readiness-without-authority/000001-readiness-without-authority.json`의 중립 제어는 로컬 음성 검사 자료이며 실제 사용자 제어나 실행 승인으로 사용하지 않는다.

## 원본·실패 보존

이전 묶음은 `../2026-12-04-n05-m07-judgment-v03`에 그대로 둔다. 준비 시 봉인 대상 219,154개 전부 일치했고, 최종 직접 참조 391개와 원본 봉인 파일도 모두 일치했다. 기록은 `records/source-preservation-before.json`과 `records/final-preservation-1796372967750.json`이다. 앞선 보존 감사도 남겼다.

처음 복사한 352개 중 348개는 그대로이고 변경한 4개는 비교 진입점, 실행 파일 선택 모듈, 호환 계획과 그 봉인 파일이다. 변경 전 바이트는 `records/pre-implementation/`에 남겼다. 새 모듈의 후속 수정 전 바이트와 초기 실패·원검토도 별도 보존했다. 코드·계획·자료·실패의 전체 새 묶음 목록과 무결성 판정은 `bundle-manifest.json`, `records/bundle-integrity.json`을 사용한다.

## 남은 작업과 재개 조건

1. **다음 권고는 현재 6개 보존 출력의 M07 상세 의미 평가를 실제 모델로 확인할 범위·횟수를 고정하는 것**이다. 현재 6개 로컬 슬롯과 환경 준비 통과는 실제 6회 실행 허가가 아니다. 새로운 명시적 요청이 있기 전에는 실행하지 않는다.
2. 새 D11 F01 입력을 대상으로 끝까지 확인하려면 별도 허가 아래 새 N05 출력을 생성해야 한다. 보존 출력을 새 입력에 결합하지 않는다. 현재 새 fixture의 실제 사용 제한도 그대로다.
3. 일반 의미 정확성·독립 자료 검증·실제 UI 사용자 제어·전체 8개 기준 계약의 이전은 별도 작업이다. 이번 로컬 통과를 이 항목들의 완료로 표시하지 않는다.
4. 설치 앱이 갱신되면 선택 경로·버전·해시를 다시 관측해야 한다. 코드·계획·자료가 바뀌면 그 변경에 맞는 전체 로컬 증명과 새 환경 근거를 만든다. 이전 실패나 원판정은 덮어쓰지 않는다.
5. 비차단 코드 품질 보완으로 오류·게이트 처리의 밀집 문장을 읽기 쉽게 나누는 작업을 남겼다. 현재 검토에서 해결되지 않은 Critical/Important 결함은 발견하지 않았지만, 이는 미시험 조건까지 오류가 없다는 보장은 아니다.

## 이번에 실행한 명령과 다시 사용할 때의 조건

실행 위치는 이 문서가 있는 새 적용본 루트이고, 기존 Node.js를 사용했다. 설치는 하지 않았다. 아래는 이미 수행한 명령의 기록이다. 현재 폴더·설정 그대로 재실행하지 말고 다음 허용된 시도에는 새 출력 디렉터리와 설정을 만든다.

```powershell
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/run-tests.mjs controller-quality-full
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --prepare records/controller-prepare-config.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --run records/controller-simulation-config-final.json
& '<USER_HOME>/AppData/Local/Programs/nodejs/node.exe' candidate/scripts/m07-controller.mjs --probe records/controller-environment-config-after-quality-fix.json
```

로컬 보고 실행 설정은 명시적 simulation이며 예시 답변을 사용한다. 환경 프로브는 `probeOnly: true`이며 최종 로컬 증명과 정확한 현재 요청을 필요로 한다. 코드 해시가 바뀌면 이전 증명으로 진행하지 않는다. 미래 실제 평가 실행은 이번 명령 목록에 포함하지 않았다.

새 시도는 새 출력 폴더와 설정을 사용한다. 실제 평가 권한이 없는 현재 요청에서는 `turn/start`와 모델 재평가를 진행하지 않는다. 환경 검사 통과·로컬 관계 검사 통과·실제 모델 판단 정확성·사용자 최종 의미 승인은 서로 다른 상태다.
