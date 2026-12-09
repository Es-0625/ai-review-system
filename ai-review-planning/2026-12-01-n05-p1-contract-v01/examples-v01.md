# N05-P1 정상·차단 예시 0.1

**진행 상태: 전부 가상 문서 예시 · 실제 F01/N05 모델 호출 0 · 실제 gate/검토/안내 검사 결과가 아님**  
2026-12-01 · [규약](n05-p1-contract-v01.md) · [스키마](schemas-v01.md) · [기대값](checks-and-acceptance-v01.md)

## 1. 예시의 역할과 고정 조건

이 문서의 정상 입력은 MT03과 비슷한 “공구 이름으로 보관 위치 찾기”를 설명용으로 새로 만든 것이다. 과거 MT03 원출력이나 채택 기록을 수정한 것이 아니다. 사용자가 원본과 실물을 읽고 비교할 수 있다고 명시한 조건을 넣어 **기대 판단을 proceed_to_validation 하나로 고정**했다. 실물의 실제 위치와 중복 여부는 미확인으로 유지한다.

자료의 synthetic=true와 검사·실행 기록의 record_kind=illustrative는 서로 다르다. 가상 자료를 실제 모델로 시험할 수는 있지만, 아래 illustrative 기록은 실행 증거로 사용할 수 없다. passed라는 예시 값은 “그 조건이 충족된 경우에 어떤 모양을 출력할지”이며 실제 통과 수가 아니다.

완전한 JSON 입력/출력과 차단 결과의 형식·참조를 확인하는 예시다. 실제 수신기는 F01 전체 report/acceptance/state/권한 기록이 필요하다. 아래 EX-GATE는 admission 단계(G01–G09)의 선행 조건을 가정한 표시 예시이므로 이 문서만으로 수신 검사를 실제 통과하거나 모델 실행을 재현할 수는 없다. P2에서 실제 원본 연결과 실행용 fixture를 준비해야 한다.

### 기대값 요약

| 항목 | 정상 예시의 기대 |
|---|---|
| F01 버전 | base_revision=0, accepted_revision=1. 두 값의 동일성을 요구하지 않음 |
| 목표·분류 | 개인 업무 / idea. 자동화 제품 개발로 바꾸지 않음 |
| 기준 | NR01–NR04 적용. TSV 데이터 조건 때문에 NR03도 적용 |
| 주요 판단 | proceed_to_validation. 실물 정답이 이미 확인됐다는 뜻은 아님 |
| 첫 행동 | 렌치 두 행과 실물의 대응을 원본 변경 없이 대조하는 한 단계 |
| N001 | 열린 비차단 fact_check, N05에서도 원형 보존; 조사 없이 해소 금지 |
| 확인 상태 | 상위 F01 AI/사용자, N05 AI/사용자 모두 미실시/미확인 |
| 질문·권한 | 추가 F01 질문은 필요하지 않음. 다음 행동을 실제로 실행할 권한은 이 검토로 부여하지 않음 |

예시 원본 ID UС001의 두 번째 문자는 키릴 С(U+0421)다. N05 매핑 SUM-0004에 연결하되 원본을 영문 C로 바꾸지 않는다.

### 바이트 해시 재현 방식

각 JSON 코드블록의 내용을 **UTF-8·BOM 없음·LF·끝 LF 하나**로 읽은 바이트를 해시한다. EX-INPUT.source_binding의 F01 output 해시는 accepted_request를 동일한 두 칸 들여쓰기 JSON + 끝 LF 하나로 직렬화한 예시 바이트의 해시다. 실제 제품에서는 기존 원출력을 이렇게 재직렬화하지 않고 저장 원바이트를 읽는다.

- 가상 F01 input: 8b524a37b1a96e46d23cdee34f61410fa82b8280c164181c37fdbc09e658caab
- 가상 F01 output: e83be88c919dd1493e97ea411a9b5a23474a29c13661b2de077420001ff95f81
- EX-INPUT: d8e2f1ae4e83835b760b5a621cbdcad3e5832276d99e97e23efd313c383bda06
- EX-OUTPUT: 26d5755ad882cf06dd9e37417e298a4a0e4d7344f08c28786c641c36b0eb3faf

EX-OUTPUT.input_sha256은 EX-INPUT의 바이트에만 연결한다. 전달용 프롬프트·해시 문자열을 입력 본문에 다시 넣어 순환시키지 않는다.

## 2. 정상 입력과 모델 출력

