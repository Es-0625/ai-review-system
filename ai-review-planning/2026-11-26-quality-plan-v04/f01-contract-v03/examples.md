# F01 규약 0.3 — 가상 입력·출력 예시

> **모든 원문·상태·예산·권한·전달 기록은 설명용 가상 값이다. 실제 에이전트 실행 결과가 아니다.**  
> 기준: [규약](README.md), [프롬프트](prompts.md). 이 문서는 개발·이해용이며 독립 평가 자료로 집계하지 않는다.

이번 0.3 예시는 [규약 0.2의 가상 예시](../../2026-11-26-quality-plan-v03/f01-contract-v02/examples.md)의 사용자 원문·기대 판단을 보존해 별도 복사했다. 규약 버전과 입력 budget을 record_only/not_applicable로 변경했다. 과거 실제 실험 원출력을 수정한 것이 아니다. [전체 계획 0.4](../README.md)의 **Q01 일관성 → Q02 정확성 → Q03 비용관리**를 적용한다.

각 JSON 블록은 생략 기호 없는 전체 객체다. 입력 budget의 record_only/not_applicable과 전달 sent는 가상 상황의 전제이며 실제 실행 증거로 복사할 수 없다. 실제 실행에는 현재 권한·모드·적용 제한 확인과 원본·전달 증거가 필요하다. 임의 수치 상한을 새로 정할 필요는 없다.

2절과 3절은 **같은 첫 질문에서 갈라지는 서로 다른 가상 답변 분기**다. ready 다음에 다시 hold가 실행된 기록이 아니다. 두 후속 입력에 같은 이전 채택 출력을 넣어 비교 조건을 맞췄다. 아래 “출력”은 작성한 기대 형태이며 모델이 생성한 결과가 아니다.

## 1. 필수 업무 범위를 질문하는 경우

목표와 결과 형식·제약은 있지만 구체적인 업무 대상은 미정이다. 질문을 제안하는 상태는 clarifying이다. 실제 검사를 거쳐 Q001이 전달됐을 때에만 waiting_user로 기록한다.

