# 하네스 독립 명세 사전 검토

현재 HOLD된 하네스 범위는 통과했고 새 차단 결함은 발견하지 않았다. 독립 추가 대조 17/17이 예상대로 동작했다. **전체 후보 승인은 아니다.** 부모 19-01 최종 원장의 count/hash가 아직 None이므로 실제 봉인은 의도대로 거부되며, 서비스와 네 개발 묶음의 최종 검증은 별도 단계다.

| 검토 항목 | 확인 결과와 근거 |
| --- | --- |
| 네 개발 묶음 필수 | current/promoted/expanded/recovery 각각의 manifest·paired·전체 코드·입력·감사·명세/품질 승인을 연결한다. 네 번째 실행·감사·승인 누락, 실패 gate, 소스/출력 변경을 거부한다. 네 묶음 모두 승인 뒤 추가 입력 파일도 독립 대조에서 거부했다. |
| 상속 1195/61 | 부모 보고서를 고정 원장에 연결하고 정확한 1195/61 ID를 현재 시험이 포함하도록 검사한다. 실제 시험 provenance는 현재 코드와 연결된다. 상속 시험 소스 60파일의 내용 해시가 그대로임을 별도로 확인했다. |
| 원장 세 개 | 기존 54,894, 부모09 12,625, 새 부모1901 최종 원장을 각각 확인한다. 새 부모의 실패한 실제 감사와 attempt, 코드·입력 봉인, 최종 README/DEVELOPMENT, recovery 복사본을 고정한다. preservation에서는 부모 전체 파일 집합·내용을 검사한다. |
| 실제 ROOT 우회 거부 | 실행 파일의 SOURCE_ROOT를 직접 비교하므로 successor 계약/부모 marker 삭제로 legacy 선택에 돌아가지 않는다. 실제 경로에서 successor 선택과 미완성 anchor 거부를 읽기 전용으로 확인했다. |
| BC/BD와 BE/BF 분리 | legacy 기본 API·합성 fixtures는 보존한다. 실제 preflight/build는 코드 위치에서 generation4를 선택해 BE36/BF72·AE6·BG6·EH·dataset -4·seed2026111902를 요구한다. 입력 본문이 세대를 선택하지 못한다. |
| 정규화 | 본문·검색 메타데이터·질문에 NFKC/casefold된 내부 ID를 금지한다. 전각/소문자와 한국어 조사 결합, 다른 문서/질문/묶음/근거 ID를 독립 확인했다. 분해 한글 ‘문서’만 있는 질문은 정규화·제외 후 거부되고, 더 긴 일반 ASCII 단어는 허용됐다. |
| 공통 preflight/build/QA | 같은 pure validator를 사용하며 QA 최초·최종 72×12 판정과 해시를 연결한다. 기존 QA checker는 부모와 바이트 동일하다. canonical reviewed 입력 외 provenance 인증과 출력 덮어쓰기를 거부한다. 계약 후속 절은 실제 QA 파일명을 qa-review.json으로 명시한다. |
| 단발 평가·감사 | 최초 열람·입력·단발 trial의 고정 marker와 exclusive 파일 생성을 유지한다. 감사는 해시 수집 전에 marker를 만든다. 합성 해시 읽기 실패 후에도 marker가 남고 다른 출력명의 재시도가 FileExistsError로 거부됨을 독립 확인했다. |

기존 보고서의 하네스 시험은 142개와 새 ownership 23개가 통과했다. 마지막 보고서의 28개 중 서비스 소유 5개는 이번 하네스 승인 근거 수에 넣지 않았다. BE36/BF72의 PDF→입력 봉인→432요청→재시도 거부 성공 경로는 이미 통과한 합성 시험 증거로 확인했으며 다시 실행하지 않았다. 새로운 독립 17개 대조는 이 성공 경로 전체를 반복하지 않고 남은 경계에 한정했다.

검토 전후 하네스 HOLD 11파일은 해시가 동일하다. closure_generation.py, closure_qa_check.py, evidence_validation.py, scope_validation.py와 EVIDENCE-CONTRACT.md도 19-01과 바이트 동일하다. successor-contract-freeze의 네 MD 해시는 현재 문서와 같고 네 개발 묶음·새 세대 식별 값이 고정되어 있다. 19-01에는 어떤 파일도 쓰지 않았다.

알려진 미완료 조건은 다음 두 가지다.

1. root가 부모 19-01의 실제 실패 감사·MD·최종 원장을 완성한 뒤 FIXED_PARENT_COUNT/SHA256을 확정해야 한다. 지금의 실제 거부는 결함이 아니라 의도한 봉쇄다. 이 값 변경 후 해당 소스의 새 HOLD와 정확한 원장 연결 확인이 필요하다.
2. 서비스가 HOLD된 뒤 전체 시험, 네 실제 개발 실행·독립 의미 판정·감사, 명세·품질 승인을 최종 소스에 연결해야 한다. 이번 보고서는 이를 대신하지 않는다.

새 production 원문·질문·정답과 서비스 구현 소스는 읽지 않았다. production 최초 열람·빌드·봉인·검색·감사는 0회다. 기존 대규모 원본 해시 검사를 반복하지 않았다. 블라인드 역할 분리는 작업 절차의 경계이며 OS 차원의 접근 차단이라고 주장하지 않는다.

첫 독립 probe는 최소 합성 fixture의 annotations 디렉터리가 없어 준비 단계에서 중단됐다. 원 probe와 실패 기록을 보존하고 probe-02에서 해당 임시 디렉터리만 만든 후 17/17을 확인했다. 읽기 전용 diff의 상대 경로 해석 오류도 기록했다. 원소스·시험·입력·기대값은 바꾸지 않았다.

세부 대조와 오류 메시지는 probe-result.json, 소스 해시는 source-inventory-check.json, 승인 범위·미완료 조건·근거 해시는 review.json에 있다.
