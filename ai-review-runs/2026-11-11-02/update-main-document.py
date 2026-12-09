from pathlib import Path
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8');current=MAIN.read_text(encoding='utf-8')
assert current==before,'Main document changed independently; inspect before updating'
lines=current.splitlines(True)
for i,line in enumerate(lines):
 if line.startswith('- 버전: 프롬프트 개정 0.8'):
  lines[i]='- 버전: 프롬프트 개정 0.9, 출력 schema_version은 문자열 "0.6"이다. 13.18절에서 고정 목적 문구·수신/검증/채택 상태·응답/전체 실행 검사 분리를 정의한다. 기존 분류·준비 요구 자료·선택 이유·시간·검색·표시·C4 조건과 과거 원본은 보존한다.\n'
 elif line.startswith('- 상태: C4 판단 편차'):
  lines[i]='- 상태: 0.9에서 failed/unavailable을 새 조정 취합으로 각각 1회 재실행했다. 두 안전한 보류 응답 검사는 통과했고 전체 실행은 입력 실패·보고서 미제공으로 실패를 유지했다. 실제 결과·개발 시험·한계는 24절에 있다. 제3 사례·최종 구현 프롬프트·실제 서비스 구현은 수행하지 않았다.\n'
 elif line.startswith('- 13.2·13.5·13.7·13.8'):
  lines[i]=line.replace('13.17절의 0.8/스키마 0.5','13.18절의 0.9/스키마 0.6').replace('14–22절','14–24절')
text=''.join(lines)
anchor='- 추가 확인: 0.8을 유지한 failed/unavailable 검증 전달 시험에서 새 조정 취합을 각각 1회 실행했다. 제외·차단은 지켰지만 고정 목적 문구 오류와 미검증 상태·검사 경로의 불일치가 남았으며 23절에 기록했다.\n'
assert anchor in text
text=text.replace(anchor,anchor+'- 최신 확인: 0.9의 고정 문구·상태·검사 분리 정의는 13.18절, failed/unavailable 실제 취합 각 1회 결과는 24절에 있다. 두 안전한 보류 응답 검사는 통과했고 전체 성공은 허용하지 않았다.\n',1)
text=text.replace('## 12. 이 문서를 이어서 기록하는 방법','개정 0.9에서는 고정 목적·미검증 상태·응답/전체 검사 분리를 보완했다. 실제 두 취합에서 목적 문구와 상태 표현이 맞고 안전한 보류 응답 검사가 통과한 결과는 24절에 기록했다. 반복 안정성과 완전 준비 입력의 대조, 실제 서비스 검증은 후속 과제로 남는다.\n\n## 12. 이 문서를 이어서 기록하는 방법',1)
text=text.replace('## 14. 실제 조정·검토 에이전트 시험',(ROOT/'section-13-18.md').read_text(encoding='utf-8')+'\n## 14. 실제 조정·검토 에이전트 시험',1)
text=text.replace('## 변경 이력',(ROOT/'section-24.md').read_text(encoding='utf-8')+'\n## 변경 이력',1)
oldrow=next(line for line in text.splitlines() if line.startswith('| 2026-11-11 | 0.8을 유지한 failed/unavailable'))
newrow='| 2026-11-11 | 0.9 고정 목적·수신/검증/채택 상태·안전 보류 응답과 전체 실행 검사를 함께 정의하고 13.18·24절에 기록했다. | 개발 877/877, 실제 새 취합 2개는 응답 검사 통과·전체 실행 실패 유지. 이전 1,504개·동결 169개·새 출력 2개 보존. 기존 검토는 복사본 메타데이터만 이관했으며 새 독립 검토로 세지 않았다. 재호출·원본 보정·제3 사례·서비스 구현 없음. |'
text=text.replace(oldrow,oldrow+'\n'+newrow,1)
MAIN.write_text(text,encoding='utf-8')
print('Main document updated: current metadata, 13.18, 24, changelog; historical content retained')