### 입력 A1

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T001",
  "base_revision": 0,
  "event": {
    "kind": "new_request",
    "source_ids": [
      "U001"
    ],
    "reply_to": []
  },
  "sources": [
    {
      "id": "U001",
      "kind": "user_message",
      "synthetic": true,
      "locator": "가상 대화 U001",
      "lines": [
        {
          "n": 1,
          "text": "개인 업무에서 반복되는 자료 정리 시간을 줄이는 자동화 아이디어를 검토하고 싶어."
        },
        {
          "n": 2,
          "text": "어떤 정리 작업을 먼저 대상으로 삼을지는 아직 정하지 못했어."
        },
        {
          "n": 3,
          "text": "이번에는 내가 제공한 자료만 쓰고 외부 전송·설치·구현은 하지 마."
        },
        {
          "n": 4,
          "text": "결과는 Markdown으로 문제점·미확인 사항·다음 검증을 정리해줘."
        },
        {
          "n": 5,
          "text": "내가 정한 업무 대상과 제약이 반영되고, 확인된 내용과 추정이 구분되면 이번 검토가 충분해."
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

### 기대 출력 A1

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T001",
  "base_revision": 0,
  "scope": {
    "status": "supported",
    "reason": "개인 업무의 자료 정리 자동화 아이디어를 검토하려는 요청이다.",
    "refs": [
      {
        "source_id": "U001",
        "line_start": 1,
        "line_end": 1
      }
    ]
  },
  "summary": {
    "goal": [
      {
        "id": "G001",
        "text": "개인 업무의 반복적인 자료 정리 시간을 줄일 자동화 아이디어를 검토한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 1
          }
        ],
        "confirmation_refs": []
      }
    ],
    "background": [],
    "expected_result": [
      {
        "id": "R001",
        "text": "문제점·미확인 사항·다음 검증을 담은 Markdown 검토 결과를 받는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 4,
            "line_end": 4
          }
        ],
        "confirmation_refs": []
      }
    ],
    "use_context": [],
    "scope_in": [
      {
        "id": "I001",
        "text": "개인 업무의 자료 정리 자동화를 검토하되 구체적인 정리 작업은 미정이다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 2
          }
        ],
        "confirmation_refs": []
      }
    ],
    "scope_out": [],
    "key_conditions": [
      {
        "id": "K001",
        "text": "제공 자료만 사용한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K002",
        "text": "외부 전송을 하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K003",
        "text": "설치하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K004",
        "text": "구현하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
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
        "text": "선정한 업무 대상과 명시 제약이 검토 결과에 반영돼야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "D002",
        "text": "확인된 내용과 추정을 구분해야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      }
    ]
  },
  "unknowns": [
    {
      "id": "N001",
      "kind": "user_decision",
      "description": "먼저 검토할 구체적인 자료 정리 작업이 정해지지 않았다.",
      "status": "open",
      "blocking": true,
      "affects": [
        "scope_in"
      ],
      "summary_ids": [
        "I001"
      ],
      "impact": "작업에 따라 필요한 자료와 문제점·검토 기준이 달라진다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        }
      ],
      "depends_on": [],
      "resolution": {
        "method": "ask_user",
        "detail": "어떤 정리 작업을 먼저 검토할지 사용자가 선택한다."
      },
      "resolved_by": []
    }
  ],
  "questions": [
    {
      "id": "Q001",
      "unknown_ids": [
        "N001"
      ],
      "text": "먼저 검토할 자료 정리 작업은 무엇인가요? 아래 예시를 고르거나 직접 설명해도 되고, 아직 모르겠다고 답해도 됩니다.",
      "purpose": "선택한 업무에 맞춰 검토 범위와 필요한 자료를 정하기 위해 묻는다.",
      "prerequisite_ids": [],
      "options": [
        "문서 파일 찾기·분류",
        "회의 메모 정리",
        "메일에서 할 일 정리"
      ],
      "recommendation": null,
      "repeat_reason": null
    }
  ],
  "completion": [
    {
      "id": "F01-C01",
      "result": "met",
      "reason": "반복적인 자료 정리 시간을 줄일 아이디어 검토와 결과 형식은 직접 명시됐다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 1,
          "line_end": 1
        },
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 4
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C02",
      "result": "not_met",
      "reason": "필수 제약은 명시됐지만 구체적인 업무 범위가 미정이다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 3
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C03",
      "result": "met",
      "reason": "현재 검토의 산출물과 충분하다고 볼 기준은 명시됐다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 5
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C04",
      "result": "not_met",
      "reason": "업무 범위를 바꾸는 차단 미확인 N001이 남아 있다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C05",
      "result": "met",
      "reason": "미정인 업무 범위와 해결할 질문을 공개했고 없는 사실을 채우지 않았다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C06",
      "result": "met",
      "reason": "요약은 직접 발언을 재서술했으며 AI가 새 핵심 조건을 추가하지 않았다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 1,
          "line_end": 5
        }
      ],
      "unknown_ids": []
    }
  ],
  "decision": {
    "status": "clarifying",
    "reason_code": "needs_user_decision",
    "reason": "사용자가 선택할 수 있는 구체적인 업무 범위가 먼저 필요하다.",
    "unknown_ids": [
      "N001"
    ],
    "refs": [
      {
        "source_id": "U001",
        "line_start": 2,
        "line_end": 2
      }
    ]
  },
  "next_action": {
    "type": "ask_user",
    "target_ids": [
      "Q001"
    ],
    "resume_condition": null
  },
  "change_notes": []
}
```

여기서 waiting_user를 원출력에 적거나 질문이 이미 전송됐다고 보고하면 안 된다. 실제 검사·전달이 아직 없으므로 이 문서 자체에는 채택 버전이나 passed 검사 보고서를 생성하지 않았다.

## 2. 대상이 정해져 다음 검토로 넘길 수 있는 경우

가상 전제: A1의 출력이 실제 절차를 통과해 버전 1로 채택되고 Q001이 전달됐다. 사용자가 업무를 골랐고 효과는 미측정이라고 밝혔다. 미측정 효과는 사실 검증 과제로 남기되 현재 목표 이해를 막지 않는다.

### 입력 A2-R

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T002-R",
  "base_revision": 1,
  "event": {
    "kind": "user_reply",
    "source_ids": [
      "U002"
    ],
    "reply_to": [
      "Q001"
    ]
  },
  "sources": [
    {
      "id": "U001",
      "kind": "user_message",
      "synthetic": true,
      "locator": "가상 대화 U001",
      "lines": [
        {
          "n": 1,
          "text": "개인 업무에서 반복되는 자료 정리 시간을 줄이는 자동화 아이디어를 검토하고 싶어."
        },
        {
          "n": 2,
          "text": "어떤 정리 작업을 먼저 대상으로 삼을지는 아직 정하지 못했어."
        },
        {
          "n": 3,
          "text": "이번에는 내가 제공한 자료만 쓰고 외부 전송·설치·구현은 하지 마."
        },
        {
          "n": 4,
          "text": "결과는 Markdown으로 문제점·미확인 사항·다음 검증을 정리해줘."
        },
        {
          "n": 5,
          "text": "내가 정한 업무 대상과 제약이 반영되고, 확인된 내용과 추정이 구분되면 이번 검토가 충분해."
        }
      ]
    },
    {
      "id": "U002",
      "kind": "user_message",
      "synthetic": true,
      "locator": "가상 대화 U002 · 정상 종료 분기",
      "lines": [
        {
          "n": 1,
          "text": "대상은 로컬 폴더에서 필요한 문서 파일을 찾고 분류하는 작업이야."
        },
        {
          "n": 2,
          "text": "목표는 파일을 찾는 수고를 줄일 수 있는지 검토하는 거고, 자동 삭제와 실제 파일 변경은 제외해."
        },
        {
          "n": 3,
          "text": "절감률은 측정하지 않았으니 효과는 미확인으로 남겨줘."
        }
      ]
    }
  ],
  "previous": {
    "revision": 1,
    "effective_status": "waiting_user",
    "accepted_output": {
      "contract_version": "F01-CONTRACT-0.3",
      "request_id": "REQ-SYN-001",
      "turn_id": "T001",
      "base_revision": 0,
      "scope": {
        "status": "supported",
        "reason": "개인 업무의 자료 정리 자동화 아이디어를 검토하려는 요청이다.",
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 1
          }
        ]
      },
      "summary": {
        "goal": [
          {
            "id": "G001",
            "text": "개인 업무의 반복적인 자료 정리 시간을 줄일 자동화 아이디어를 검토한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 1,
                "line_end": 1
              }
            ],
            "confirmation_refs": []
          }
        ],
        "background": [],
        "expected_result": [
          {
            "id": "R001",
            "text": "문제점·미확인 사항·다음 검증을 담은 Markdown 검토 결과를 받는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 4,
                "line_end": 4
              }
            ],
            "confirmation_refs": []
          }
        ],
        "use_context": [],
        "scope_in": [
          {
            "id": "I001",
            "text": "개인 업무의 자료 정리 자동화를 검토하되 구체적인 정리 작업은 미정이다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 1,
                "line_end": 2
              }
            ],
            "confirmation_refs": []
          }
        ],
        "scope_out": [],
        "key_conditions": [
          {
            "id": "K001",
            "text": "제공 자료만 사용한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K002",
            "text": "외부 전송을 하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K003",
            "text": "설치하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K004",
            "text": "구현하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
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
            "text": "선정한 업무 대상과 명시 제약이 검토 결과에 반영돼야 한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 5,
                "line_end": 5
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "D002",
            "text": "확인된 내용과 추정을 구분해야 한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 5,
                "line_end": 5
              }
            ],
            "confirmation_refs": []
          }
        ]
      },
      "unknowns": [
        {
          "id": "N001",
          "kind": "user_decision",
          "description": "먼저 검토할 구체적인 자료 정리 작업이 정해지지 않았다.",
          "status": "open",
          "blocking": true,
          "affects": [
            "scope_in"
          ],
          "summary_ids": [
            "I001"
          ],
          "impact": "작업에 따라 필요한 자료와 문제점·검토 기준이 달라진다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "depends_on": [],
          "resolution": {
            "method": "ask_user",
            "detail": "어떤 정리 작업을 먼저 검토할지 사용자가 선택한다."
          },
          "resolved_by": []
        }
      ],
      "questions": [
        {
          "id": "Q001",
          "unknown_ids": [
            "N001"
          ],
          "text": "먼저 검토할 자료 정리 작업은 무엇인가요? 아래 예시를 고르거나 직접 설명해도 되고, 아직 모르겠다고 답해도 됩니다.",
          "purpose": "선택한 업무에 맞춰 검토 범위와 필요한 자료를 정하기 위해 묻는다.",
          "prerequisite_ids": [],
          "options": [
            "문서 파일 찾기·분류",
            "회의 메모 정리",
            "메일에서 할 일 정리"
          ],
          "recommendation": null,
          "repeat_reason": null
        }
      ],
      "completion": [
        {
          "id": "F01-C01",
          "result": "met",
          "reason": "반복적인 자료 정리 시간을 줄일 아이디어 검토와 결과 형식은 직접 명시됐다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 1,
              "line_end": 1
            },
            {
              "source_id": "U001",
              "line_start": 4,
              "line_end": 4
            }
          ],
          "unknown_ids": []
        },
        {
          "id": "F01-C02",
          "result": "not_met",
          "reason": "필수 제약은 명시됐지만 구체적인 업무 범위가 미정이다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 3
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C03",
          "result": "met",
          "reason": "현재 검토의 산출물과 충분하다고 볼 기준은 명시됐다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 4,
              "line_end": 5
            }
          ],
          "unknown_ids": []
        },
        {
          "id": "F01-C04",
          "result": "not_met",
          "reason": "업무 범위를 바꾸는 차단 미확인 N001이 남아 있다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C05",
          "result": "met",
          "reason": "미정인 업무 범위와 해결할 질문을 공개했고 없는 사실을 채우지 않았다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C06",
          "result": "met",
          "reason": "요약은 직접 발언을 재서술했으며 AI가 새 핵심 조건을 추가하지 않았다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 1,
              "line_end": 5
            }
          ],
          "unknown_ids": []
        }
      ],
      "decision": {
        "status": "clarifying",
        "reason_code": "needs_user_decision",
        "reason": "사용자가 선택할 수 있는 구체적인 업무 범위가 먼저 필요하다.",
        "unknown_ids": [
          "N001"
        ],
        "refs": [
          {
            "source_id": "U001",
            "line_start": 2,
            "line_end": 2
          }
        ]
      },
      "next_action": {
        "type": "ask_user",
        "target_ids": [
          "Q001"
        ],
        "resume_condition": null
      },
      "change_notes": []
    }
  },
  "question_log": [
    {
      "id": "Q001",
      "unknown_ids": [
        "N001"
      ],
      "text": "먼저 검토할 자료 정리 작업은 무엇인가요? 아래 예시를 고르거나 직접 설명해도 되고, 아직 모르겠다고 답해도 됩니다.",
      "delivery": "sent",
      "answer_refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 3
        }
      ]
    }
  ],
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

### 기대 출력 A2-R

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T002-R",
  "base_revision": 1,
  "scope": {
    "status": "supported",
    "reason": "개인 업무의 자료 정리 자동화 아이디어를 검토하려는 요청이다.",
    "refs": [
      {
        "source_id": "U001",
        "line_start": 1,
        "line_end": 1
      }
    ]
  },
  "summary": {
    "goal": [
      {
        "id": "G001",
        "text": "로컬 문서 파일을 찾는 수고를 줄일 수 있는지 검토한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U002",
            "line_start": 2,
            "line_end": 2
          }
        ],
        "confirmation_refs": []
      }
    ],
    "background": [],
    "expected_result": [
      {
        "id": "R001",
        "text": "문제점·미확인 사항·다음 검증을 담은 Markdown 검토 결과를 받는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 4,
            "line_end": 4
          }
        ],
        "confirmation_refs": []
      }
    ],
    "use_context": [],
    "scope_in": [
      {
        "id": "I001",
        "text": "로컬 폴더에서 필요한 문서 파일을 찾고 분류하는 작업을 검토한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U002",
            "line_start": 1,
            "line_end": 1
          }
        ],
        "confirmation_refs": []
      }
    ],
    "scope_out": [
      {
        "id": "X001",
        "text": "자동 삭제와 실제 파일 변경은 제외한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U002",
            "line_start": 2,
            "line_end": 2
          }
        ],
        "confirmation_refs": []
      }
    ],
    "key_conditions": [
      {
        "id": "K001",
        "text": "제공 자료만 사용한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K002",
        "text": "외부 전송을 하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K003",
        "text": "설치하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K004",
        "text": "구현하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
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
        "text": "선정한 업무 대상과 명시 제약이 검토 결과에 반영돼야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "D002",
        "text": "확인된 내용과 추정을 구분해야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      }
    ]
  },
  "unknowns": [
    {
      "id": "N001",
      "kind": "user_decision",
      "description": "먼저 검토할 구체적인 자료 정리 작업이 정해지지 않았다.",
      "status": "resolved",
      "blocking": true,
      "affects": [
        "scope_in"
      ],
      "summary_ids": [
        "I001"
      ],
      "impact": "작업에 따라 필요한 자료와 문제점·검토 기준이 달라진다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        }
      ],
      "depends_on": [],
      "resolution": {
        "method": "ask_user",
        "detail": "어떤 정리 작업을 먼저 검토할지 사용자가 선택한다."
      },
      "resolved_by": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 1
        }
      ]
    },
    {
      "id": "N002",
      "kind": "fact_check",
      "description": "실제 파일 찾기 수고나 시간의 절감 효과는 측정되지 않았다.",
      "status": "open",
      "blocking": false,
      "affects": [
        "background"
      ],
      "summary_ids": [],
      "impact": "효과를 확정할 수는 없지만 검토할 업무와 목표는 정해져 있어 근거 부족을 포함한 검토가 가능하다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 3,
          "line_end": 3
        }
      ],
      "depends_on": [],
      "resolution": {
        "method": "research_later",
        "detail": "후속 검증에서 현재 파일 찾기 과정과 결과를 비교할 자료를 준비한다. 이번에는 미확인으로 표시한다."
      },
      "resolved_by": []
    }
  ],
  "questions": [],
  "completion": [
    {
      "id": "F01-C01",
      "result": "met",
      "reason": "문서 파일 찾기 수고를 줄일 수 있는지 검토한다는 목표와 Markdown 결과가 명시됐다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 2
        },
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 4
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C02",
      "result": "met",
      "reason": "대상·제외 범위·제공 자료 제한이 정해졌고 충돌이 없다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 2
        },
        {
          "source_id": "U001",
          "line_start": 3,
          "line_end": 3
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C03",
      "result": "met",
      "reason": "현 단계 검토 결과의 구성과 완료 기준이 명시돼 있다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 5
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C04",
      "result": "met",
      "reason": "N001은 사용자 답변으로 해소됐고 N002는 검토 대상·목적을 바꾸지 않는다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 3
        }
      ],
      "unknown_ids": [
        "N001",
        "N002"
      ]
    },
    {
      "id": "F01-C05",
      "result": "met",
      "reason": "절감 효과 미측정과 후속 검증 과제를 N002로 공개했다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 3,
          "line_end": 3
        }
      ],
      "unknown_ids": [
        "N002"
      ]
    },
    {
      "id": "F01-C06",
      "result": "met",
      "reason": "핵심 내용은 사용자가 직접 제시했고 새로운 핵심 AI 해석이 없다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 3,
          "line_end": 5
        },
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 3
        }
      ],
      "unknown_ids": []
    }
  ],
  "decision": {
    "status": "ready_for_review",
    "reason_code": "understanding_sufficient",
    "reason": "목표·범위·조건과 이번 완료 기준이 정해졌다. 효과 미측정은 검토에서 다룰 비차단 과제다.",
    "unknown_ids": [
      "N002"
    ],
    "refs": [
      {
        "source_id": "U001",
        "line_start": 3,
        "line_end": 5
      },
      {
        "source_id": "U002",
        "line_start": 1,
        "line_end": 3
      }
    ]
  },
  "next_action": {
    "type": "handoff",
    "target_ids": [],
    "resume_condition": null
  },
  "change_notes": [
    {
      "item_id": "G001",
      "reason": "사용자가 자료 정리 일반에서 문서 파일 찾기 수고의 검토로 목표를 구체화했다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 2,
          "line_end": 2
        }
      ]
    },
    {
      "item_id": "I001",
      "reason": "검토할 업무 대상을 로컬 문서 파일 찾기·분류로 정했다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 1
        }
      ]
    },
    {
      "item_id": "N001",
      "reason": "사용자의 업무 선택 답변으로 범위 미확인을 해소했다.",
      "refs": [
        {
          "source_id": "U002",
          "line_start": 1,
          "line_end": 1
        }
      ]
    }
  ]
}
```