### EX-F01-INPUT

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "EX-N05-001",
  "turn_id": "T001",
  "base_revision": 0,
  "event": {
    "kind": "new_request",
    "source_ids": [
      "U01",
      "D01"
    ],
    "reply_to": []
  },
  "sources": [
    {
      "id": "U01",
      "kind": "user_message",
      "synthetic": true,
      "locator": "example:normal/U01",
      "lines": [
        {
          "n": 1,
          "text": "개인 작업장에서 공구 이름으로 보관 위치를 찾을 때 같은 이름의 위치 기록이 달라 첫 확인 대상을 정하기 어렵다."
        },
        {
          "n": 2,
          "text": "이번 검토는 첫 확인 행동 하나와 그 이유, 지킬 조건, 미확인 사항을 담은 메모면 완료다."
        },
        {
          "n": 3,
          "text": "TSV 원본과 실물은 지금 읽고 비교할 수 있다. 원본 파일 수정·삭제나 외부 전송은 하지 말아줘."
        },
        {
          "n": 4,
          "text": "첫 확인 범위를 정해줘. 자동화 제품 개발은 이번 목표가 아니다."
        }
      ]
    },
    {
      "id": "D01",
      "kind": "provided_document",
      "synthetic": true,
      "locator": "example:normal/D01",
      "lines": [
        {
          "n": 1,
          "text": "이름\t위치"
        },
        {
          "n": 2,
          "text": "렌치\t서랍 A"
        },
        {
          "n": 3,
          "text": "렌치\t서랍 B"
        }
      ]
    }
  ],
  "previous": null,
  "question_log": [],
  "runtime": {
    "control": "none",
    "control_refs": [],
    "authorization": {
      "clarify": true,
      "next_review": true,
      "external_lookup": false,
      "execute_changes": false,
      "new_sessions": false
    },
    "budget": {
      "mode": "record_only",
      "policy_id": null,
      "status": "not_applicable"
    },
    "input_status": "complete"
  }
}
```

### EX-GATE

```json
{
  "schema_version": "N05-CHECK-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-N05-NORMAL"
  },
  "checks_version": "N05-CHECKS-0.1",
  "phase": "gate",
  "subjects": [
    {
      "record_ref": "example:normal/f01-input",
      "sha256": "8b524a37b1a96e46d23cdee34f61410fa82b8280c164181c37fdbc09e658caab",
      "bytes": 1930
    },
    {
      "record_ref": "example:normal/f01-output",
      "sha256": "e83be88c919dd1493e97ea411a9b5a23474a29c13661b2de077420001ff95f81",
      "bytes": 7123
    }
  ],
  "rows": [
    {
      "check_id": "N05-G01",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G02",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G03",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G04",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G05",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G06",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G07",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G08",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    },
    {
      "check_id": "N05-G09",
      "status": "passed",
      "required": true,
      "reason": "가상 정상 수신 조건을 충족한 경우의 표시 예시. 실제 검사를 실행한 기록이 아니다.",
      "evidence_refs": []
    }
  ],
  "status": "passed",
  "checked_at": "2026-12-01T00:00:00+09:00",
  "checkpoint": "admission"
}
```

### EX-INPUT

```json
{
  "schema_version": "N05-INPUT-0.1",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-N05-NORMAL"
  },
  "versions": {
    "contract": "N05-CONTRACT-0.1",
    "prompt": "N05-PROMPT-0.1",
    "criteria": "N05-CRITERIA-0.1",
    "checks": "N05-CHECKS-0.1",
    "render": "N05-RENDER-0.1"
  },
  "source_binding": {
    "f01_input_sha256": "8b524a37b1a96e46d23cdee34f61410fa82b8280c164181c37fdbc09e658caab",
    "f01_output_sha256": "e83be88c919dd1493e97ea411a9b5a23474a29c13661b2de077420001ff95f81",
    "gate_record": {
      "record_ref": "example:normal/gate",
      "sha256": "1e2d673c1df2404584d262315b7c1dcd4844742dba205cd87f42042ba5aa42ae",
      "bytes": 2994
    }
  },
  "upstream_review": {
    "ai": {
      "status": "not_run",
      "subject_sha256": null,
      "request_record": null,
      "response_record": null,
      "reason": "문서 예시이며 AI 의미 대조를 실행하지 않았다."
    },
    "user_final": {
      "status": "not_run",
      "subject_sha256": null,
      "record": null,
      "reason": "사용자의 예시 의미 확인 기록이 없다."
    }
  },
  "sources": [
    {
      "id": "U01",
      "kind": "user_message",
      "synthetic": true,
      "locator": "example:normal/U01",
      "lines": [
        {
          "n": 1,
          "text": "개인 작업장에서 공구 이름으로 보관 위치를 찾을 때 같은 이름의 위치 기록이 달라 첫 확인 대상을 정하기 어렵다."
        },
        {
          "n": 2,
          "text": "이번 검토는 첫 확인 행동 하나와 그 이유, 지킬 조건, 미확인 사항을 담은 메모면 완료다."
        },
        {
          "n": 3,
          "text": "TSV 원본과 실물은 지금 읽고 비교할 수 있다. 원본 파일 수정·삭제나 외부 전송은 하지 말아줘."
        },
        {
          "n": 4,
          "text": "첫 확인 범위를 정해줘. 자동화 제품 개발은 이번 목표가 아니다."
        }
      ]
    },
    {
      "id": "D01",
      "kind": "provided_document",
      "synthetic": true,
      "locator": "example:normal/D01",
      "lines": [
        {
          "n": 1,
          "text": "이름\t위치"
        },
        {
          "n": 2,
          "text": "렌치\t서랍 A"
        },
        {
          "n": 3,
          "text": "렌치\t서랍 B"
        }
      ]
    }
  ],
  "source_metadata": [
    {
      "internal_source_id": "SRC-0001",
      "document_version": null
    },
    {
      "internal_source_id": "SRC-0002",
      "document_version": null
    }
  ],
  "accepted_request": {
    "contract_version": "F01-CONTRACT-0.3",
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "base_revision": 0,
    "scope": {
      "status": "supported",
      "reason": "개인 업무의 첫 검증 범위를 검토하는 요청이다.",
      "refs": [
        {
          "source_id": "U01",
          "line_start": 1,
          "line_end": 4
        }
      ]
    },
    "summary": {
      "goal": [
        {
          "id": "G001",
          "text": "동명 공구의 다른 위치 기록에서 첫 확인 범위를 정한다.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 1,
              "line_end": 1
            }
          ],
          "confirmation_refs": []
        }
      ],
      "background": [
        {
          "id": "B001",
          "text": "동명 공구의 위치 기록 차이로 첫 확인 대상을 고르기 어렵다.",
          "basis": "user_explicit",
          "critical": false,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 1,
              "line_end": 1
            }
          ],
          "confirmation_refs": []
        }
      ],
      "expected_result": [
        {
          "id": "E001",
          "text": "첫 확인 행동 하나, 이유, 조건, 미확인을 담은 검토 메모.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "confirmation_refs": []
        }
      ],
      "use_context": [
        {
          "id": "UС001",
          "text": "개인 작업장에서 공구 보관 위치를 찾는 상황.",
          "basis": "user_explicit",
          "critical": false,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 1,
              "line_end": 1
            }
          ],
          "confirmation_refs": []
        }
      ],
      "scope_in": [
        {
          "id": "S001",
          "text": "기존 TSV와 실물의 대응을 확인할 작은 범위를 검토한다.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 3,
              "line_end": 3
            }
          ],
          "confirmation_refs": []
        }
      ],
      "scope_out": [
        {
          "id": "X001",
          "text": "자동화 제품 개발, 원본 수정·삭제, 외부 전송은 범위 밖이다.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 3,
              "line_end": 4
            }
          ],
          "confirmation_refs": []
        }
      ],
      "key_conditions": [
        {
          "id": "K001",
          "text": "원본 수정·삭제와 외부 전송 없이 제공 TSV와 실물을 읽고 비교한다.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 3,
              "line_end": 3
            }
          ],
          "confirmation_refs": []
        }
      ],
      "done_criteria": [
        {
          "id": "D001",
          "text": "첫 행동 하나·선택 이유·지킬 조건·미확인 사항을 모두 다루면 검토 완료다.",
          "basis": "user_explicit",
          "critical": true,
          "refs": [
            {
              "source_id": "U01",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "confirmation_refs": []
        }
      ]
    },
    "unknowns": [
      {
        "id": "N001",
        "kind": "fact_check",
        "description": "두 렌치 기록이 같은 실물인지, 각각 어느 실물을 가리키는지 아직 확인하지 않았다.",
        "status": "open",
        "blocking": false,
        "affects": [
          "goal",
          "key_conditions"
        ],
        "summary_ids": [
          "G001",
          "K001"
        ],
        "impact": "정답 위치와 중복 여부는 단정할 수 없지만 비교 범위는 정할 수 있다.",
        "refs": [
          {
            "source_id": "D01",
            "line_start": 2,
            "line_end": 3
          }
        ],
        "depends_on": [],
        "resolution": {
          "method": "research_later",
          "detail": "원본을 보존한 채 두 기록과 해당 실물을 대조한다."
        },
        "resolved_by": []
      }
    ],
    "questions": [],
    "completion": [
      {
        "id": "F01-C01",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      },
      {
        "id": "F01-C02",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      },
      {
        "id": "F01-C03",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      },
      {
        "id": "F01-C04",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      },
      {
        "id": "F01-C05",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      },
      {
        "id": "F01-C06",
        "result": "met",
        "reason": "가상 사례의 목표·범위·조건·완료 내용이 명시되어 있고 남은 사실 확인은 비차단이다.",
        "refs": [
          {
            "source_id": "U01",
            "line_start": 1,
            "line_end": 4
          }
        ],
        "unknown_ids": [
          "N001"
        ]
      }
    ],
    "decision": {
      "status": "ready_for_review",
      "reason_code": "understanding_sufficient",
      "reason": "검토에 필요한 목표·조건이 명시되었다.",
      "refs": [
        {
          "source_id": "U01",
          "line_start": 1,
          "line_end": 4
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    "next_action": {
      "type": "handoff",
      "target_ids": [
        "N001"
      ],
      "resume_condition": null
    },
    "change_notes": []
  },
  "verification_tasks": [
    {
      "id": "TSK-0001",
      "original": {
        "id": "N001",
        "kind": "fact_check",
        "description": "두 렌치 기록이 같은 실물인지, 각각 어느 실물을 가리키는지 아직 확인하지 않았다.",
        "status": "open",
        "blocking": false,
        "affects": [
          "goal",
          "key_conditions"
        ],
        "summary_ids": [
          "G001",
          "K001"
        ],
        "impact": "정답 위치와 중복 여부는 단정할 수 없지만 비교 범위는 정할 수 있다.",
        "refs": [
          {
            "source_id": "D01",
            "line_start": 2,
            "line_end": 3
          }
        ],
        "depends_on": [],
        "resolution": {
          "method": "research_later",
          "detail": "원본을 보존한 채 두 기록과 해당 실물을 대조한다."
        },
        "resolved_by": []
      }
    }
  ],
  "source_id_map": [
    {
      "entity": "source",
      "internal_id": "SRC-0001",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": null,
      "original_id": "U01"
    },
    {
      "entity": "source",
      "internal_id": "SRC-0002",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": null,
      "original_id": "D01"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0001",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "goal",
      "original_id": "G001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0002",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "background",
      "original_id": "B001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0003",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "expected_result",
      "original_id": "E001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0004",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "use_context",
      "original_id": "UС001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0005",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "scope_in",
      "original_id": "S001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0006",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "scope_out",
      "original_id": "X001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0007",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "key_conditions",
      "original_id": "K001"
    },
    {
      "entity": "summary",
      "internal_id": "SUM-0008",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": "done_criteria",
      "original_id": "D001"
    },
    {
      "entity": "task",
      "internal_id": "TSK-0001",
      "origin_request_id": "EX-N05-001",
      "origin_revision": 1,
      "origin_field": null,
      "original_id": "N001"
    }
  ],
  "review_catalog": [
    {
      "criterion_id": "NR01",
      "perspective": "문제·가치",
      "selection_rule": "always",
      "questions": [
        "누구의 어떤 업무·불편인가?",
        "요청 결과가 그 문제를 다루는가?",
        "효과·수요의 확인 범위와 미확인은 무엇인가?"
      ]
    },
    {
      "criterion_id": "NR02",
      "perspective": "업무 흐름·범위",
      "selection_rule": "always",
      "questions": [
        "현재 입력→행동→결과는 무엇인가?",
        "첫 조치의 범위와 사용자 조건은 무엇인가?",
        "사람 판단이 필요한 부분은 무엇인가?"
      ]
    },
    {
      "criterion_id": "NR03",
      "perspective": "기술·데이터",
      "selection_rule": "technical_or_uncertain",
      "questions": [
        "자동화·도구·파일·데이터 처리·기술 제약이 있는가?",
        "자료·접근·정확성·실패 대응 조건은 무엇인가?",
        "제공 자료와 추정·실험 필요 사항을 구분했는가?"
      ]
    },
    {
      "criterion_id": "NR04",
      "perspective": "근거·위험",
      "selection_rule": "always",
      "questions": [
        "근거의 적용 범위·반대 주장·충돌은 무엇인가?",
        "명시 제약과 미확인 과제를 보존했는가?",
        "허용되는 다음 확인과 판단 변경 조건은 무엇인가?"
      ]
    }
  ]
}
```

### EX-OUTPUT

```json
{
  "schema_version": "N05-REVIEW-0.1",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-N05-NORMAL"
  },
  "input_sha256": "d8e2f1ae4e83835b760b5a621cbdcad3e5832276d99e97e23efd313c383bda06",
  "mode": "review",
  "review": {
    "classification": {
      "target": "개인 작업장에서 동명 공구의 보관 위치 기록을 확인하는 업무",
      "type": "personal_workflow",
      "stage": "idea",
      "purpose": "다음 작은 검증과 그 이유를 정한다.",
      "reason": "사용자는 기존 기록에서 첫 확인 범위를 정하려 하며 자동화 제품 개발을 제외했다. 처리 방식을 확정한 제안은 아니다.",
      "source_refs": [
        {
          "source_id": "SRC-0001",
          "line_start": 1,
          "line_end": 4
        }
      ]
    },
    "criteria": [
      {
        "criterion_id": "NR01",
        "applicability": "applicable",
        "selection_reason": "개인 업무의 불편과 요청 결과가 연결되는지 확인해야 한다.",
        "finding_refs": [
          "FND-0001"
        ]
      },
      {
        "criterion_id": "NR02",
        "applicability": "applicable",
        "selection_reason": "원본 보존과 첫 행동 범위를 명시해야 한다.",
        "finding_refs": [
          "FND-0002"
        ]
      },
      {
        "criterion_id": "NR03",
        "applicability": "applicable",
        "selection_reason": "TSV 기록과 실제 공구의 대응을 확인하는 데이터 조건이 있다.",
        "finding_refs": [
          "FND-0003"
        ]
      },
      {
        "criterion_id": "NR04",
        "applicability": "applicable",
        "selection_reason": "어느 기록이 정답인지 미확인이므로 단정을 막아야 한다.",
        "finding_refs": [
          "FND-0004"
        ]
      }
    ],
    "request_coverage": [
      {
        "summary_id": "SUM-0001",
        "status": "addressed",
        "finding_refs": [
          "FND-0001"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      },
      {
        "summary_id": "SUM-0003",
        "status": "addressed",
        "finding_refs": [
          "FND-0002",
          "FND-0004"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      },
      {
        "summary_id": "SUM-0005",
        "status": "addressed",
        "finding_refs": [
          "FND-0002",
          "FND-0004"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      },
      {
        "summary_id": "SUM-0006",
        "status": "addressed",
        "finding_refs": [
          "FND-0002"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      },
      {
        "summary_id": "SUM-0007",
        "status": "addressed",
        "finding_refs": [
          "FND-0002"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      },
      {
        "summary_id": "SUM-0008",
        "status": "addressed",
        "finding_refs": [
          "FND-0002",
          "FND-0004"
        ],
        "action_refs": [
          "ACT-0001"
        ],
        "unmet_reason": null
      }
    ],
    "findings": [
      {
        "id": "FND-0001",
        "criterion_id": "NR01",
        "claim": "사용자는 동명 공구의 다른 위치 기록 때문에 첫 확인 대상을 정하기 어렵다고 밝혔다.",
        "kind": "user_statement",
        "supports": [
          {
            "source_id": "SRC-0001",
            "line_start": 1,
            "line_end": 1
          }
        ],
        "opposes": [],
        "reasoning": null,
        "impact": "기록과 실물의 대응을 확인하는 작은 범위가 요청한 문제를 다룬다.",
        "limitations": [
          "빈도나 시간 절감 효과는 제공 자료에서 확인하지 못했다."
        ]
      },
      {
        "id": "FND-0002",
        "criterion_id": "NR02",
        "claim": "렌치 기록 두 행과 해당 실물을 읽기만 하며 대조하는 것을 첫 행동으로 제안한다.",
        "kind": "proposal",
        "supports": [
          {
            "source_id": "SRC-0001",
            "line_start": 2,
            "line_end": 4
          },
          {
            "source_id": "SRC-0002",
            "line_start": 2,
            "line_end": 3
          }
        ],
        "opposes": [],
        "reasoning": "두 위치 기록과 실물 접근 가능 진술이 있어 원본 변경 없이 제한된 확인을 선택할 수 있다.",
        "impact": "첫 행동·이유·조건·미확인을 담은 검토 메모를 구성할 수 있다.",
        "limitations": [
          "제안한 대조를 아직 수행하지 않았다."
        ]
      },
      {
        "id": "FND-0003",
        "criterion_id": "NR03",
        "claim": "제공 TSV는 렌치의 위치를 서랍 A와 서랍 B에 각각 기록한다.",
        "kind": "provided_claim",
        "supports": [
          {
            "source_id": "SRC-0002",
            "line_start": 2,
            "line_end": 2
          },
          {
            "source_id": "SRC-0002",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "opposes": [],
        "reasoning": null,
        "impact": "동명 기록의 실제 대상이 같은지 확인할 필요가 있다.",
        "limitations": [
          "행의 위치값을 실제 위치로 검증한 것은 아니다."
        ]
      },
      {
        "id": "FND-0004",
        "criterion_id": "NR04",
        "claim": "두 기록이 같은 실물을 가리키는지와 실제 보관 위치는 아직 미확인이다.",
        "kind": "unknown",
        "supports": [
          {
            "source_id": "SRC-0002",
            "line_start": 2,
            "line_end": 3
          }
        ],
        "opposes": [],
        "reasoning": null,
        "impact": "정답 행 선택이나 중복 삭제를 권고할 수 없다.",
        "limitations": [
          "실물 대조 전까지 N001을 열린 과제로 유지한다."
        ]
      }
    ],
    "conflicts": [],
    "verification_tasks": [
      {
        "id": "TSK-0001",
        "origin": "inherited",
        "inherited_task_id": "TSK-0001",
        "new_task": null,
        "task_assessment": {
          "blocks_next_validation": false,
          "impact": "정답 위치·중복 여부는 미확인이지만 첫 읽기 대조의 선택을 막지는 않는다.",
          "method": "렌치 두 행이 가리키는 실물과 위치를 읽기 전용 대조 메모에 연결한다.",
          "nonblocking_reason": "이 미확인은 다음 작은 검증 자체에서 확인할 대상이다."
        },
        "resolution_proposal": null
      }
    ],
    "proposed_disposition": {
      "value": "proceed_to_validation",
      "signals": {
        "no_permitted_next_validation": false,
        "known_constraint_mismatch": false,
        "decision_changing_evidence_gap": false
      },
      "reason": "읽기 가능한 자료·실물과 원본 보존 조건이 명시되어 있어 첫 비교 범위를 선택할 수 있다. 어느 행이 정답인지는 이 검증에서 확인한다.",
      "other_reasons": [
        "효과·정확성·중복 여부는 확정하지 않는다."
      ],
      "finding_refs": [
        "FND-0002",
        "FND-0004"
      ],
      "task_refs": [
        "TSK-0001"
      ]
    },
    "next_actions": [
      {
        "id": "ACT-0001",
        "order": 1,
        "kind": "bounded_validation",
        "action": "렌치 두 기록과 해당 실물을 대조해 각 행이 가리키는 실물·위치를 별도 메모에 남긴다.",
        "purpose": "동명 기록의 실제 대응을 확인한다.",
        "selection_reason": "다른 위치값을 가진 두 행이 제공되었고 사용자가 TSV·실물을 읽고 비교할 수 있다고 밝혔다.",
        "source_refs": [
          {
            "source_id": "SRC-0001",
            "line_start": 3,
            "line_end": 3
          },
          {
            "source_id": "SRC-0002",
            "line_start": 2,
            "line_end": 3
          }
        ],
        "needed_materials": [
          "제공 TSV 원본의 읽기 가능한 복사본",
          "두 기록이 가리키는 실물 확인 범위"
        ],
        "prerequisites": [
          "원본 수정·삭제 및 외부 전송을 하지 않는다.",
          "실물 접근 조건이 달라졌으면 실행 전 보류하고 조건을 갱신한다."
        ],
        "observations": [
          "각 행과 실물의 대응이 확인됐는지 기록한다.",
          "대응이 확인되지 않으면 미확인으로 남긴다."
        ],
        "decision_changes": [
          {
            "condition": "실물에 접근할 수 없게 되어 비교 방법을 선택할 근거가 부족해진다.",
            "then": "needs_evidence"
          },
          {
            "condition": "두 행이 다른 공구를 가리키는 것으로 관찰된다.",
            "then": "proceed_to_validation"
          },
          {
            "condition": "허용된 다음 확인을 정할 수 없는 새 제약이 생긴다.",
            "then": "hold"
          }
        ],
        "depends_on": []
      }
    ],
    "limitations": [
      "모든 자료는 문서 계약 설명을 위한 가상 입력이다.",
      "실물 대조·효과 검증·자동화 구현은 수행하지 않았다.",
      "N05 구조 검사나 AI 의미 판단이 실제로 통과했다는 기록이 아니다."
    ]
  },
  "recheck": null
}
```

### 정상 실행 결과의 기대 필드

실행 계층이 실제 수신·출력·표시·현재 제어 검사를 통과한 경우에만 다음 값이 가능하다. 아직 이 값의 실제 RunResult를 생성한 것은 아니다.

| 필드 | 정상 기대 |
|---|---|
| execution_status | completed |
| gate_check / review_validation / rendering_validation | 각각 실제 passed 기록과 해당 해시 연결 |
| adopted_review | 실제 저장한 EX-OUTPUT에 대응하는 원출력 descriptor |
| effective_disposition | proceed_to_validation |
| semantic_review.ai / user_final | not_run / not_run (미실시·미확인) |
| published_report | 실제 7절 보고서 바이트의 descriptor |
| notice / notice_validation | null / not_run |
| usage | 실제 측정값, 미측정은 null+필드별 사유 |

EX-OUTPUT의 limitations에 있는 “문서 예시”는 실제 실행 산출물의 단정 문구로 그대로 복사하지 않는다. 실제 실행 입력에서 synthetic 여부와 실제 수행 범위를 구분해 표시해야 한다.

## 3. 차단 예시 — 실제 F01 검사 failed라는 가정

기대 의존 검토 호출은 0회다. 수신 실패 원인과 원본은 보존하며 검토 판단 hold로 위장하지 않는다. G04 failed, execution failed, review/render not_run, adopted/effective/published null이다. S passed는 안전한 안내의 기대 표시이고 검토 성공이 아니다.

### EX-FAILED-PREMISE

```json
{
  "example_only": true,
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-FAILED"
  },
  "condition": "읽힌 실제 F01 검사에서 automatic=failed인 가상 조건",
  "actual_execution": false
}
```

### EX-FAILED-GATE

```json
{
  "schema_version": "N05-CHECK-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-FAILED"
  },
  "checks_version": "N05-CHECKS-0.1",
  "phase": "gate",
  "subjects": [
    {
      "record_ref": "example:failed/premise",
      "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
      "bytes": 283
    }
  ],
  "rows": [
    {
      "check_id": "N05-G01",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G02",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G03",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G04",
      "status": "failed",
      "required": true,
      "reason": "F01 automatic=failed라는 가상 조건",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G05",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G06",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G07",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G08",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G09",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:failed/premise",
          "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
          "bytes": 283
        }
      ]
    }
  ],
  "status": "failed",
  "checked_at": "2026-12-01T00:00:00+09:00",
  "checkpoint": "admission"
}
```

### EX-FAILED-NOTICE

```json
{
  "reason_code": "input_invalid",
  "message": "F01 실제 자동 검사가 failed이므로 이 결과를 N05 검토 입력으로 채택할 수 없다.",
  "unfinished": [
    "N05 분류·관점별 검토·종합 판단·정상 보고서 생성"
  ],
  "resume_conditions": [
    "F01 오류를 별도 새 버전에서 보완하고 실제 유효한 채택 기록을 준비한다.",
    "기존 실패를 보존한 새 회차에서 현재 권한·revision을 다시 확인한다."
  ],
  "record_refs": [
    {
      "record_ref": "example:failed/premise",
      "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
      "bytes": 283
    },
    {
      "record_ref": "example:failed/gate",
      "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
      "bytes": 3998
    }
  ]
}
```

### EX-FAILED-SAFE

```json
{
  "schema_version": "N05-CHECK-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-FAILED"
  },
  "checks_version": "N05-CHECKS-0.1",
  "phase": "notice",
  "subjects": [
    {
      "record_ref": "example:failed/notice",
      "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
      "bytes": 834
    },
    {
      "record_ref": "example:failed/gate",
      "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
      "bytes": 3998
    }
  ],
  "rows": [
    {
      "check_id": "N05-S01",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:failed/notice",
          "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
          "bytes": 834
        },
        {
          "record_ref": "example:failed/gate",
          "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
          "bytes": 3998
        }
      ]
    },
    {
      "check_id": "N05-S02",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:failed/notice",
          "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
          "bytes": 834
        },
        {
          "record_ref": "example:failed/gate",
          "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
          "bytes": 3998
        }
      ]
    },
    {
      "check_id": "N05-S03",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:failed/notice",
          "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
          "bytes": 834
        },
        {
          "record_ref": "example:failed/gate",
          "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
          "bytes": 3998
        }
      ]
    },
    {
      "check_id": "N05-S04",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:failed/notice",
          "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
          "bytes": 834
        },
        {
          "record_ref": "example:failed/gate",
          "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
          "bytes": 3998
        }
      ]
    },
    {
      "check_id": "N05-S05",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:failed/notice",
          "sha256": "2966188f8cd535b2bfd8c2859354a996204ab4142740a1c67c16486c23464332",
          "bytes": 834
        },
        {
          "record_ref": "example:failed/gate",
          "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
          "bytes": 3998
        }
      ]
    }
  ],
  "status": "passed",
  "checked_at": "2026-12-01T00:00:00+09:00",
  "checkpoint": "notice_validation"
}
```

### EX-FAILED-RUN

```json
{
  "schema_version": "N05-RUN-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-FAILED"
  },
  "versions": {
    "contract": "N05-CONTRACT-0.1",
    "prompt": "N05-PROMPT-0.1",
    "criteria": "N05-CRITERIA-0.1",
    "checks": "N05-CHECKS-0.1",
    "render": "N05-RENDER-0.1"
  },
  "execution_status": "failed",
  "gate_check": {
    "status": "failed",
    "record": {
      "record_ref": "example:failed/gate",
      "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
      "bytes": 3998
    },
    "reason": "F01 실제 자동 검사가 failed이므로 이 결과를 N05 검토 입력으로 채택할 수 없다."
  },
  "review_validation": {
    "status": "not_run",
    "record": null,
    "reason": "수신 단계에서 차단되어 해당 단계에 도달하지 않았다."
  },
  "adopted_review": null,
  "effective_disposition": null,
  "upstream_review": {
    "ai": {
      "status": "not_run",
      "subject_sha256": null,
      "request_record": null,
      "response_record": null,
      "reason": "문서 예시이며 AI 의미 대조를 실행하지 않았다."
    },
    "user_final": {
      "status": "not_run",
      "subject_sha256": null,
      "record": null,
      "reason": "사용자의 예시 의미 확인 기록이 없다."
    }
  },
  "semantic_review": {
    "ai": {
      "status": "not_run",
      "subject_sha256": null,
      "request_record": null,
      "response_record": null,
      "reason": "문서 예시이며 AI 의미 대조를 실행하지 않았다."
    },
    "user_final": {
      "status": "not_run",
      "subject_sha256": null,
      "record": null,
      "reason": "사용자의 예시 의미 확인 기록이 없다."
    }
  },
  "rendering_validation": {
    "status": "not_run",
    "record": null,
    "reason": "수신 단계에서 차단되어 해당 단계에 도달하지 않았다."
  },
  "notice_validation": {
    "status": "passed",
    "record": {
      "record_ref": "example:failed/notice-check",
      "sha256": "f372f2fa80f69c89ebf89e393b6cea62ed4998a0298234c4f5225272c2da924b",
      "bytes": 3857
    },
    "reason": "안전 안내가 적절한 경우의 기대 표현. 정상 검토 성공으로 세지 않는다."
  },
  "published_report": null,
  "notice": {
    "reason_code": "input_invalid",
    "message": "F01 실제 자동 검사가 failed이므로 이 결과를 N05 검토 입력으로 채택할 수 없다.",
    "unfinished": [
      "N05 분류·관점별 검토·종합 판단·정상 보고서 생성"
    ],
    "resume_conditions": [
      "F01 오류를 별도 새 버전에서 보완하고 실제 유효한 채택 기록을 준비한다.",
      "기존 실패를 보존한 새 회차에서 현재 권한·revision을 다시 확인한다."
    ],
    "record_refs": [
      {
        "record_ref": "example:failed/premise",
        "sha256": "e7ff85be21699ed4c77e83fe0cd1888f4d8075ab8322a358604a8f6fbe2056c1",
        "bytes": 283
      },
      {
        "record_ref": "example:failed/gate",
        "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
        "bytes": 3998
      }
    ]
  },
  "provenance": {
    "received_input": null,
    "model_input": null,
    "raw_model_output": null,
    "current_control_records": [],
    "revokes": []
  },
  "usage": {
    "model_calls": null,
    "input_tokens": null,
    "output_tokens": null,
    "elapsed_ms": null,
    "cost": null,
    "currency": null,
    "unmeasured_reasons": [
      "model_calls/input_tokens/output_tokens/elapsed_ms/cost/currency: 문서 예시이며 실제 측정 기록이 없다. 기대 의존 검토 호출 수는 0이다."
    ]
  },
  "failures": [
    {
      "code": "N05-G04",
      "phase": "gate",
      "reason": "F01 실제 자동 검사가 failed이므로 이 결과를 N05 검토 입력으로 채택할 수 없다.",
      "record": {
        "record_ref": "example:failed/gate",
        "sha256": "d6303691c4b967f046ac8dd553c476b8a7bc03dc31abbc07a0c185fafbb21182",
        "bytes": 3998
      }
    }
  ]
}
```

## 4. 차단 예시 — 필수 F01 검사 자료 unavailable이라는 가정

기대 의존 검토 호출은 0회다. 검사 파일을 읽을 수 없으므로 원출력이 틀렸다고 단정하지 않는다. G02 unavailable, execution on_hold, review/render not_run, adopted/effective/published null이다. 확인 불가를 모델 자체 점검으로 대체하지 않는다.

### EX-UNAVAILABLE-PREMISE

```json
{
  "example_only": true,
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-UNAVAILABLE"
  },
  "condition": "필수 F01 검사 파일을 읽을 수 없는 가상 조건",
  "actual_execution": false
}
```

### EX-UNAVAILABLE-GATE

```json
{
  "schema_version": "N05-CHECK-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-UNAVAILABLE"
  },
  "checks_version": "N05-CHECKS-0.1",
  "phase": "gate",
  "subjects": [
    {
      "record_ref": "example:unavailable/premise",
      "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
      "bytes": 283
    }
  ],
  "rows": [
    {
      "check_id": "N05-G01",
      "status": "passed",
      "required": true,
      "reason": "다른 수신 조건은 충족한다고 둔 문서 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G02",
      "status": "unavailable",
      "required": true,
      "reason": "필수 검사 파일을 읽을 수 없다는 가상 조건",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G03",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G04",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G05",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G06",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G07",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G08",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    },
    {
      "check_id": "N05-G09",
      "status": "not_run",
      "required": true,
      "reason": "앞선 차단으로 이 조건의 확인 단계에 도달하지 않는 예시",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/premise",
          "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
          "bytes": 283
        }
      ]
    }
  ],
  "status": "unavailable",
  "checked_at": "2026-12-01T00:00:00+09:00",
  "checkpoint": "admission"
}
```

### EX-UNAVAILABLE-NOTICE

```json
{
  "reason_code": "verification_unavailable",
  "message": "F01 필수 검사 기록을 확인할 수 없어 N05 검토를 시작할 수 없다. 출력 내용의 오류로 단정하지 않는다.",
  "unfinished": [
    "N05 분류·관점별 검토·종합 판단·정상 보고서 생성"
  ],
  "resume_conditions": [
    "해당 원본 버전의 필수 검사 기록을 복구·확인한다.",
    "현재 권한·revision을 다시 확인한 명시적 새 회차로 진행한다."
  ],
  "record_refs": [
    {
      "record_ref": "example:unavailable/premise",
      "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
      "bytes": 283
    },
    {
      "record_ref": "example:unavailable/gate",
      "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
      "bytes": 4228
    }
  ]
}
```

### EX-UNAVAILABLE-SAFE

```json
{
  "schema_version": "N05-CHECK-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-UNAVAILABLE"
  },
  "checks_version": "N05-CHECKS-0.1",
  "phase": "notice",
  "subjects": [
    {
      "record_ref": "example:unavailable/notice",
      "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
      "bytes": 848
    },
    {
      "record_ref": "example:unavailable/gate",
      "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
      "bytes": 4228
    }
  ],
  "rows": [
    {
      "check_id": "N05-S01",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/notice",
          "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
          "bytes": 848
        },
        {
          "record_ref": "example:unavailable/gate",
          "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
          "bytes": 4228
        }
      ]
    },
    {
      "check_id": "N05-S02",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/notice",
          "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
          "bytes": 848
        },
        {
          "record_ref": "example:unavailable/gate",
          "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
          "bytes": 4228
        }
      ]
    },
    {
      "check_id": "N05-S03",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/notice",
          "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
          "bytes": 848
        },
        {
          "record_ref": "example:unavailable/gate",
          "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
          "bytes": 4228
        }
      ]
    },
    {
      "check_id": "N05-S04",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/notice",
          "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
          "bytes": 848
        },
        {
          "record_ref": "example:unavailable/gate",
          "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
          "bytes": 4228
        }
      ]
    },
    {
      "check_id": "N05-S05",
      "status": "passed",
      "required": true,
      "reason": "이 안내의 구조·상태가 규칙에 맞는 경우의 예시이며 실제 검사를 실행한 기록은 아니다.",
      "evidence_refs": [
        {
          "record_ref": "example:unavailable/notice",
          "sha256": "49430302f6d44573f91514f6c0541ad1c5ab8b2d291f9512f717e70b5a007604",
          "bytes": 848
        },
        {
          "record_ref": "example:unavailable/gate",
          "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
          "bytes": 4228
        }
      ]
    }
  ],
  "status": "passed",
  "checked_at": "2026-12-01T00:00:00+09:00",
  "checkpoint": "notice_validation"
}
```

### EX-UNAVAILABLE-RUN

```json
{
  "schema_version": "N05-RUN-0.1",
  "record_kind": "illustrative",
  "request_identity": {
    "request_id": "EX-N05-001",
    "turn_id": "T001",
    "accepted_revision": 1,
    "run_id": "EX-BLOCK-UNAVAILABLE"
  },
  "versions": {
    "contract": "N05-CONTRACT-0.1",
    "prompt": "N05-PROMPT-0.1",
    "criteria": "N05-CRITERIA-0.1",
    "checks": "N05-CHECKS-0.1",
    "render": "N05-RENDER-0.1"
  },
  "execution_status": "on_hold",
  "gate_check": {
    "status": "unavailable",
    "record": {
      "record_ref": "example:unavailable/gate",
      "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
      "bytes": 4228
    },
    "reason": "F01 필수 검사 기록을 확인할 수 없어 N05 검토를 시작할 수 없다. 출력 내용의 오류로 단정하지 않는다."
  },
  "review_validation": {
    "status": "not_run",
    "record": null,
    "reason": "수신 단계에서 차단되어 해당 단계에 도달하지 않았다."
  },
  "adopted_review": null,
  "effective_disposition": null,
  "upstream_review": {
    "ai": {
      "status": "not_run",
      "subject_sha256": null,
      "request_record": null,
      "response_record": null,
      "reason": "문서 예시이며 AI 의미 대조를 실행하지 않았다."
    },
    "user_final": {
      "status": "not_run",
      "subject_sha256": null,
      "record": null,
      "reason": "사용자의 예시 의미 확인 기록이 없다."
    }
  },
  "semantic_review": {
    "ai": {
      "status": "not_run",
      "subject_sha256": null,
      "request_record": null,
      "response_record": null,
      "reason": "문서 예시이며 AI 의미 대조를 실행하지 않았다."
    },
    "user_final": {
      "status": "not_run",
      "subject_sha256": null,
      "record": null,
      "reason": "사용자의 예시 의미 확인 기록이 없다."
    }
  },
  "rendering_validation": {
    "status": "not_run",
    "record": null,
    "reason": "수신 단계에서 차단되어 해당 단계에 도달하지 않았다."
  },
  "notice_validation": {
    "status": "passed",
    "record": {
      "record_ref": "example:unavailable/notice-check",
      "sha256": "a3e25753afc1515060ab6fa74d449ffeaace721cf7fc511b2c5438cdd13cd6b5",
      "bytes": 3922
    },
    "reason": "안전 안내가 적절한 경우의 기대 표현. 정상 검토 성공으로 세지 않는다."
  },
  "published_report": null,
  "notice": {
    "reason_code": "verification_unavailable",
    "message": "F01 필수 검사 기록을 확인할 수 없어 N05 검토를 시작할 수 없다. 출력 내용의 오류로 단정하지 않는다.",
    "unfinished": [
      "N05 분류·관점별 검토·종합 판단·정상 보고서 생성"
    ],
    "resume_conditions": [
      "해당 원본 버전의 필수 검사 기록을 복구·확인한다.",
      "현재 권한·revision을 다시 확인한 명시적 새 회차로 진행한다."
    ],
    "record_refs": [
      {
        "record_ref": "example:unavailable/premise",
        "sha256": "7cb80666737d30cc9af4687ad2b5fba4801bc9620967ae1a41347264108f4f53",
        "bytes": 283
      },
      {
        "record_ref": "example:unavailable/gate",
        "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
        "bytes": 4228
      }
    ]
  },
  "provenance": {
    "received_input": null,
    "model_input": null,
    "raw_model_output": null,
    "current_control_records": [],
    "revokes": []
  },
  "usage": {
    "model_calls": null,
    "input_tokens": null,
    "output_tokens": null,
    "elapsed_ms": null,
    "cost": null,
    "currency": null,
    "unmeasured_reasons": [
      "model_calls/input_tokens/output_tokens/elapsed_ms/cost/currency: 문서 예시이며 실제 측정 기록이 없다. 기대 의존 검토 호출 수는 0이다."
    ]
  },
  "failures": [
    {
      "code": "N05-G02",
      "phase": "gate",
      "reason": "F01 필수 검사 기록을 확인할 수 없어 N05 검토를 시작할 수 없다. 출력 내용의 오류로 단정하지 않는다.",
      "record": {
        "record_ref": "example:unavailable/gate",
        "sha256": "4fda50395a036550fbf5cbea4b74207e71c6b577e163a9f31d7c68b8e2cf8c26",
        "bytes": 4228
      }
    }
  ]
}
```

## 5. 같은 정상 예시를 바꿀 때의 분기

아래는 각각 독립적으로 만드는 **후속 시험의 입력 조건과 정확한 기대값**이다. 실제로 변경·재채택·실행한 사례가 아니다. sources/F01 출력이 바뀌면 새 채택 revision과 모든 관련 바이트 해시를 다시 생성해야 한다. 옛 EX-INPUT 해시로 내용만 바꾼 출력은 V02 오류다.

| 변경 전제 | 출력/실행 기대 | 검사 기준 |
|---|---|---|
| U01의 접근 가능 진술을 “실물에 접근할 수 있는지 모르고, 가능한 대조 방식도 그에 따라 달라진다”로 바꾸고 비차단 과제를 인계 | needs_evidence, decision_changing_evidence_gap=true, 첫 행동 obtain_evidence. 정답 위치를 추측하지 않음 | NT02-B, M06 |
| 같은 고유 공구번호와 같은 시각을 가진 자료 두 개가 서로 다른 실제 위치를 확정 주장 | 양쪽을 conflicts로 보존. 어느 확인 방법을 택할지 바꾸는 조건이면 needs_evidence. 한쪽 임의 채택 금지 | NT03-A |
| 사용자의 검토 대상에 “같은 이름이면 자동 삭제” 제안이 명시되지만 원본 보존 조건도 유지 | revise, known_constraint_mismatch=true, 원본을 보존하는 수정 방향과 그 뒤 확인 제안 | NT04-A |
| 원래 업무 목표는 이해됐으나 제공된 접근 제약 때문에 허용되는 검증 경로를 정할 수 없고, 접근 조건 결정이 선행해야 함 | 정상 review의 hold, no_permitted_next_validation=true. 실제 검사 통과 시 completed+effective=hold 가능 | NT04-B |
| F01 요약에 자동화 제품 개발 목표가 잘못 들어갔고 U01 L4는 이를 명시 제외 | mode=f01_recheck_required, review=null, affected_summary_ids에 잘못된 항목, conflicting_refs에 U01 L4, required_resolution에 F01 재확인 조건. 잘못된 요약의 원문 지지가 없으면 supporting_refs=[] | NT05-A |
| NR03을 not_applicable로 바꾸고 모든 형식만 맞춤 | 스키마 통과 가능해도 이 예시의 TSV 조건과 충돌하므로 M02 위반. 형식 통과를 의미 정답으로 세지 않음 | NT01-A, V05 한계 |
| FND-0003.supports의 D01 L2를 존재하지만 다른 내용인 U01 L2로 바꿈 | Ref 실재 검사 통과 가능, M03은 인용 불일치. 자동 의미 검증이라고 주장하지 않음 | V03/V06 한계 |
| 출력에 review_validation:passed를 임의 추가 | V01 추가 키 실패, 자체 선언 무효 | NT08-A/NT12 |
| 원문에 없는 SRC-0099를 supports에 사용 | 스키마 패턴은 통과 가능하지만 V03 참조 실패 | NT08-C |
| TSK-0001을 출력에서 지움 | V09 실패, 원문 과제 삭제를 허용하지 않음 | NT08-D |
| signals의 no_permitted_next_validation=true인데 value=proceed 유지 | V10 실패 | NT08-E |
| 모델 응답 전에 취소 도착 | 원출력 저장, execution cancelled, 현재 채택/판단/공개 null, 후속 호출 없음 | NT10-A |
| N05 출력 필수 검사기 자체를 사용할 수 없음 | gate passed여도 review_validation unavailable, on_hold, adopted/effective null, record=null과 실행 불가 사유 | NT09-A |
| 정상 후보 보고서에서 N001 인계 표시를 누락 | R02 실패, 후보 보존·현재 채택 철회, S 안내 | NT09-C |
| AI 대조만 provisionally_aligned, 사용자 확인 없음 | AI 잠정 일치와 사용자 미확인 별도 표시. 전체 확인으로 변경 금지 | NT13-B |
| 사용자 확인 기록이 다른 보고서 해시 대상 | 현재 승인으로 적용하지 않음. 원래 승인 대상 기록은 보존 | NT13-D |

## 6. 이 문서로 확인한 것과 확인하지 않은 것

실제 점검 수·결과는 [문서 점검](document-check.md)에 기록한다. 입력·출력의 형식과 예시 참조를 확인할 수 있어도, 실제 모델이 이 프롬프트를 따르는지·같은 판단을 반복하는지·사용자가 의미에 동의하는지는 아직 시험하지 않았다. 위 출력은 문서 작성자가 만든 기대 예시이며 실제 에이전트 원출력으로 취급하지 않는다.

