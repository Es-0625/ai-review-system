# Task 7 SPEC 보충 — 비 import 소스 선택

`TASK07-SPEC-FINDINGS-v01.md`의 Important S7-SPEC-001을 보충한다. 같은 `TASK07-FREEZE-v01.json`을 대상으로 한 읽기 전용 감사이며, 제품 실행이나 별도 승인 요구가 아니다. v01과 원래 실패 검사는 보존한다.

기존 manifest가 포함하는 `candidate/acceptance-v02/owned-run.mjs`는 다음 세 코드를 경로 문자열로 선택하지만 manifest 619개에서 빠져 있다. 이 함수가 Task7 검증에서 실제 실행됐다는 뜻은 아니다. 다만 재사용 모듈의 전체 정적 연결을 주장하므로 선택되는 코드의 지문 또는 명시적 범위 분류가 필요하다.

| 선택 위치 | 같은 폴더의 대상 | SHA-256 | 바이트 |
| --- | --- | --- | --- |
| 30행, `--test-reporter` | `reporter.mjs` | `7d5f47267530f2bda2bfbe93d2da6666d4d4d58fb112ed0c119ca425ab147b76` | 925 |
| 33행, `NODE_OPTIONS --import` | `observe.mjs` | `84e7c466556a65013befa042540ac1e10274879f1d4d83b9487bdcebd04724d4` | 2267 |
| 42행, Python 자식 프로세스 | `job-guard.py` | `5c23dfed9c4ca9930220689c77a22c3f492a79f8633f38133e65c9ad83a127e5` | 14457 |

v01에서 지적한 Worker 진입점 2개와 함께 선택 대상의 후속 의존성도 제한된 경로로 대조해야 한다. 기존 실행 파일(runtime selection)은 이미 별도 지문 및 로컬 읽기 근거로 다루므로 실행할 필요가 없다.

추가 대조에서는 literal `new URL(relative, import.meta.url)` 코드·자료 선택 49개를 확인했다. Worker 2개 외에 flat manifest에서 빠진 `d07-u04-confirmation-v01/scoped-expectations.json`은 `adoption-prerequisites.json`의 역사 자료 631개 목록에 정확히 연결되어 있고, `d07-meaning-policy-v05/checker.mjs:9–14`가 읽기 전에 고정 SHA-256을 대조한다. 따라서 이 항목은 누락 모듈과 구분한 역사 자료 연결이다.

동결본의 네 모델 입력 생성 시작점에서 상대 import를 따라간 69개 모듈에는 `checker`·`applied-expectations`·`scoped-confirmations` import가 없었다. 호스트가 파일 지문을 검증하는 행위와 해당 파일 내용을 모델에 전달하는 행위는 구분했다. 최종 검증·실제 비활성 준비·새 PINS 대조는 수정 후 별도로 수행한다.

판정은 계속 **CHANGES REQUIRED**이며 소스 읽기 lease는 해제 상태다. 현재 문서는 최종 SPEC 통과가 아니다.