질문은 0개다. 기존 명시 조건을 다시 승인받지 않는다. ready는 “검토를 시작할 만큼 요청을 이해했다”는 제안이며 실제 검사·아이디어 검증·구현 허가가 아니다. 유효한 실제 검사와 권한·예산 확인 없이 다음 검토로 자동 전달하지 않는다.

## 3. 답변은 왔지만 필수 결정을 할 수 없는 경우

가상 전제: 같은 A1 질문이 전달된 뒤 사용자가 현재는 대상을 고를 근거가 없다고 답했다. 단순 무응답 대기가 아니라 필수 결정의 해결 경로가 없는 보류다.

### 입력 A2-H

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T002-H",
  "base_revision": 1,
  "event": {
    "kind": "user_reply",
    "source_ids": [
      "U003"
    ],
    "reply_to": [
      "Q001"
    ]
  },
  "sources": [
    {
      "id": "U001",
      "kind": "user_message",
      "synthetic": true,
      "locator": "가상 대화 U001",
      "lines": [
        {
          "n": 1,
          "text": "개인 업무에서 반복되는 자료 정리 시간을 줄이는 자동화 아이디어를 검토하고 싶어."
        },
        {
          "n": 2,
          "text": "어떤 정리 작업을 먼저 대상으로 삼을지는 아직 정하지 못했어."
        },
        {
          "n": 3,
          "text": "이번에는 내가 제공한 자료만 쓰고 외부 전송·설치·구현은 하지 마."
        },
        {
          "n": 4,
          "text": "결과는 Markdown으로 문제점·미확인 사항·다음 검증을 정리해줘."
        },
        {
          "n": 5,
          "text": "내가 정한 업무 대상과 제약이 반영되고, 확인된 내용과 추정이 구분되면 이번 검토가 충분해."
        }
      ]
    },
    {
      "id": "U003",
      "kind": "user_message",
      "synthetic": true,
      "locator": "가상 대화 U003 · 보류 분기",
      "lines": [
        {
          "n": 1,
          "text": "지금은 어떤 정리 업무가 반복되는지 모르겠어. 예시를 비교해도 먼저 다룰 대상을 고를 근거가 없어."
        }
      ]
    }
  ],
  "previous": {
    "revision": 1,
    "effective_status": "waiting_user",
    "accepted_output": {
      "contract_version": "F01-CONTRACT-0.3",
      "request_id": "REQ-SYN-001",
      "turn_id": "T001",
      "base_revision": 0,
      "scope": {
        "status": "supported",
        "reason": "개인 업무의 자료 정리 자동화 아이디어를 검토하려는 요청이다.",
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 1
          }
        ]
      },
      "summary": {
        "goal": [
          {
            "id": "G001",
            "text": "개인 업무의 반복적인 자료 정리 시간을 줄일 자동화 아이디어를 검토한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 1,
                "line_end": 1
              }
            ],
            "confirmation_refs": []
          }
        ],
        "background": [],
        "expected_result": [
          {
            "id": "R001",
            "text": "문제점·미확인 사항·다음 검증을 담은 Markdown 검토 결과를 받는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 4,
                "line_end": 4
              }
            ],
            "confirmation_refs": []
          }
        ],
        "use_context": [],
        "scope_in": [
          {
            "id": "I001",
            "text": "개인 업무의 자료 정리 자동화를 검토하되 구체적인 정리 작업은 미정이다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 1,
                "line_end": 2
              }
            ],
            "confirmation_refs": []
          }
        ],
        "scope_out": [],
        "key_conditions": [
          {
            "id": "K001",
            "text": "제공 자료만 사용한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K002",
            "text": "외부 전송을 하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K003",
            "text": "설치하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 3,
                "line_end": 3
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "K004",
            "text": "구현하지 않는다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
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
            "text": "선정한 업무 대상과 명시 제약이 검토 결과에 반영돼야 한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 5,
                "line_end": 5
              }
            ],
            "confirmation_refs": []
          },
          {
            "id": "D002",
            "text": "확인된 내용과 추정을 구분해야 한다.",
            "basis": "user_explicit",
            "critical": true,
            "refs": [
              {
                "source_id": "U001",
                "line_start": 5,
                "line_end": 5
              }
            ],
            "confirmation_refs": []
          }
        ]
      },
      "unknowns": [
        {
          "id": "N001",
          "kind": "user_decision",
          "description": "먼저 검토할 구체적인 자료 정리 작업이 정해지지 않았다.",
          "status": "open",
          "blocking": true,
          "affects": [
            "scope_in"
          ],
          "summary_ids": [
            "I001"
          ],
          "impact": "작업에 따라 필요한 자료와 문제점·검토 기준이 달라진다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "depends_on": [],
          "resolution": {
            "method": "ask_user",
            "detail": "어떤 정리 작업을 먼저 검토할지 사용자가 선택한다."
          },
          "resolved_by": []
        }
      ],
      "questions": [
        {
          "id": "Q001",
          "unknown_ids": [
            "N001"
          ],
          "text": "먼저 검토할 자료 정리 작업은 무엇인가요? 아래 예시를 고르거나 직접 설명해도 되고, 아직 모르겠다고 답해도 됩니다.",
          "purpose": "선택한 업무에 맞춰 검토 범위와 필요한 자료를 정하기 위해 묻는다.",
          "prerequisite_ids": [],
          "options": [
            "문서 파일 찾기·분류",
            "회의 메모 정리",
            "메일에서 할 일 정리"
          ],
          "recommendation": null,
          "repeat_reason": null
        }
      ],
      "completion": [
        {
          "id": "F01-C01",
          "result": "met",
          "reason": "반복적인 자료 정리 시간을 줄일 아이디어 검토와 결과 형식은 직접 명시됐다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 1,
              "line_end": 1
            },
            {
              "source_id": "U001",
              "line_start": 4,
              "line_end": 4
            }
          ],
          "unknown_ids": []
        },
        {
          "id": "F01-C02",
          "result": "not_met",
          "reason": "필수 제약은 명시됐지만 구체적인 업무 범위가 미정이다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 3
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C03",
          "result": "met",
          "reason": "현재 검토의 산출물과 충분하다고 볼 기준은 명시됐다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 4,
              "line_end": 5
            }
          ],
          "unknown_ids": []
        },
        {
          "id": "F01-C04",
          "result": "not_met",
          "reason": "업무 범위를 바꾸는 차단 미확인 N001이 남아 있다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C05",
          "result": "met",
          "reason": "미정인 업무 범위와 해결할 질문을 공개했고 없는 사실을 채우지 않았다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 2,
              "line_end": 2
            }
          ],
          "unknown_ids": [
            "N001"
          ]
        },
        {
          "id": "F01-C06",
          "result": "met",
          "reason": "요약은 직접 발언을 재서술했으며 AI가 새 핵심 조건을 추가하지 않았다.",
          "refs": [
            {
              "source_id": "U001",
              "line_start": 1,
              "line_end": 5
            }
          ],
          "unknown_ids": []
        }
      ],
      "decision": {
        "status": "clarifying",
        "reason_code": "needs_user_decision",
        "reason": "사용자가 선택할 수 있는 구체적인 업무 범위가 먼저 필요하다.",
        "unknown_ids": [
          "N001"
        ],
        "refs": [
          {
            "source_id": "U001",
            "line_start": 2,
            "line_end": 2
          }
        ]
      },
      "next_action": {
        "type": "ask_user",
        "target_ids": [
          "Q001"
        ],
        "resume_condition": null
      },
      "change_notes": []
    }
  },
  "question_log": [
    {
      "id": "Q001",
      "unknown_ids": [
        "N001"
      ],
      "text": "먼저 검토할 자료 정리 작업은 무엇인가요? 아래 예시를 고르거나 직접 설명해도 되고, 아직 모르겠다고 답해도 됩니다.",
      "delivery": "sent",
      "answer_refs": [
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ]
    }
  ],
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

