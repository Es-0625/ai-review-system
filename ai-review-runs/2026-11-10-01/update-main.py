"""Append 0.7 specification/results and refresh only current-version metadata."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');current=MAIN.read_text(encoding='utf-8-sig');saved=ROOT/'main-document-after.txt'
assert current==before or (saved.exists() and current==saved.read_text(encoding='utf-8-sig')),'Main changed outside this update; inspect before merging'
data=json.loads((ROOT/'comparison-validation.json').read_text(encoding='utf-8'));diag=json.loads((ROOT/'display-diagnosis.json').read_text(encoding='utf-8'))
text=before.replace('- 마지막 갱신: 2026-11-03 (Asia/Seoul)','- 마지막 갱신: 2026-11-10 (Asia/Seoul)',1)
lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('- 확인 범위:'):lines[i]=line+' 0.7에서 표시 템플릿·실제 검사 전달·확인 필드를 보완한 A/B 각 1회 결과는 21절에 기록했다.'
text='\n'.join(lines)+'\n'
anchor='## 12. '
position=text.index(anchor)
text=text[:position]+'개정 0.7에서는 정확한 표시 템플릿을 공유하고 실제 검증 결과를 조정 입력에 전달했다. A/B 각 1회의 새 출력 16개와 남은 보완점은 21절 및 [0.7 실행 기록](ai-review-runs/2026-11-10-01/README.md)에 기록했다. 제3 사례는 아직 실행하지 않았다.\n\n'+text[position:]
a=text.index('## 13. ');z=text.index('### 13.2. ',a);prefix=text[a:z]
parts=prefix.splitlines()
for i,line in enumerate(parts):
 if line.startswith('- 버전:'):parts[i]='- 버전: 프롬프트 개정 0.7, 출력 schema_version은 문자열 "0.4"다. 13.16절에서 정확한 표시 템플릿과 실제 검증 결과 전달·확인 필드를 정의한다. 기존 분류·준비·선택 이유·시간·검색 수치·충돌 규칙과 과거 출력 예시는 보존한다.'
 if line.startswith('- 상태:'):parts[i]='- 상태: 0.6 표시 실패와 자체 점검 불일치를 보완한 0.7로 A/B를 각각 1회 새로 전체 실행했다. 실제 16개 출력, 별도 개발 시험, 자동 검사와 의미 검토의 결과·한계는 21절에 있다. 제3 사례·실제 서비스 구현·모델 간 비교는 수행하지 않았다.'
prefix='\n'.join(parts)+'\n'
prefix=prefix.replace('현재 실행은 13.15절의 0.6/스키마 0.3 공통 정의를 사용한다.','현재 실행은 13.16절의 0.7/스키마 0.4 공통 정의를 사용한다.').replace('실제 출력은 14–20절','실제 출력은 14–21절').replace('13.15절의 최신 공통 계약','13.16절의 최신 공통 계약')
prefix=prefix.replace('ReviewResult들 + 실행 기록 + ReviewSummary 규약','ReviewResult들 + 실행 기록 + 실제 review_validation + ReviewSummary 규약').replace('quality_calculations·quality_conflicts·time_calculation |','quality_calculations·quality_conflicts·time_calculation·validation_receipt |')
text=text[:a]+prefix+text[z:]
spec=(ROOT/'main-spec-section.md').read_text(encoding='utf-8');result=(ROOT/'main-result-section.md').read_text(encoding='utf-8')
assert text.count('## 14. ')==1 and text.count('## 변경 이력')==1
text=text.replace('## 14. ',spec+'## 14. ',1).replace('## 변경 이력',result+'## 변경 이력',1)
row=f"| 2026-11-10 | 개정 0.7에서 정확한 표시 템플릿 공유, 실제 검증 보고서 전달, 취합의 validation_receipt를 추가하고 13.16·21절에 기록했다. | 개발 시험 441개와 실제 A/B 각 1회 출력 16개를 구분했다. 표시 {diag['display_pass_count']}/{diag['entry_count']}, 보고서 전달 {data['validation_handoff_pass_count']}/2, 확인 필드 {data['validation_receipt_pass_count']}/2 통과. 원본·기존 규칙 보존, 제3 사례와 실제 서비스 구현은 미수행. |"
marker='\n\n[source-code-review]:';assert marker in text
text=text.replace(marker,'\n'+row+marker,1)
MAIN.write_text(text,encoding='utf-8',newline='\n');saved.write_text(text,encoding='utf-8',newline='\n')
print('Updated current metadata, sections 13.16 and 21; historical records retained.')
