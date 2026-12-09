# N05 입출력 스키마 0.1

**진행 상태: 문서 규약 · 제품 검사기 미구현**  
[상세 규약](n05-p1-contract-v01.md) · [프롬프트](prompts-and-rendering-v01.md) · [검사 기준](checks-and-acceptance-v01.md) · [예시](examples-v01.md)

## 1. 해석 규칙

아래 JSON Schema는 Draft-07 형식의 **완전한 형식 계약**이다. 모든 객체는 선언한 키만 허용하고 모든 선언 필드를 필수로 둔다. 빈 배열과 null은 명시된 타입에서만 가능하다. 비어 있거나 공백뿐인 Text는 거부한다. timestamp의 달력상 유효성, ID 집합/순서/참조, 해시·파일 실재, 조건부 관계와 의미는 JSON Schema 밖의 G/V/R/S/M 기준으로 검사한다.

| 루트 definition | 작성자 | 용도 |
|---|---|---|
| ReceiveInput | 실행 계층 | 기존 F01 자료를 위치·해시·바이트 수로 받는 manifest |
| ModelInput | 실행 계층 | 검사 후 원본에서 파생한 불변 모델 입력 |
| ModelOutput | 검토 모델 | review 또는 f01_recheck_required 중 하나 |
| CheckRecord | 실제 검사 담당 | 검사 대상 바이트와 단계·시점·항목별 결과 |
| RunResult | 실행 계층 | 채택/보류/실패/취소·표시·실측·원본 연결 |
| SemanticRecord | 별도 대조/확인 기록 담당 | AI 잠정 판정 또는 사용자가 실제 확인한 항목 |

ModelOutput을 호출에 제공할 때 루트는 definitions.ModelOutput만 사용한다. Schema 전체의 oneOf는 파일을 종류별로 검사하기 위한 것이며 모델에게 실행 계층 결과 작성을 허용하지 않는다.

F01Output/F01Unknown/F01Source 등은 현재 [F01 계약](../../ai-review-implementations/2026-12-06-n05-m07-s06-latency-v01/candidate/vendor/f01/contract.mjs)의 형태를 문서에 복제했다. 기존 검사기 자체·basis 규칙·채택 의미 검사를 대체하지 않는다. 버전이 달라지면 원본을 조용히 수용하지 말고 별도 규약 변경으로 다룬다.

## 2. 필드 간 필수 관계

- ReceiveInput의 review_evidence.ai_request/ai_response는 둘 다 null 또는 둘 다 존재해야 한다. 없는 AI 대조를 not_run으로 유지한다. 기록이 있다고 표시됐는데 읽을 수 없으면 unavailable이다.
- current_control.authorization_ref는 실행 계층이 실제 받은 해당 revision의 next_review 권한 기록이다. true 라벨만으로 실행을 허용하지 않는다.
- record_only이면 budget.status=not_applicable, policy_ref=null. enforced이면 실제 정책 기록을 연결하고, available일 때만 한도 경계를 통과한다. 미관측 필수 한도를 임의 통과시키지 않는다.
- ModelInput의 accepted_request/sources/task 원본은 수신 자료에서 결정적으로 파생한다. 모델이나 호출자가 값을 바꾼 사본을 유효한 F01로 승격하지 않는다.
- 모든 Source/summary/task 매핑은 일대일이며 origin_request_id와 origin_revision은 request_identity와 일치한다. field와 prefix의 관계는 상세 규약을 따른다.
- Review.criteria는 NR01–NR04 각각 한 행, 적용 행은 적어도 한 finding, 제외 행은 finding_refs=[]다.
- Coverage의 addressed는 finding_refs/action_refs 중 적어도 한 실제 참조와 unmet_reason=null을 요구한다. unmet은 구체적 unmet_reason을 요구한다.
- Task의 inherited는 id=inherited_task_id, new_task=null, 입력에 존재하는 과제다. new는 inherited_task_id=null, new_task가 존재하고 인계 뒤의 새 번호다.
- Task의 blocks_next_validation=false는 nonblocking_reason 필수, true는 nonblocking_reason=null이다.
- ModelOutput.mode에 따른 review/recheck null 관계는 JSON Schema에도 반영했다.
- CheckRecord의 phase/checkpoint 조합: gate는 admission/before_call/before_adoption/before_publication, review는 output_validation, render는 render_validation, notice는 notice_validation이다. admission은 G01–G09를 담고, ModelInput.source_binding.gate_record가 이 기록을 가리킨다. 모델 입력을 고정한 뒤 before_call에서 G10 및 최신 G08을 확인하며 그 기록은 입력 바깥에 저장한다.
- CheckRecord는 필수 failed 우선, 그 외 필수 unavailable/필수 미실시이면 unavailable, 필요한 항목 모두 passed이면 passed다. 적용하지 않는 선택 항목은 required=false와 not_run, 이유를 남긴다.
- CheckResult.record는 검사 실행 기록이 있으면 필수다. 필수 검사 자체를 실행할 수 없으면 unavailable+record=null+실행 실패 기록으로 설명한다. not_run은 아직 해당 단계에 도달하지 않은 경우에만 쓴다.
- RunResult의 adopted_review는 저장된 유효한 mode=review 원출력의 descriptor다. 원출력 내용을 여기 다시 복사·수정하지 않는다. review_validation failed/unavailable/not_run이면 null이다.
- effective_disposition은 채택 원출력의 proposed_disposition.value와 같거나 null이다. 채택 null이면 종합 판단도 null이다.
- publish 전 rendering_validation/최신 제어/필요한 의미 확인 경계까지 통과해야 completed와 published_report가 가능하다. 렌더 실패·늦은 취소 시 현재 adopted_review와 effective_disposition도 null로 철회하고 이력은 provenance.revokes에 남긴다.
- completed는 notice=null, notice_validation=not_run이다. 정상 검토가 아닌 종료 상태는 published_report/adopted_review/effective_disposition=null이며 구체적인 notice가 필요하다. not_started/running 중간 기록은 notice=null일 수 있다.
- Usage의 미측정 값은 null이며 해당 필드별 사유를 unmeasured_reasons에 적는다. cost가 값이면 currency 필수, cost=null이면 currency=null이다. 음수·허위 0값을 허용하지 않는다.
- record_kind=illustrative는 문서 예시다. 실제 실행 자료로 채택하거나 성공 집계에 넣지 않는다.
- SemanticRecord의 actor=ai는 M01–M08을 각각 한 번 포함해야 한다. actor=user는 실제 확인된 행만 기록할 수 있으며 미확인 행을 자동 생성하지 않는다.
- SemanticRecord.actor_record는 실제 AI 대조 요청/응답 연결 또는 사용자의 확인 메시지 기록으로 역추적돼야 한다. 사람이 확인했다는 모델 문구를 사용자 기록으로 쓰지 않는다.
- N05 의미 상태 subject_sha256은 현재 원출력 해시다. N05 사용자 확인은 SemanticRecord.subjects.published_report도 필수이며 그 보고서 버전에만 적용한다. F01 상위 사용자 not_run은 별도 그대로 유지한다.