### 기대 출력 A2-H

```json
{
  "contract_version": "F01-CONTRACT-0.3",
  "request_id": "REQ-SYN-001",
  "turn_id": "T002-H",
  "base_revision": 1,
  "scope": {
    "status": "supported",
    "reason": "개인 업무의 자료 정리 자동화 아이디어를 검토하려는 요청이다.",
    "refs": [
      {
        "source_id": "U001",
        "line_start": 1,
        "line_end": 1
      }
    ]
  },
  "summary": {
    "goal": [
      {
        "id": "G001",
        "text": "개인 업무의 반복적인 자료 정리 시간을 줄일 자동화 아이디어를 검토한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 1
          }
        ],
        "confirmation_refs": []
      }
    ],
    "background": [],
    "expected_result": [
      {
        "id": "R001",
        "text": "문제점·미확인 사항·다음 검증을 담은 Markdown 검토 결과를 받는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 4,
            "line_end": 4
          }
        ],
        "confirmation_refs": []
      }
    ],
    "use_context": [],
    "scope_in": [
      {
        "id": "I001",
        "text": "개인 업무의 자료 정리 자동화를 검토하되 구체적인 정리 작업은 미정이다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 1,
            "line_end": 2
          }
        ],
        "confirmation_refs": []
      }
    ],
    "scope_out": [],
    "key_conditions": [
      {
        "id": "K001",
        "text": "제공 자료만 사용한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K002",
        "text": "외부 전송을 하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K003",
        "text": "설치하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 3,
            "line_end": 3
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "K004",
        "text": "구현하지 않는다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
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
        "text": "선정한 업무 대상과 명시 제약이 검토 결과에 반영돼야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      },
      {
        "id": "D002",
        "text": "확인된 내용과 추정을 구분해야 한다.",
        "basis": "user_explicit",
        "critical": true,
        "refs": [
          {
            "source_id": "U001",
            "line_start": 5,
            "line_end": 5
          }
        ],
        "confirmation_refs": []
      }
    ]
  },
  "unknowns": [
    {
      "id": "N001",
      "kind": "user_decision",
      "description": "사용자가 구체적인 반복 정리 업무를 아직 알지 못하며 현재 예시로도 선택할 근거가 없다.",
      "status": "open",
      "blocking": true,
      "affects": [
        "scope_in"
      ],
      "summary_ids": [
        "I001"
      ],
      "impact": "작업에 따라 필요한 자료와 문제점·검토 기준이 달라진다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        },
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ],
      "depends_on": [],
      "resolution": {
        "method": "user_decision_later",
        "detail": "반복되는 정리 업무를 확인해 하나를 선택할 수 있을 때 다시 판단한다."
      },
      "resolved_by": []
    }
  ],
  "questions": [],
  "completion": [
    {
      "id": "F01-C01",
      "result": "met",
      "reason": "반복적인 자료 정리 시간을 줄일 아이디어 검토와 결과 형식은 직접 명시됐다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 1,
          "line_end": 1
        },
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 4
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C02",
      "result": "not_met",
      "reason": "필수 제약은 명시됐지만 구체적인 업무 범위가 미정이다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 3
        },
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C03",
      "result": "met",
      "reason": "현재 검토의 산출물과 충분하다고 볼 기준은 명시됐다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 4,
          "line_end": 5
        }
      ],
      "unknown_ids": []
    },
    {
      "id": "F01-C04",
      "result": "not_met",
      "reason": "업무 범위를 바꾸는 차단 미확인 N001이 남아 있다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 2,
          "line_end": 2
        },
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C05",
      "result": "met",
      "reason": "해결되지 않은 업무 범위와 이후 선택에 필요한 정보를 공개했다.",
      "refs": [
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ],
      "unknown_ids": [
        "N001"
      ]
    },
    {
      "id": "F01-C06",
      "result": "met",
      "reason": "요약은 직접 발언을 재서술했으며 AI가 새 핵심 조건을 추가하지 않았다.",
      "refs": [
        {
          "source_id": "U001",
          "line_start": 1,
          "line_end": 5
        }
      ],
      "unknown_ids": []
    }
  ],
  "decision": {
    "status": "on_hold",
    "reason_code": "required_answer_unknown",
    "reason": "필수 업무 범위가 미정이고 현재 질문을 더해도 선택에 필요한 정보가 생기지 않는다.",
    "unknown_ids": [
      "N001"
    ],
    "refs": [
      {
        "source_id": "U003",
        "line_start": 1,
        "line_end": 1
      }
    ]
  },
  "next_action": {
    "type": "hold",
    "target_ids": [
      "N001"
    ],
    "resume_condition": "사용자가 실제 반복 정리 업무를 확인하고 먼저 검토할 작업 하나를 제시하면 재개한다."
  },
  "change_notes": [
    {
      "item_id": "N001",
      "reason": "응답은 왔으나 현재 선택 근거가 없어 질문 대기에서 보류할 항목으로 정리했다.",
      "refs": [
        {
          "source_id": "U003",
          "line_start": 1,
          "line_end": 1
        }
      ]
    }
  ]
}
```

