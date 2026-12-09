from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');current=MAIN.read_text(encoding='utf-8-sig');saved=ROOT/'main-document-after.txt'
assert current==before or (saved.exists() and current==saved.read_text(encoding='utf-8-sig')),'Main changed externally; inspect before merging'
data=json.loads((ROOT/'comparison-validation.json').read_text(encoding='utf-8'));dev=json.loads((ROOT/'development-validation.json').read_text(encoding='utf-8'))
lines=before.splitlines()
for i,line in enumerate(lines):
 if line.startswith('- 확인 범위:'):lines[i]=line+' 0.8의 C4 직접 조건·품질 의존성 분리와 A/B 각 1회 결과는 22절에 기록했다.'
text='\n'.join(lines)+'\n'
position=text.index('## 12. ')
text=text[:position]+'개정 0.8에서는 C4의 직접 상태와 품질 의존성·적용 상태를 분리했다. 새 A/B 전체 실행과 남은 보완점은 22절 및 [0.8 실행 기록](ai-review-runs/2026-11-10-02/README.md)에 기록했다.\n\n'+text[position:]
a=text.index('## 13. ');z=text.index('### 13.2. ',a);parts=text[a:z].splitlines()
for i,line in enumerate(parts):
 if line.startswith('- 버전:'):parts[i]='- 버전: 프롬프트 개정 0.8, 출력 schema_version은 문자열 "0.5"다. 13.17절에서 C4 직접 조건·의존성·적용 상태를 정의한다. 기존 분류·준비·선택 이유·시간·검색 수치·표시·검증 보고서 전달과 과거 원본은 보존한다.'
 if line.startswith('- 상태:'):parts[i]='- 상태: C4 판단 편차를 보완한 0.8로 A/B를 각각 1회 새로 전체 실행했다. 실제 16개 출력과 별도 개발 시험, 자동 검사·의미 검토 및 남은 한계는 22절에 있다. 제3 사례·실제 서비스 구현·모델 간 비교는 수행하지 않았다.'
prefix='\n'.join(parts)+'\n'
prefix=prefix.replace('현재 실행은 13.16절의 0.7/스키마 0.4 공통 정의를 사용한다.','현재 실행은 13.17절의 0.8/스키마 0.5 공통 정의를 사용한다.').replace('실제 출력은 14–21절','실제 출력은 14–22절').replace('13.16절의 최신 공통 계약','13.17절의 최신 공통 계약')
prefix=prefix.replace('C2·C6은 time_calculation 포함 |','C2·C6은 time_calculation 포함, C4는 c4_assessment 포함 |').replace('time_calculation·validation_receipt |','time_calculation·validation_receipt·c4_assessment |')
text=text[:a]+prefix+text[z:]
text=text.replace('## 14. ',(ROOT/'main-spec-section.md').read_text(encoding='utf-8')+'## 14. ',1)
text=text.replace('## 변경 이력',(ROOT/'main-result-section.md').read_text(encoding='utf-8')+'## 변경 이력',1)
row=f"| 2026-11-10 | 개정 0.8의 C4 직접 조건·품질 의존성·적용 상태를 프롬프트와 검증기에 함께 반영하고 13.17·22절에 기록했다. | 개발 시험 {dev['pass_count']}/{dev['tests']}, 실제 A/B 각 1회 출력 16개. C4 검사 {data['c4_checks_pass_count']}/4, 전체 자동 검사 {str(data['all_validation_pass']).lower()}, 사후 판단 대조 {str(data['all_oracle_checks_pass']).lower()}. 이전 원본 보존, 제3 사례·실제 구현 미수행. |"
marker='\n\n[source-code-review]:';assert marker in text
text=text.replace(marker,'\n'+row+marker,1)
MAIN.write_text(text,encoding='utf-8',newline='\n');saved.write_text(text,encoding='utf-8',newline='\n')
print('Updated current metadata and added sections 13.17 and 22; historical sections preserved.')
