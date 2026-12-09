from pathlib import Path
import json
r=Path(__file__).resolve().parent;p=r.parent.parent/"ai-review-system-design.md"
d=json.loads((r/"comparison-validation.json").read_text(encoding="utf-8-sig"))
assert d["output_count"]==48 and d["sample_count"]==6
s=p.read_text(encoding="utf-8-sig")
assert "## 19. " not in s
head,tail=s.split("## 14. ",1)
lines=[]
for line in head.splitlines(keepends=True):
 if line.startswith("- 확인 범위:"):
  line="- 확인 범위: 개념·GitHub 원본 분석, 가상 사례와 프롬프트 작성, 원안·개정 표본 시험, 개정 0.3 전체 실행, 충분·상충 근거 비교, 개정 0.4 재실행과 각 3회 반복에 이어 개정 0.5로 두 사례를 각각 3회 새로 전체 실행했다. 실제 출력·근거 처리·전달·형식·계산 검사와 편차·보완점은 14–19절에 기록했다. 실제 고객 수요·문서 처리 성능·운영 비용과 서비스 구현은 검증하지 않았다.\n"
 elif line.startswith("- 13절의 역할별 지침·출력 규약을"):
  line="- 13절의 역할별 지침·출력 규약을 다른 사례에 적용했을 때의 품질과 일반적인 재현성. 0.4의 반복 편차는 18절, 이를 분류·준비·세부 형식 규약으로 보완한 0.5의 각 3회 결과는 19절에 있다. 모호한 분류 경계·동적 역할 선택·구현 준비 true의 전체 실행과 제공 상태 목록의 신뢰성은 추가 검토가 필요하다.\n"
 elif line.startswith("2. 반복에서 드러난"):
  line="2. 0.5에서 명시한 분류·준비·세부 형식을 모호한 복합 대상, 실제 업무·문서·조사·계획 대상, 구현 자료가 모두 준비된 사례에도 적용한다. 도구 실패·중복 응답·시간 초과·사례 변경과 시간 계산 불가의 전체 실행은 별도로 시험한다. 두 합성 사례의 각 3회 관찰을 일반 재현성으로 확대하지 않는다.\n"
 elif line.startswith("- 상태: 원안·개정 표본과 0.3"):
  line="- 상태: 원안·개정 표본과 0.3·0.4 시험을 거쳐 0.5로 분류·준비·세부 출력 구조를 보완하고 두 사례를 각각 3회 새로 전체 실행했다. 실제 48개 출력과 회귀·참조·계산·전달 검사의 결과 및 남은 보완점은 19절에 있다. 서비스 실행 프로그램·일반 JSON Schema 전체 지원·모델 간 비교는 구현하지 않았다.\n"
 elif line.startswith("- 13.2·13.5·13.7·13.8"):
  line="- 13.2·13.5·13.7·13.8의 JSON은 과거 0.1 규약의 수작업 입력·출력 예시이며 실제 실행 로그가 아니다. 13.13의 JSON은 0.4 공통 정의이고, 현재 실행은 13.14절의 0.5/스키마 0.2 공통 정의를 사용한다. 변경 전 13절은 [원안 0.1 보존본](ai-review-runs/2026-11-02-01/protocol-v01-snapshot.md), 실제 출력은 14–19절의 실행 기록에서 확인한다. JSON은 항목과 값을 일정한 구조로 기록하는 형식이다.\n"
 elif line.startswith("- 실제 응답의 지침·필드·ID"):
  line=line.rstrip()+" 0.5의 분류·준비·세부 구조 보완과 두 사례 각 3회 새 실행은 19절에 추가했다.\n"
 lines.append(line)
head="".join(lines)
marker="1. 가상 사례에서 도출한 질문을 실제 대상 사용자"
para="개정 0.5에서는 대상 유형의 포함·제외 조건, 검증 계획과 서비스 구현 프롬프트의 별도 준비 조건, 중첩 출력 구조를 공통 정의로 고정하고 검증기도 맞췄다. 두 사례 각 3회의 새 출력 48개와 남은 보완점은 19절 및 [0.5 반복 실행 기록](ai-review-runs/2026-11-02-06/README.md)에 있다.\n\n"
assert marker in head
head=head.replace(marker,para+marker,1)
s=head+"## 14. "+tail
s=s.replace("## 변경 이력",(r/"main-result-section.md").read_text(encoding="utf-8-sig")+"\n## 변경 이력",1)
passed=sum(x["validation_pass"] for x in d["results"])
entry=f"| 2026-11-02 | 개정 0.5에서 대상 분류·검증 계획/서비스 구현 준비 조건·세부 출력 형식을 공통 계약으로 정의하고 검증기를 맞췄다. 출력 스키마를 0.2로 올리고 두 가상 사례를 각각 3회 새로 전체 실행하여 13.14·19절에 반영했다. | 실제 새 출력 48건, 회차별 전체 검사 {passed}/6 통과. 선택 이유 {d['selection_reason_count']}/36·필수 시간 {d['required_time_pass_count']}/18, 개발 회귀 131개. 2A C1의 정답 수 오기를 취합이 명시적으로 기각했으나 자동 검사는 놓친 수치 검증 공백도 기록했다. 제공 상태 목록 추가의 영향·해소된 충돌 표현·경계/구현 준비 true의 전체 실행 등 남은 보완점을 기록했다. 기존 원본 보존·실제 서비스 미구현. |\n"
s=s.replace("\n\n[source-code-review]:","\n"+entry+"\n[source-code-review]:",1)
p.write_text(s,encoding="utf-8",newline="\n")
print("Updated active status, section 19, and changelog; protected history will be checked separately.")