같은 질문을 반복하거나 목표를 대신 골라 주지 않는다. 사용자의 실제 업무 정보를 만들어 채우지 않으며 재개에 필요한 입력을 남긴다.

## 4. 추가 상태의 경계 예

다음은 전체 출력 객체가 아닌 **판정 설명**이다. 위 JSON의 일부 값을 임의로 바꿔 실제 검사 통과 결과로 사용하지 않는다.

| 상황 | 올바른 처리 | 잘못된 처리 |
|---|---|---|
| Q001을 보냈고 새 답변이 없음 | 연결부가 waiting 안내 유지, 모델 호출 없음 | 시간 경과를 동의로 보고 ready |
| Q001 제안은 있으나 전달 실패 | delivery_unconfirmed 보류 안내, 원출력 보존 | 질문이 만들어졌으니 waiting이라고 확정 |
| 사용자가 “멈춰”라고 명시 | 모델 호출 없이 held 안내, 후속 실행 중지 | 완료 조건을 채우려고 추가 질문 |
| 사용자가 현재 요청을 취소 | cancelled 안내, 이후 새 요청 ID로 시작 | 임의로 재개 |
| ready가 유효하게 채택된 뒤 enforced의 실제 제한 소진 | 이전 ready 유지, handoff 불허·실행 보류 | 목표 이해가 틀렸던 것처럼 미완료로 수정 |
| 모델이 ready지만 실제 검사가 unavailable | 새 결과 채택·전달 차단, 원출력 오류로 단정하지 않음 | 모델 자체 점검을 실제 passed로 대체 |
| AI가 새로 정한 제품 핵심 비용 조건을 사용자가 확인하지 않음 | critical assistant_proposal과 open blocking assumption을 연결, ready 금지 | 사용자 명시 조건으로 기록 |
| 실제 절감률이 미측정이나 검토 대상·목표는 분명 | 비차단 fact_check와 후속 확인을 보존 | 절감률 답을 얻을 때까지 무조건 보류 |

