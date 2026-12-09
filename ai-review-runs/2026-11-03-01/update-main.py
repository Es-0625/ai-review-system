"""Apply only current-version metadata and appended 0.6 specification/results."""
from pathlib import Path
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');current=MAIN.read_text(encoding='utf-8-sig')
previous_after=ROOT/'main-document-after.txt'
assert current==before or (previous_after.exists() and current==previous_after.read_text(encoding='utf-8-sig')),'Main document changed outside this update; inspect before writing'
text=before.replace('- 마지막 갱신: 2026-11-02 (Asia/Seoul)','- 마지막 갱신: 2026-11-03 (Asia/Seoul)',1)
lines=text.splitlines()
for i,line in enumerate(lines):
 if line.startswith('- 확인 범위:'):
  lines[i]=line+' 0.6에서는 검색 수치 재계산·표시·참조·충돌 검증을 추가하고 같은 두 사례를 각각 1회 새로 실행했다. 실제 출력 16개와 개발/실험의 별도 검사 결과는 20절에 있다.'
text='\n'.join(lines)+'\n'
anchor='개정 0.5에서는 대상 유형의 포함·제외 조건, 검증 계획과 서비스 구현 프롬프트의 별도 준비 조건, 중첩 출력 구조를 공통 정의로 고정하고 검증기도 맞췄다. 두 사례 각 3회의 새 출력 48개와 남은 보완점은 19절 및 [0.5 반복 실행 기록](ai-review-runs/2026-11-02-06/README.md)에 있다.'
assert anchor in text
text=text.replace(anchor,anchor+'\n\n개정 0.6에서는 원문 마스크 기반 검색 정답 수·과제 수·정답률 검증과 고정 표시·충돌 보존을 추가했다. 기존 A/B 각 1회의 새 출력 16개와 남은 한계는 20절 및 [0.6 실행 기록](ai-review-runs/2026-11-03-01/README.md)에 있다. 제3 사례는 [필요 입력과 다음 작업](ai-review-runs/2026-11-03-01/next-case-preparation.md)만 정리했으며 아직 구성·실행하지 않았다.',1)
a=text.index('## 13. ');z=text.index('### 13.2. ',a);prefix=text[a:z]
prefix=prefix.replace('- 버전: 프롬프트 개정 0.5, 공통 JSON 출력 schema_version은 문자열 "0.2"다. 13.14절에서 대상 분류·준비 단계·세부 출력 구조를 명시한다. 0.4의 selection_reason·시간 집계 규칙은 유지하며 0.1 출력 예시는 과거 규약으로 보존한다.','- 버전: 프롬프트 개정 0.6, 공통 JSON 출력 schema_version은 문자열 "0.3"다. 13.15절에서 검색 수치·표시·참조·충돌을 정의한다. 0.5 분류·준비 조건과 0.4 selection_reason·시간 규칙은 유지하며 과거 규약과 출력 예시는 보존한다.')
prefix=prefix.replace('- 상태: 원안·개정 표본과 0.3·0.4 시험을 거쳐 0.5로 분류·준비·세부 출력 구조를 보완하고 두 사례를 각각 3회 새로 전체 실행했다. 실제 48개 출력과 회귀·참조·계산·전달 검사의 결과 및 남은 보완점은 19절에 있다. 서비스 실행 프로그램·일반 JSON Schema 전체 지원·모델 간 비교는 구현하지 않았다.','- 상태: 0.5의 반복 시험 뒤 0.6에서 검색 수치 검증을 보완하고 같은 A/B를 각각 1회 새로 전체 실행했다. 실제 16개 출력과 별도 개발·실험 검사, 자유 서술의 한계는 20절에 있다. 서비스 실행 프로그램·일반 JSON Schema 전체 지원·모델 간 비교는 구현하지 않았다.')
prefix=prefix.replace('현재 실행은 13.14절의 0.5/스키마 0.2 공통 정의를 사용한다.','현재 실행은 13.15절의 0.6/스키마 0.3 공통 정의를 사용한다.').replace('실제 출력은 14–19절','실제 출력은 14–20절').replace('13.14절의 최신 공통 계약','13.15절의 최신 공통 계약')
prefix=prefix.replace('해당 사례의 C2·C6은 time_calculation 포함 |','quality_calculations·quality_conflicts 포함, C2·C6은 time_calculation 포함 |').replace('해당 사례의 time_calculation |','quality_calculations·quality_conflicts·time_calculation |')
text=text[:a]+prefix+text[z:]
spec=(ROOT/'main-spec-section.md').read_text(encoding='utf-8-sig');results=(ROOT/'main-result-section.md').read_text(encoding='utf-8-sig')
assert text.count('## 14. ')==1 and text.count('## 변경 이력')==1
text=text.replace('## 14. ',spec+'## 14. ',1).replace('## 변경 이력',results+'## 변경 이력',1)
row='| 2026-11-03 | 개정 0.6의 검색 정답 수·과제 수·정답률과 고정 표시·명시적 참조·충돌 검증을 공통 계약으로 추가했다. 이전 분류·준비·선택 이유·시간 규칙을 유지하고 A/B를 각각 1회 새로 실행해 13.15·20절에 기록했다. | 개발 시험 356개 통과와 실제 새 출력 16개를 구분했다. 실제 검색 계산 49개는 일치했으나 끝 마침표 차이로 검토·취합 14개가 실패했고 자체 형식 점검과도 어긋났다. 자유 서술 전체와 근거 진실성은 미검증이다. 원본과 동결 규약 보존, 제3 사례는 준비 목록만 작성하고 실행하지 않았다. |'
marker='\n\n[source-code-review]:'
assert marker in text
text=text.replace(marker,'\n'+row+marker,1)
MAIN.write_text(text,encoding='utf-8',newline='\n');previous_after.write_text(text,encoding='utf-8',newline='\n')
print('Main document updated with 13.15 and 20; historical sections retained.')
