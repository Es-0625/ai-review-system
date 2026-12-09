# 사례 C v3 S12 보완 및 0.9 단발 전체 실행 계획

**Goal:** S12의 명세·자료 연결을 보완한 새 사례 C를 0.9로 한 번 전체 실행하여 구현 준비 true 여부와 남은 문제를 원본 그대로 기록한다.

**Architecture:** 이전 C v2를 새 폴더에 복사해 S12 관련 E5/E7/E8/E9와 출처 메타데이터만 갱신한다. 공통 0.9 코드 12개는 그대로 둔다. 새 조정 배정→6개 독립 검토→실제 검사 보고서를 받은 취합을 각 1회 실행한다.

**Tech Stack:** 기존 Python·Node.js 검사기, JSON/MD·SHA-256 원장. 서비스 코드나 새 의존성을 설치하지 않는다. Git 저장소가 아니므로 커밋·워크트리 대신 새 실행 폴더로 분리한다.

## 작업과 산출물

- [x] 이전 README·원본 명세·취합의 S12 지적 대조, 세 대안과 범위 선택을 [설계](s12-design.md)에 기록.
- [x] 기존 파일 해시와 주 MD 변경 전 사본 보존. 새 `case-c` packet을 DOC-203/context_version=3으로 작성.
- [x] S12 연결 검사기로 기존 자료의 공백을 재현하고, 새 구체 순서·manifest·명세/자료/환경의 동일 연결을 확인. 결함 변형도 시험하고 검사 한계 기록.
- [x] 공통 코드·자료·최초 입력을 동결하고 새 plan 1회 실행. 원본 해시와 검사 결과 기록.
- [x] 실제 배정에서 여섯 독립 입력을 생성·동결하고 검토를 각 1회 실행. 각 완료 직후 원본 해시 기록.
- [x] 실제 검증 보고서·여섯 원본을 그대로 전달해 새 취합 1회 실행. 실패도 수정·재호출 없이 보존.
- [x] 응답/전체 검사, 수치·C4·분류·준비 상태 및 S12 설명의 의미를 별도로 확인.
- [x] README·주 MD에 변화·실제 결과·남은 보완점 반영. 기존/동결/출력 보존과 문서 링크 최종 확인.

## 파일 책임

`prepare-case.py`는 복사·S12 자료 보완·packet 생성을, `verify-s12.py`와 `test-s12-validator.py`는 정적 연결 및 결함 변형 검사를 담당한다. `experiment.py`는 실제 호출 전후 입력·원장·해시 기록을, `collect-results.py`는 원본 자동 검사·이전 결과 비교를 담당한다. 실제 모델은 별도로 8개를 호출하며 관리자 코드가 답안을 생성하지 않는다. `verify-delivery.py`는 보존·문서·실제 관측 보고 일치를 확인한다.

## 실행 규칙과 검증

작업 위치는 `<WORKSPACE>`이다. 새 실행 폴더는 `ai-review-runs/2026-11-11-05`다. 각 에이전트는 과거 대화를 상속하지 않고 자기 입력만 읽으며, 검토 동시 실행 수는 최대 3이다. 이전 결과·기대 준비 값을 최초 검토에 전달하지 않는다. 준비 true는 관측할 값이며 성공하도록 강제하지 않는다. 이전 877개 개발 시험을 새 시험 수치에 합산하지 않는다.

```powershell
python -X utf8 ai-review-runs/2026-11-11-05/prepare-case.py
python -X utf8 ai-review-runs/2026-11-11-05/verify-s12.py
python -X utf8 ai-review-runs/2026-11-11-05/test-s12-validator.py
python -X utf8 ai-review-runs/2026-11-11-05/experiment.py reviews
python -X utf8 ai-review-runs/2026-11-11-05/experiment.py synthesize
python -X utf8 ai-review-runs/2026-11-11-05/collect-results.py
python -X utf8 ai-review-runs/2026-11-11-05/verify-delivery.py
```

새 입력 생성 뒤 검사·동결을 마친 단계만 실제 호출한다. 재실행하려면 별도 새 폴더가 필요하다. 원본 누락/파싱 불가 시 원인을 기록하며 현 계약이 다음 단계를 허용하지 않으면 억지로 보정하지 않는다. 최종 구현 프롬프트·서비스 구현은 수행하지 않는다.
