# 분류 0.5 재평가 준비 — 시작·재개 안내

**이번 준비 4/4 완료. 전체 로컬 검사 1,245/1,245·무추론 환경 검사 40개 통과. 실제 평가 0/18, 실행 권한 차단 유지.**

2026-12-06 · Asia/Seoul. 이 폴더는 분류 보완안 0.2 적용본의 환경·전송 사전검사와 고정 6쌍×3회 준비 계획이다. 함께 복사된 START-HERE-routing-v05.md와 과거 live18 보고서는 이전 단계의 기록이다.

- [결과·해결한 문제·남은 작업](results-and-remaining-preflight-v01.md)
- [실제 결과와 증거 참조 JSON](../../PUBLICATION.md#omitted-evidence)
- [고정 18슬롯 계획](../../PUBLICATION.md#omitted-evidence) · [lock](../../PUBLICATION.md#omitted-evidence)
- [전체 검사 증명](../../PUBLICATION.md#omitted-evidence) · [모든 이번 로컬 검사 이력](../../PUBLICATION.md#omitted-evidence)
- [명세 검토](../../PUBLICATION.md#omitted-evidence) · [품질 검토](../../PUBLICATION.md#omitted-evidence)
- [원본 보존 확인](../../PUBLICATION.md#omitted-evidence)
- [이번 준비 계획](preflight-work-plan-v01.md) · [연결 보완 이력](../../PUBLICATION.md#omitted-evidence)
- [선택 산출물 목록](../../PUBLICATION.md#omitted-evidence) · [최종 인도 확인](delivery-check-routing-preflight-v01.json)

## 현재 확인된 상태

candidate SHA-256은 `fb3344dc93e321822ad061d7007dbe23b2c1036f520a977813a356f1feff691e`다. 현재 설치 런타임은 codex-cli 0.174.0-alpha.17로 과거 평가와 다르다. 새 설치는 하지 않았다.

EP01 무추론 프로브는 1회 실행·프로세스 1회·turn/start 0회이며, 임시 격리 정리와 원본 인증 파일 불변을 확인했다. 외부 계획은 프로브 전후 같은 바이트다. 저장 증거를 다시 읽어 환경 연결은 passed, 실제 평가 권한은 unavailable임을 확인했다. EP02/03 프로브와 18건 모델 평가는 미실행이다. 고정 계획 파일은 실행 전 스냅샷이므로 현재 프로브 상태는 별도 결과/연결 기록에서 읽는다.

R3-B 명확성 undetermined·비교 의도 recognized·preparation_only와 실물 동일성 미확인·비차단을 유지한다. B의 기존 한정 승인만 계승했고 C·other·U01/U02·전체 출력의 사용자 최종 의미 승인은 추가하지 않았다. 과거 실제 실패는 재채점하지 않았다.

## 다음에 재개할 위치

다음 권고는 **실제 평가용 실행 조건과 18슬롯 제어 연결을 별도 사본에 적용하고 로컬 검사하는 작업**이다. 현재 controller 계획·loader는 live 실행을 고정 차단하므로 승인 문구만 추가해도 실행되지 않는다. 현재 사용자 제어·권한과 외부 계획/배치 조건을 실제 실행 경로에 연결하는 준비가 남아 있다.

그 후 바뀐 코드·계획에 대한 새 전체 로컬 증명과 환경 관측을 연결하고, 실제 평가 승인이 있는 범위에서만 EP01을 실행한다. 앞 묶음이 6/6 유효·보존·승인 범위/R3-B 검사를 통과해야 다음 묶음을 검토하며 첫 실패 뒤 중단·무재시도를 유지한다. 이번 준비 요청을 실제 평가 승인으로 재사용하지 않는다.

[도구 안내](../../PUBLICATION.md#omitted-evidence)의 명령은 이번 준비 방법을 설명한다. 이미 저장된 동결·프로브 결과를 덮어쓰거나 성공할 때까지 재실행하는 지시가 아니다. 코드·계획·설치 파일·현재 요청 등 결합 조건이 바뀌면 이전 통과를 현재 상태의 통과로 재사용하지 않는다.

모델 판단의 일관성·정확성, 새 독립 자료 일반화, U01/U02, 전송 전 준비 지연과 외부 기준 자료 12개의 독립 배포는 아직 남아 있다.