## 3. JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "N05-P1 document contract 0.1",
  "oneOf": [
    {
      "$ref": "#/definitions/ReceiveInput"
    },
    {
      "$ref": "#/definitions/ModelInput"
    },
    {
      "$ref": "#/definitions/ModelOutput"
    },
    {
      "$ref": "#/definitions/CheckRecord"
    },
    {
      "$ref": "#/definitions/RunResult"
    },
    {
      "$ref": "#/definitions/SemanticRecord"
    }
  ],
  "definitions": {
    "Text": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "Hash": {
      "type": "string",
      "pattern": "^[a-f0-9]{64}$"
    },
    "Timestamp": {
      "type": "string",
      "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})$"
    },
    "Identity": {
      "type": "object",
      "properties": {
        "request_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "turn_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "accepted_revision": {
          "type": "integer",
          "minimum": 1
        },
        "run_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "request_id",
        "turn_id",
        "accepted_revision",
        "run_id"
      ],
      "additionalProperties": false
    },
    "Artifact": {
      "type": "object",
      "properties": {
        "record_ref": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "sha256": {
          "$ref": "#/definitions/Hash"
        },
        "bytes": {
          "type": "integer",
          "minimum": 0
        }
      },
      "required": [
        "record_ref",
        "sha256",
        "bytes"
      ],
      "additionalProperties": false
    },
    "Versions": {
      "type": "object",
      "properties": {
        "contract": {
          "const": "N05-CONTRACT-0.1"
        },
        "prompt": {
          "const": "N05-PROMPT-0.1"
        },
        "criteria": {
          "const": "N05-CRITERIA-0.1"
        },
        "checks": {
          "const": "N05-CHECKS-0.1"
        },
        "render": {
          "const": "N05-RENDER-0.1"
        }
      },
      "required": [
        "contract",
        "prompt",
        "criteria",
        "checks",
        "render"
      ],
      "additionalProperties": false
    },
    "Ref": {
      "type": "object",
      "properties": {
        "source_id": {
          "type": "string",
          "pattern": "^SRC-[0-9]{4,}$"
        },
        "line_start": {
          "type": "integer",
          "minimum": 1
        },
        "line_end": {
          "type": "integer",
          "minimum": 1
        }
      },
      "required": [
        "source_id",
        "line_start",
        "line_end"
      ],
      "additionalProperties": false
    },
    "OldRef": {
      "type": "object",
      "properties": {
        "source_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "line_start": {
          "type": "integer",
          "minimum": 1
        },
        "line_end": {
          "type": "integer",
          "minimum": 1
        }
      },
      "required": [
        "source_id",
        "line_start",
        "line_end"
      ],
      "additionalProperties": false
    },
    "F01SummaryItem": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "text": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "basis": {
          "enum": [
            "user_explicit",
            "user_confirmed",
            "provided_claim",
            "assistant_proposal"
          ]
        },
        "critical": {
          "type": "boolean"
        },
        "refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/OldRef"
          },
          "minItems": 0
        },
        "confirmation_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/OldRef"
          },
          "minItems": 0
        }
      },
      "required": [
        "id",
        "text",
        "basis",
        "critical",
        "refs",
        "confirmation_refs"
      ],
      "additionalProperties": false
    },
    "F01Unknown": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^N[0-9]+$"
        },
        "kind": {
          "enum": [
            "user_decision",
            "fact_check",
            "assumption",
            "conflict"
          ]
        },
        "description": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "status": {
          "enum": [
            "open",
            "resolved"
          ]
        },
        "blocking": {
          "type": "boolean"
        },
        "affects": {
          "type": "array",
          "items": {
            "enum": [
              "goal",
              "background",
              "expected_result",
              "use_context",
              "scope_in",
              "scope_out",
              "key_conditions",
              "done_criteria"
            ]
          },
          "minItems": 0
        },
        "summary_ids": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 0
        },
        "impact": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/OldRef"
          },
          "minItems": 0
        },
        "depends_on": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 0
        },
        "resolution": {
          "type": "object",
          "properties": {
            "method": {
              "enum": [
                "ask_user",
                "use_provided",
                "research_later",
                "user_decision_later",
                "none"
              ]
            },
            "detail": {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            }
          },
          "required": [
            "method",
            "detail"
          ],
          "additionalProperties": false
        },
        "resolved_by": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/OldRef"
          },
          "minItems": 0
        }
      },
      "required": [
        "id",
        "kind",
        "description",
        "status",
        "blocking",
        "affects",
        "summary_ids",
        "impact",
        "refs",
        "depends_on",
        "resolution",
        "resolved_by"
      ],
      "additionalProperties": false
    },
    "F01Source": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "kind": {
          "enum": [
            "user_message",
            "provided_document",
            "assistant_message"
          ]
        },
        "synthetic": {
          "type": "boolean"
        },
        "locator": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "lines": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "n": {
                "type": "integer",
                "minimum": 1
              },
              "text": {
                "type": "string"
              }
            },
            "required": [
              "n",
              "text"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        }
      },
      "required": [
        "id",
        "kind",
        "synthetic",
        "locator",
        "lines"
      ],
      "additionalProperties": false
    },
    "F01Output": {
      "type": "object",
      "properties": {
        "contract_version": {
          "const": "F01-CONTRACT-0.3"
        },
        "request_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "turn_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "base_revision": {
          "type": "integer",
          "minimum": 0
        },
        "scope": {
          "type": "object",
          "properties": {
            "status": {
              "enum": [
                "supported",
                "unclear",
                "unsupported"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            "refs": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/OldRef"
              },
              "minItems": 0
            }
          },
          "required": [
            "status",
            "reason",
            "refs"
          ],
          "additionalProperties": false
        },
        "summary": {
          "type": "object",
          "properties": {
            "goal": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "background": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "expected_result": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "use_context": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "scope_in": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "scope_out": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "key_conditions": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            },
            "done_criteria": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/F01SummaryItem"
              },
              "minItems": 0
            }
          },
          "required": [
            "goal",
            "background",
            "expected_result",
            "use_context",
            "scope_in",
            "scope_out",
            "key_conditions",
            "done_criteria"
          ],
          "additionalProperties": false
        },
        "unknowns": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/F01Unknown"
          },
          "minItems": 0
        },
        "questions": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "id": {
                "type": "string",
                "pattern": "^Q[0-9]+$"
              },
              "unknown_ids": {
                "type": "array",
                "items": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "minItems": 0
              },
              "text": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "purpose": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "prerequisite_ids": {
                "type": "array",
                "items": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "minItems": 0
              },
              "options": {
                "type": "array",
                "items": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "minItems": 0
              },
              "recommendation": {
                "anyOf": [
                  {
                    "type": "string",
                    "minLength": 1,
                    "pattern": "\\S"
                  },
                  {
                    "type": "null"
                  }
                ]
              },
              "repeat_reason": {
                "anyOf": [
                  {
                    "type": "string",
                    "minLength": 1,
                    "pattern": "\\S"
                  },
                  {
                    "type": "null"
                  }
                ]
              }
            },
            "required": [
              "id",
              "unknown_ids",
              "text",
              "purpose",
              "prerequisite_ids",
              "options",
              "recommendation",
              "repeat_reason"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        },
        "completion": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "id": {
                "enum": [
                  "F01-C01",
                  "F01-C02",
                  "F01-C03",
                  "F01-C04",
                  "F01-C05",
                  "F01-C06"
                ]
              },
              "result": {
                "enum": [
                  "met",
                  "not_met",
                  "undetermined"
                ]
              },
              "reason": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "refs": {
                "type": "array",
                "items": {
                  "$ref": "#/definitions/OldRef"
                },
                "minItems": 0
              },
              "unknown_ids": {
                "type": "array",
                "items": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "minItems": 0
              }
            },
            "required": [
              "id",
              "result",
              "reason",
              "refs",
              "unknown_ids"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        },
        "decision": {
          "type": "object",
          "properties": {
            "status": {
              "enum": [
                "clarifying",
                "waiting_user",
                "ready_for_review",
                "on_hold",
                "out_of_scope",
                "cancelled"
              ]
            },
            "reason_code": {
              "enum": [
                "needs_user_decision",
                "awaiting_reply",
                "understanding_sufficient",
                "required_answer_unknown",
                "conflict_unresolved",
                "no_information_gain",
                "user_paused",
                "budget_exhausted",
                "budget_unconfigured",
                "required_cap_unobservable",
                "input_incomplete",
                "input_over_limit",
                "authorization_missing",
                "unsupported_scope",
                "user_cancelled"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            "refs": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/OldRef"
              },
              "minItems": 0
            },
            "unknown_ids": {
              "type": "array",
              "items": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "minItems": 0
            }
          },
          "required": [
            "status",
            "reason_code",
            "reason",
            "refs",
            "unknown_ids"
          ],
          "additionalProperties": false
        },
        "next_action": {
          "type": "object",
          "properties": {
            "type": {
              "enum": [
                "ask_user",
                "wait",
                "handoff",
                "hold",
                "close"
              ]
            },
            "target_ids": {
              "type": "array",
              "items": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "minItems": 0
            },
            "resume_condition": {
              "anyOf": [
                {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                {
                  "type": "null"
                }
              ]
            }
          },
          "required": [
            "type",
            "target_ids",
            "resume_condition"
          ],
          "additionalProperties": false
        },
        "change_notes": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "item_id": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "reason": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "refs": {
                "type": "array",
                "items": {
                  "$ref": "#/definitions/OldRef"
                },
                "minItems": 0
              }
            },
            "required": [
              "item_id",
              "reason",
              "refs"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        }
      },
      "required": [
        "contract_version",
        "request_id",
        "turn_id",
        "base_revision",
        "scope",
        "summary",
        "unknowns",
        "questions",
        "completion",
        "decision",
        "next_action",
        "change_notes"
      ],
      "additionalProperties": false
    },
    "CurrentControl": {
      "type": "object",
      "properties": {
        "revision": {
          "type": "integer",
          "minimum": 1
        },
        "control": {
          "enum": [
            "none",
            "pause",
            "cancel"
          ]
        },
        "pending_change": {
          "type": "boolean"
        },
        "pending_block": {
          "type": "boolean"
        },
        "next_review_authorized": {
          "type": "boolean"
        },
        "authorization_ref": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "observed_at": {
          "$ref": "#/definitions/Timestamp"
        },
        "input_status": {
          "enum": [
            "complete",
            "missing",
            "over_limit"
          ]
        },
        "budget": {
          "type": "object",
          "properties": {
            "mode": {
              "enum": [
                "record_only",
                "enforced"
              ]
            },
            "status": {
              "enum": [
                "not_applicable",
                "available",
                "exhausted",
                "unconfigured",
                "required_cap_unobservable"
              ]
            },
            "policy_ref": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            }
          },
          "required": [
            "mode",
            "status",
            "policy_ref"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "revision",
        "control",
        "pending_change",
        "pending_block",
        "next_review_authorized",
        "authorization_ref",
        "observed_at",
        "input_status",
        "budget"
      ],
      "additionalProperties": false
    },
    "ReceiveInput": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-RECEIVE-0.1"
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "versions": {
          "$ref": "#/definitions/Versions"
        },
        "f01_handoff": {
          "$ref": "#/definitions/Artifact"
        },
        "f01_artifacts": {
          "type": "object",
          "properties": {
            "input": {
              "$ref": "#/definitions/Artifact"
            },
            "output": {
              "$ref": "#/definitions/Artifact"
            },
            "model_report": {
              "$ref": "#/definitions/Artifact"
            },
            "acceptance": {
              "$ref": "#/definitions/Artifact"
            },
            "state": {
              "$ref": "#/definitions/Artifact"
            }
          },
          "required": [
            "input",
            "output",
            "model_report",
            "acceptance",
            "state"
          ],
          "additionalProperties": false
        },
        "review_evidence": {
          "type": "object",
          "properties": {
            "ai_request": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            },
            "ai_response": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            },
            "user_final": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            }
          },
          "required": [
            "ai_request",
            "ai_response",
            "user_final"
          ],
          "additionalProperties": false
        },
        "current_control": {
          "$ref": "#/definitions/CurrentControl"
        }
      },
      "required": [
        "schema_version",
        "request_identity",
        "versions",
        "f01_handoff",
        "f01_artifacts",
        "review_evidence",
        "current_control"
      ],
      "additionalProperties": false
    },
    "Mapping": {
      "type": "object",
      "properties": {
        "entity": {
          "enum": [
            "source",
            "summary",
            "task"
          ]
        },
        "internal_id": {
          "type": "string",
          "pattern": "^(SRC|SUM|TSK)-[0-9]{4,}$"
        },
        "origin_request_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "origin_revision": {
          "type": "integer",
          "minimum": 1
        },
        "origin_field": {
          "anyOf": [
            {
              "enum": [
                "goal",
                "background",
                "expected_result",
                "use_context",
                "scope_in",
                "scope_out",
                "key_conditions",
                "done_criteria"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "original_id": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "entity",
        "internal_id",
        "origin_request_id",
        "origin_revision",
        "origin_field",
        "original_id"
      ],
      "additionalProperties": false
    },
    "AIStatus": {
      "type": "object",
      "properties": {
        "status": {
          "enum": [
            "not_run",
            "provisionally_aligned",
            "violation",
            "undetermined",
            "unavailable"
          ]
        },
        "subject_sha256": {
          "anyOf": [
            {
              "$ref": "#/definitions/Hash"
            },
            {
              "type": "null"
            }
          ]
        },
        "request_record": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "response_record": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "status",
        "subject_sha256",
        "request_record",
        "response_record",
        "reason"
      ],
      "additionalProperties": false
    },
    "UserStatus": {
      "type": "object",
      "properties": {
        "status": {
          "enum": [
            "not_run",
            "confirmed",
            "partially_confirmed",
            "rejected"
          ]
        },
        "subject_sha256": {
          "anyOf": [
            {
              "$ref": "#/definitions/Hash"
            },
            {
              "type": "null"
            }
          ]
        },
        "record": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "status",
        "subject_sha256",
        "record",
        "reason"
      ],
      "additionalProperties": false
    },
    "SemanticStatus": {
      "type": "object",
      "properties": {
        "ai": {
          "$ref": "#/definitions/AIStatus"
        },
        "user_final": {
          "$ref": "#/definitions/UserStatus"
        }
      },
      "required": [
        "ai",
        "user_final"
      ],
      "additionalProperties": false
    },
    "ModelInput": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-INPUT-0.1"
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "versions": {
          "$ref": "#/definitions/Versions"
        },
        "source_binding": {
          "type": "object",
          "properties": {
            "f01_input_sha256": {
              "$ref": "#/definitions/Hash"
            },
            "f01_output_sha256": {
              "$ref": "#/definitions/Hash"
            },
            "gate_record": {
              "$ref": "#/definitions/Artifact"
            }
          },
          "required": [
            "f01_input_sha256",
            "f01_output_sha256",
            "gate_record"
          ],
          "additionalProperties": false
        },
        "upstream_review": {
          "$ref": "#/definitions/SemanticStatus"
        },
        "sources": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/F01Source"
          },
          "minItems": 1
        },
        "source_metadata": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "internal_source_id": {
                "type": "string",
                "pattern": "^SRC-[0-9]{4,}$"
              },
              "document_version": {
                "anyOf": [
                  {
                    "type": "string",
                    "minLength": 1,
                    "pattern": "\\S"
                  },
                  {
                    "type": "null"
                  }
                ]
              }
            },
            "required": [
              "internal_source_id",
              "document_version"
            ],
            "additionalProperties": false
          },
          "minItems": 1
        },
        "accepted_request": {
          "$ref": "#/definitions/F01Output"
        },
        "verification_tasks": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "id": {
                "type": "string",
                "pattern": "^TSK-[0-9]{4,}$"
              },
              "original": {
                "$ref": "#/definitions/F01Unknown"
              }
            },
            "required": [
              "id",
              "original"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        },
        "source_id_map": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Mapping"
          },
          "minItems": 1
        },
        "review_catalog": {
          "const": [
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
      },
      "required": [
        "schema_version",
        "request_identity",
        "versions",
        "source_binding",
        "upstream_review",
        "sources",
        "source_metadata",
        "accepted_request",
        "verification_tasks",
        "source_id_map",
        "review_catalog"
      ],
      "additionalProperties": false
    },
    "Classification": {
      "type": "object",
      "properties": {
        "target": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "type": {
          "enum": [
            "personal_workflow",
            "automation_proposal",
            "mixed",
            "undetermined"
          ]
        },
        "stage": {
          "enum": [
            "idea",
            "concrete_proposal",
            "undetermined"
          ]
        },
        "purpose": {
          "const": "다음 작은 검증과 그 이유를 정한다."
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "source_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 1
        }
      },
      "required": [
        "target",
        "type",
        "stage",
        "purpose",
        "reason",
        "source_refs"
      ],
      "additionalProperties": false
    },
    "Criterion": {
      "type": "object",
      "properties": {
        "criterion_id": {
          "enum": [
            "NR01",
            "NR02",
            "NR03",
            "NR04"
          ]
        },
        "applicability": {
          "enum": [
            "applicable",
            "not_applicable"
          ]
        },
        "selection_reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "finding_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^FND-[0-9]{4,}$"
          },
          "minItems": 0
        }
      },
      "required": [
        "criterion_id",
        "applicability",
        "selection_reason",
        "finding_refs"
      ],
      "additionalProperties": false
    },
    "Coverage": {
      "type": "object",
      "properties": {
        "summary_id": {
          "type": "string",
          "pattern": "^SUM-[0-9]{4,}$"
        },
        "status": {
          "enum": [
            "addressed",
            "unmet"
          ]
        },
        "finding_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^FND-[0-9]{4,}$"
          },
          "minItems": 0
        },
        "action_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^ACT-[0-9]{4,}$"
          },
          "minItems": 0
        },
        "unmet_reason": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "summary_id",
        "status",
        "finding_refs",
        "action_refs",
        "unmet_reason"
      ],
      "additionalProperties": false
    },
    "Finding": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^FND-[0-9]{4,}$"
        },
        "criterion_id": {
          "enum": [
            "NR01",
            "NR02",
            "NR03",
            "NR04"
          ]
        },
        "claim": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "kind": {
          "enum": [
            "user_statement",
            "provided_claim",
            "inference",
            "proposal",
            "unknown"
          ]
        },
        "supports": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 0
        },
        "opposes": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 0
        },
        "reasoning": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            {
              "type": "null"
            }
          ]
        },
        "impact": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "limitations": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 0
        }
      },
      "required": [
        "id",
        "criterion_id",
        "claim",
        "kind",
        "supports",
        "opposes",
        "reasoning",
        "impact",
        "limitations"
      ],
      "additionalProperties": false
    },
    "Conflict": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^CFL-[0-9]{4,}$"
        },
        "sides": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "claim": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "source_refs": {
                "type": "array",
                "items": {
                  "$ref": "#/definitions/Ref"
                },
                "minItems": 1
              },
              "time_scope": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              }
            },
            "required": [
              "claim",
              "source_refs",
              "time_scope"
            ],
            "additionalProperties": false
          },
          "minItems": 2
        },
        "impact": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "needed_check": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "task_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^TSK-[0-9]{4,}$"
          },
          "minItems": 1
        }
      },
      "required": [
        "id",
        "sides",
        "impact",
        "needed_check",
        "task_refs"
      ],
      "additionalProperties": false
    },
    "Task": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^TSK-[0-9]{4,}$"
        },
        "origin": {
          "enum": [
            "inherited",
            "new"
          ]
        },
        "inherited_task_id": {
          "anyOf": [
            {
              "type": "string",
              "pattern": "^TSK-[0-9]{4,}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "new_task": {
          "anyOf": [
            {
              "type": "object",
              "properties": {
                "kind": {
                  "enum": [
                    "user_decision",
                    "fact_check",
                    "assumption",
                    "conflict"
                  ]
                },
                "description": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "source_refs": {
                  "type": "array",
                  "items": {
                    "$ref": "#/definitions/Ref"
                  },
                  "minItems": 0
                },
                "depends_on": {
                  "type": "array",
                  "items": {
                    "type": "string",
                    "pattern": "^TSK-[0-9]{4,}$"
                  },
                  "minItems": 0
                }
              },
              "required": [
                "kind",
                "description",
                "source_refs",
                "depends_on"
              ],
              "additionalProperties": false
            },
            {
              "type": "null"
            }
          ]
        },
        "task_assessment": {
          "type": "object",
          "properties": {
            "blocks_next_validation": {
              "type": "boolean"
            },
            "impact": {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            "method": {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            "nonblocking_reason": {
              "anyOf": [
                {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                {
                  "type": "null"
                }
              ]
            }
          },
          "required": [
            "blocks_next_validation",
            "impact",
            "method",
            "nonblocking_reason"
          ],
          "additionalProperties": false
        },
        "resolution_proposal": {
          "anyOf": [
            {
              "type": "object",
              "properties": {
                "claim": {
                  "type": "string",
                  "minLength": 1,
                  "pattern": "\\S"
                },
                "source_refs": {
                  "type": "array",
                  "items": {
                    "$ref": "#/definitions/Ref"
                  },
                  "minItems": 1
                }
              },
              "required": [
                "claim",
                "source_refs"
              ],
              "additionalProperties": false
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "id",
        "origin",
        "inherited_task_id",
        "new_task",
        "task_assessment",
        "resolution_proposal"
      ],
      "additionalProperties": false
    },
    "Disposition": {
      "type": "object",
      "properties": {
        "value": {
          "enum": [
            "hold",
            "revise",
            "needs_evidence",
            "proceed_to_validation"
          ]
        },
        "signals": {
          "type": "object",
          "properties": {
            "no_permitted_next_validation": {
              "type": "boolean"
            },
            "known_constraint_mismatch": {
              "type": "boolean"
            },
            "decision_changing_evidence_gap": {
              "type": "boolean"
            }
          },
          "required": [
            "no_permitted_next_validation",
            "known_constraint_mismatch",
            "decision_changing_evidence_gap"
          ],
          "additionalProperties": false
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "other_reasons": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 0
        },
        "finding_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^FND-[0-9]{4,}$"
          },
          "minItems": 1
        },
        "task_refs": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^TSK-[0-9]{4,}$"
          },
          "minItems": 0
        }
      },
      "required": [
        "value",
        "signals",
        "reason",
        "other_reasons",
        "finding_refs",
        "task_refs"
      ],
      "additionalProperties": false
    },
    "Action": {
      "type": "object",
      "properties": {
        "id": {
          "type": "string",
          "pattern": "^ACT-[0-9]{4,}$"
        },
        "order": {
          "type": "integer",
          "minimum": 1
        },
        "kind": {
          "enum": [
            "clarify_condition",
            "obtain_evidence",
            "revise_proposal",
            "bounded_validation"
          ]
        },
        "action": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "purpose": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "selection_reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "source_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 0
        },
        "needed_materials": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        },
        "prerequisites": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        },
        "observations": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        },
        "decision_changes": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "condition": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "then": {
                "enum": [
                  "hold",
                  "revise",
                  "needs_evidence",
                  "proceed_to_validation"
                ]
              }
            },
            "required": [
              "condition",
              "then"
            ],
            "additionalProperties": false
          },
          "minItems": 1
        },
        "depends_on": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^ACT-[0-9]{4,}$"
          },
          "minItems": 0
        }
      },
      "required": [
        "id",
        "order",
        "kind",
        "action",
        "purpose",
        "selection_reason",
        "source_refs",
        "needed_materials",
        "prerequisites",
        "observations",
        "decision_changes",
        "depends_on"
      ],
      "additionalProperties": false
    },
    "Review": {
      "type": "object",
      "properties": {
        "classification": {
          "$ref": "#/definitions/Classification"
        },
        "criteria": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Criterion"
          },
          "minItems": 4
        },
        "request_coverage": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Coverage"
          },
          "minItems": 1
        },
        "findings": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Finding"
          },
          "minItems": 1
        },
        "conflicts": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Conflict"
          },
          "minItems": 0
        },
        "verification_tasks": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Task"
          },
          "minItems": 0
        },
        "proposed_disposition": {
          "$ref": "#/definitions/Disposition"
        },
        "next_actions": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Action"
          },
          "minItems": 1
        },
        "limitations": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        }
      },
      "required": [
        "classification",
        "criteria",
        "request_coverage",
        "findings",
        "conflicts",
        "verification_tasks",
        "proposed_disposition",
        "next_actions",
        "limitations"
      ],
      "additionalProperties": false
    },
    "Recheck": {
      "type": "object",
      "properties": {
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "affected_summary_ids": {
          "type": "array",
          "items": {
            "type": "string",
            "pattern": "^SUM-[0-9]{4,}$"
          },
          "minItems": 1
        },
        "supporting_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 0
        },
        "conflicting_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Ref"
          },
          "minItems": 1
        },
        "required_resolution": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "reason",
        "affected_summary_ids",
        "supporting_refs",
        "conflicting_refs",
        "required_resolution"
      ],
      "additionalProperties": false
    },
    "ModelOutput": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-REVIEW-0.1"
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "input_sha256": {
          "$ref": "#/definitions/Hash"
        },
        "mode": {
          "enum": [
            "review",
            "f01_recheck_required"
          ]
        },
        "review": {
          "anyOf": [
            {
              "$ref": "#/definitions/Review"
            },
            {
              "type": "null"
            }
          ]
        },
        "recheck": {
          "anyOf": [
            {
              "$ref": "#/definitions/Recheck"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "schema_version",
        "request_identity",
        "input_sha256",
        "mode",
        "review",
        "recheck"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "mode": {
                "const": "review"
              }
            }
          },
          "then": {
            "properties": {
              "review": {
                "$ref": "#/definitions/Review"
              },
              "recheck": {
                "type": "null"
              }
            }
          }
        },
        {
          "if": {
            "properties": {
              "mode": {
                "const": "f01_recheck_required"
              }
            }
          },
          "then": {
            "properties": {
              "review": {
                "type": "null"
              },
              "recheck": {
                "$ref": "#/definitions/Recheck"
              }
            }
          }
        }
      ]
    },
    "CheckRow": {
      "type": "object",
      "properties": {
        "check_id": {
          "type": "string",
          "pattern": "^N05-(G|V|R|S|M)[0-9]{2}$"
        },
        "status": {
          "enum": [
            "passed",
            "failed",
            "unavailable",
            "not_run"
          ]
        },
        "required": {
          "type": "boolean"
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "evidence_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Artifact"
          },
          "minItems": 0
        }
      },
      "required": [
        "check_id",
        "status",
        "required",
        "reason",
        "evidence_refs"
      ],
      "additionalProperties": false
    },
    "CheckResult": {
      "type": "object",
      "properties": {
        "status": {
          "enum": [
            "passed",
            "failed",
            "unavailable",
            "not_run"
          ]
        },
        "record": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        }
      },
      "required": [
        "status",
        "record",
        "reason"
      ],
      "additionalProperties": false
    },
    "CheckRecord": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-CHECK-0.1"
        },
        "record_kind": {
          "enum": [
            "execution",
            "illustrative"
          ]
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "checks_version": {
          "const": "N05-CHECKS-0.1"
        },
        "phase": {
          "enum": [
            "gate",
            "review",
            "render",
            "notice"
          ]
        },
        "subjects": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Artifact"
          },
          "minItems": 1
        },
        "rows": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/CheckRow"
          },
          "minItems": 1
        },
        "status": {
          "enum": [
            "passed",
            "failed",
            "unavailable"
          ]
        },
        "checked_at": {
          "$ref": "#/definitions/Timestamp"
        },
        "checkpoint": {
          "enum": [
            "admission",
            "before_call",
            "before_adoption",
            "before_publication",
            "output_validation",
            "render_validation",
            "notice_validation"
          ]
        }
      },
      "required": [
        "schema_version",
        "record_kind",
        "request_identity",
        "checks_version",
        "phase",
        "subjects",
        "rows",
        "status",
        "checked_at",
        "checkpoint"
      ],
      "additionalProperties": false
    },
    "Notice": {
      "type": "object",
      "properties": {
        "reason_code": {
          "enum": [
            "f01_not_ready",
            "input_invalid",
            "verification_unavailable",
            "authorization_missing",
            "user_paused",
            "user_cancelled",
            "request_changed",
            "policy_blocked",
            "f01_recheck_required",
            "review_invalid",
            "review_execution_failed",
            "semantic_blocked",
            "render_invalid"
          ]
        },
        "message": {
          "type": "string",
          "minLength": 1,
          "pattern": "\\S"
        },
        "unfinished": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        },
        "resume_conditions": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 1
        },
        "record_refs": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Artifact"
          },
          "minItems": 0
        }
      },
      "required": [
        "reason_code",
        "message",
        "unfinished",
        "resume_conditions",
        "record_refs"
      ],
      "additionalProperties": false
    },
    "Usage": {
      "type": "object",
      "properties": {
        "model_calls": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "input_tokens": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "output_tokens": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "elapsed_ms": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "cost": {
          "anyOf": [
            {
              "type": "number",
              "minimum": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "currency": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "pattern": "\\S"
            },
            {
              "type": "null"
            }
          ]
        },
        "unmeasured_reasons": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "minItems": 0
        }
      },
      "required": [
        "model_calls",
        "input_tokens",
        "output_tokens",
        "elapsed_ms",
        "cost",
        "currency",
        "unmeasured_reasons"
      ],
      "additionalProperties": false
    },
    "RunResult": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-RUN-0.1"
        },
        "record_kind": {
          "enum": [
            "execution",
            "illustrative"
          ]
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "versions": {
          "$ref": "#/definitions/Versions"
        },
        "execution_status": {
          "enum": [
            "not_started",
            "running",
            "completed",
            "failed",
            "on_hold",
            "out_of_scope",
            "cancelled"
          ]
        },
        "gate_check": {
          "$ref": "#/definitions/CheckResult"
        },
        "review_validation": {
          "$ref": "#/definitions/CheckResult"
        },
        "adopted_review": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "effective_disposition": {
          "anyOf": [
            {
              "enum": [
                "hold",
                "revise",
                "needs_evidence",
                "proceed_to_validation"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "upstream_review": {
          "$ref": "#/definitions/SemanticStatus"
        },
        "semantic_review": {
          "$ref": "#/definitions/SemanticStatus"
        },
        "rendering_validation": {
          "$ref": "#/definitions/CheckResult"
        },
        "notice_validation": {
          "$ref": "#/definitions/CheckResult"
        },
        "published_report": {
          "anyOf": [
            {
              "$ref": "#/definitions/Artifact"
            },
            {
              "type": "null"
            }
          ]
        },
        "notice": {
          "anyOf": [
            {
              "$ref": "#/definitions/Notice"
            },
            {
              "type": "null"
            }
          ]
        },
        "provenance": {
          "type": "object",
          "properties": {
            "received_input": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            },
            "model_input": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            },
            "raw_model_output": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            },
            "current_control_records": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/Artifact"
              },
              "minItems": 0
            },
            "revokes": {
              "type": "array",
              "items": {
                "$ref": "#/definitions/Artifact"
              },
              "minItems": 0
            }
          },
          "required": [
            "received_input",
            "model_input",
            "raw_model_output",
            "current_control_records",
            "revokes"
          ],
          "additionalProperties": false
        },
        "usage": {
          "$ref": "#/definitions/Usage"
        },
        "failures": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "code": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "phase": {
                "enum": [
                  "gate",
                  "review",
                  "semantic",
                  "control",
                  "render",
                  "notice"
                ]
              },
              "reason": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "record": {
                "anyOf": [
                  {
                    "$ref": "#/definitions/Artifact"
                  },
                  {
                    "type": "null"
                  }
                ]
              }
            },
            "required": [
              "code",
              "phase",
              "reason",
              "record"
            ],
            "additionalProperties": false
          },
          "minItems": 0
        }
      },
      "required": [
        "schema_version",
        "record_kind",
        "request_identity",
        "versions",
        "execution_status",
        "gate_check",
        "review_validation",
        "adopted_review",
        "effective_disposition",
        "upstream_review",
        "semantic_review",
        "rendering_validation",
        "notice_validation",
        "published_report",
        "notice",
        "provenance",
        "usage",
        "failures"
      ],
      "additionalProperties": false
    },
    "SemanticRecord": {
      "type": "object",
      "properties": {
        "schema_version": {
          "const": "N05-SEMANTIC-0.1"
        },
        "record_kind": {
          "enum": [
            "execution",
            "illustrative"
          ]
        },
        "request_identity": {
          "$ref": "#/definitions/Identity"
        },
        "actor": {
          "enum": [
            "ai",
            "user"
          ]
        },
        "rubric_version": {
          "const": "N05-MEANING-0.1"
        },
        "subjects": {
          "type": "object",
          "properties": {
            "model_input": {
              "$ref": "#/definitions/Artifact"
            },
            "raw_model_output": {
              "$ref": "#/definitions/Artifact"
            },
            "published_report": {
              "anyOf": [
                {
                  "$ref": "#/definitions/Artifact"
                },
                {
                  "type": "null"
                }
              ]
            }
          },
          "required": [
            "model_input",
            "raw_model_output",
            "published_report"
          ],
          "additionalProperties": false
        },
        "verdicts": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "check_id": {
                "enum": [
                  "N05-M01",
                  "N05-M02",
                  "N05-M03",
                  "N05-M04",
                  "N05-M05",
                  "N05-M06",
                  "N05-M07",
                  "N05-M08"
                ]
              },
              "status": {
                "enum": [
                  "aligned",
                  "violation",
                  "undetermined"
                ]
              },
              "reason": {
                "type": "string",
                "minLength": 1,
                "pattern": "\\S"
              },
              "source_refs": {
                "type": "array",
                "items": {
                  "$ref": "#/definitions/Ref"
                }
              }
            },
            "required": [
              "check_id",
              "status",
              "reason",
              "source_refs"
            ],
            "additionalProperties": false
          }
        },
        "actor_record": {
          "$ref": "#/definitions/Artifact"
        }
      },
      "required": [
        "schema_version",
        "record_kind",
        "request_identity",
        "actor",
        "rubric_version",
        "subjects",
        "verdicts",
        "actor_record"
      ],
      "additionalProperties": false
    }
  }
}
```

## 4. 자동으로 증명하지 않는 것

스키마 통과는 JSON 구조의 타당성이다. 원문이 분류·주장을 뒷받침하는지, 조건 누락·왜곡이 없는지, 첫 행동이 유용한지, 관측된 상태가 실제인지까지 증명하지 않는다. G/V/R/S 검사와 M 의미 대조의 범위를 [검사 문서](checks-and-acceptance-v01.md)에 분리했다. 범용 자연어 수치 계산기나 전 분야 법적·사업적 정답 판정은 이번 계약에 포함하지 않는다.