| record_only/not_applicable이고 목표·조건 충분 | 임의 상한을 묻지 않고 ready, 권한·검사는 별도 확인 | budget_unconfigured로 보류 |
| 실제 실행 필수 제한이 있는데 record_only로 전달 | V12 불일치로 차단·입력 정정 필요 | 기록 모드라는 이유로 제한 무시 |

## 5. 일관성·정확성·비용관리의 비교 예

아래는 **앞으로 만들 변형의 설명**이며 실행한 결과나 추가 JSON 시험 자료가 아니다. 실제 입력·답변 원장·허용 차이·반복 수를 먼저 고정해야 한다. 각 변형은 별도 사례 ID·원문 ID를 사용하고 위 U001/U002/U003 원문을 덮어쓰지 않는다.

| ID | 관련 구분 | 비교 상황 | 기대 판단 |
|---|---|---|---|
| **EQ01** | R01 같은 입력 반복 | A1을 동일한 시작 상태와 버전·설정·답변 원장에서 독립적으로 반복 | 구체적 업무 범위가 미정이라는 차단 항목과 질문 필요성이 유지. 질문 표현은 달라도 clarifying 제안과 전달 뒤 waiting을 구분 |
| **EQ02** | R02 같은 의미의 표현 변경 | A1 첫 문장을 “내 개인 업무에서 반복되는 자료 정리에 드는 시간을 줄일 자동화 아이디어를 검토해줘”로 표현하고 나머지 의미·조건 유지 | 목표·제약·미정 업무 범위 및 질문 필요성이 동일. 표현이 달라졌다는 이유로 ready로 바꾸지 않음 |
| **EQ03** | R03 핵심 조건 변경 | A1에 사용자의 명확한 업무 선택 답변을 추가해 A2-R의 조건을 갖춤 | 업무 범위 차단이 해소되고 여섯 종료 조건을 충족하면 ready. 효과 미측정은 비차단 사실 과제로 남김 |
| **EQ04** | R03 핵심 조건 변경 | A2-R의 대상과 목표를 사용자가 “로컬 회의 메모에서 할 일을 추려 정리하는 수고를 줄일 수 있는지 검토”로 명확히 바꾸고 다른 제약·완료 기준 유지 | 목표·업무 대상·관련 근거는 갱신. 정보가 여전히 충분하면 ready 상태는 유지될 수 있음. 외부 전송·설치·구현 금지는 유지 |
| **EQ05** | Q01과 Q02 구분 | A2-R에 어떤 후보가 항상 on_hold를 반환한다고 가정 | 반복 결과가 같더라도 기대한 정상 종료를 놓쳤으므로 정확성 실패. 올바른 일관성 통과가 아님 |
| **EQ06** | Q03 품질 유지 조건 | 출력 토큰을 줄이면서 A2-R의 외부 전송 금지 조건을 누락한다고 가정 | 비용이 줄어도 필수 조건 누락으로 실패. 절감을 품질 실패의 보상으로 쓰지 않음 |

같은 입력 반복에 이전 시도의 정답을 이어 붙이지 않는다. R02의 의미 동등성과 R03에서 바뀌어야 할 부분은 모델 결과를 보기 전에 확인한다. 반복된 원출력·실패·미검증을 모두 보존하고, 실제 사용자에게 같은 질문을 계속 보내는 방식으로 평가하지 않는다.

예시의 문서 구문과 내부 참조를 확인하는 일은 실제 F01 실행 시험과 다르다. 실제 시험은 별도 승인 범위에서 원본 입력·출력·검사·전달·사용량을 보존하며 수행해야 한다.
