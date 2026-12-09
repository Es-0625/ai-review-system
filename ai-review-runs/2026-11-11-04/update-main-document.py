"""Append the observed run report, preserving historical sections verbatim."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig')
assert MAIN.read_text(encoding='utf-8-sig')==before,'Main document changed after snapshot; inspect before updating'
result=json.loads((ROOT/'comparison-validation.json').read_text(encoding='utf-8'))
obs=result['observations'];ready=str(obs['ready_for_implementation_prompt']).lower()
section=(ROOT/'section-26.md').read_text(encoding='utf-8').strip()
assert section.startswith('## 26. 사례 C 개정 0.9: 새 분류·여섯 독립 검토·취합 전체 실행')
assert '확정 예정' not in section and '기록한다. 계획·여섯 검토의 자동 검사' not in section
lines=before.splitlines(keepends=True)
new=[]
for line in lines:
    if line.startswith('- 최신 확인:'):
        new.append(line.replace('- 최신 확인:','- C 첫 대조:',1))
        new.append(f'- 최신 확인: 사례 C를 0.9의 새 조정 배정 1회·독립 검토 6회·취합 1회로 전체 실행했다. 최종 판단은 {obs["decision"]}, 구현 준비는 {ready}다. 실제 검사와 의미 검토, C5의 명세·시험 연결 지적, 기존 원본 보존과 남은 작업은 26절에 기록했다.\n')
    elif line.startswith('- 상태: 0.9의'):
        new.append(f'- 상태: 0.9의 failed/unavailable 보완 결과는 24절, 제3 가상 사례 C의 검증 상태 대조는 25절, 같은 C의 새 분류·여섯 독립 검토·취합 전체 실행은 26절에 있다. 새 전체 실행의 최종 판단은 {obs["decision"]}, 구현 준비는 {ready}이며, 자동 검사와 의미상 보완 사항을 구분했다. 최종 구현 프롬프트·실제 서비스 구현은 수행하지 않았다.\n')
    elif line.startswith('- 13.2·13.5·13.7·13.8의 JSON은'):
        new.append(line.replace('14–25절','14–26절'))
    else:new.append(line)
text=''.join(new)
progress=f'이번에는 같은 사례 C의 새 대상 분류·여섯 독립 검토·취합을 실제 에이전트로 각 1회 실행했다. 앞선 “새 독립 검토 전체 실행” 항목을 수행했고, 최종 관측은 {obs["decision"]}·구현 준비 {ready}다. C5가 새로 드러낸 명세와 시험 요청의 연결 문제, 자동 검사와 의미상 준비의 차이 및 후속 입력 정리는 26절과 [사례 C 전체 실행 기록](ai-review-runs/2026-11-11-04/README.md)에 있다. 과거 시점의 미완료 기록은 보존하며 최신 진행 상태는 이 문단과 26절을 기준으로 읽는다. 최종 구현 프롬프트 작성·서비스 구현은 이번에 실행하지 않았다.\n\n'
assert text.count('## 12. 이 문서를 이어서 기록하는 방법')==1
text=text.replace('## 12. 이 문서를 이어서 기록하는 방법',progress+'## 12. 이 문서를 이어서 기록하는 방법',1)
assert text.count('## 변경 이력')==1
text=text.replace('## 변경 이력',section+'\n\n\n## 변경 이력',1)
row=(ROOT/'changelog-row.md').read_text(encoding='utf-8').strip()
assert row.startswith('| 2026-11-11 |') and row.endswith('|')
needle='\n[source-code-review]:'
assert text.count(needle)==1
index=text.index(needle)
text=text[:index].rstrip()+'\n'+row+'\n\n'+text[index:].lstrip('\n')
MAIN.write_text(text,encoding='utf-8')
print(json.dumps({'updated':str(MAIN),'section':26,'decision':obs['decision'],'implementation_ready':obs['ready_for_implementation_prompt']},ensure_ascii=False))
