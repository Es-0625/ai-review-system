from pathlib import Path
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig');current=MAIN.read_text(encoding='utf-8-sig')
assert before==current,'Main document changed since snapshot; inspect instead of overwriting'
s=before
line=next(x for x in s.splitlines() if x.startswith('- 최신 확인:'))
s=s.replace(line,line.replace('- 최신 확인:','- 0.9 첫 확인:',1)+'\n- 최신 확인: 제3 가상 사례 C에서 구현 자료를 모두 제공하고 검증 보고서만 바꿔 실제 조정 취합을 각 1회 실행했다. passed는 구현 준비 true, failed/unavailable은 false였고 모두 누락 입력은 없었다. 준비 판단의 범위·검사·원본 보존·한계는 25절에 있다.',1)
line=next(x for x in s.splitlines() if x.startswith('- 상태: 0.9에서'))
s=s.replace(line,'- 상태: 0.9의 failed/unavailable 보완 결과는 24절, 완전 준비 입력을 갖춘 제3 가상 사례 C의 passed/failed/unavailable 대조는 25절에 있다. C의 실제 조정 취합 각 1회에서 passed만 구현 준비 true였고 나머지는 차단됐다. 최종 구현 프롬프트·실제 서비스 구현은 수행하지 않았다.',1)
line=next(x for x in s.splitlines() if x.startswith('- 13.2·13.5·13.7·13.8의 JSON은'))
s=s.replace(line,line.replace('14–24절','14–25절'),1)
addition='\n이후 제3 가상 사례 C에 상세 명세·실제 합성 시험 파일·실행 계약을 갖추고 검증 보고서만 passed/failed/unavailable로 바꾼 실제 조정 취합을 각 1회 수행했다. 이번 표본에서는 자료 부족 없이 passed의 구현 준비 true와 나머지의 차단을 확인했다. 25절에 결과를 기록했으며, 다음 후보는 완전 준비 사례의 새 독립 검토 전체 실행과 최종 구현 프롬프트 연결이다. 실제 서비스 구현·실시간 모델 연결은 아직 수행하지 않았다.\n\n'
s=s.replace('## 12. 이 문서를 이어서 기록하는 방법',addition+'## 12. 이 문서를 이어서 기록하는 방법',1)
section=(ROOT/'section-25.md').read_text(encoding='utf-8')
s=s.replace('## 변경 이력',section+'\n## 변경 이력',1)
row='| 2026-11-11 | 0.9를 유지한 제3 가상 사례 C에 구현 명세·실제 합성 파일·실행 계약을 제공하고 검증 보고서만 바꾼 조정 취합 각 1회를 25절에 기록했다. | 실제 새 취합 3개 모두 응답 검사 통과. passed는 진행·구현 준비 true·전체 검사 통과, failed/unavailable은 추가 검증·준비 false·전체 검사 실패. 사전 파일 17/17·준비 대조 25/25와 모델 표본을 구분했다. 이전 1,716개·동결 296개·새 출력 3개 보존, 재호출·원본 보정·최종 구현 프롬프트·서비스 구현 없음. |'
old=next(x for x in s.splitlines() if x.startswith('| 2026-11-11 | 0.9 고정 목적'))
s=s.replace(old,old+'\n'+row,1)
assert s.count('## 25. 제3 가상 사례 C: 완전 준비 입력의 검증 상태 대조')==1
MAIN.write_text(s,encoding='utf-8')
print('Updated main document with case C observations; historical sections kept.')
