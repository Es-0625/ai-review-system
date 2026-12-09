from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md'
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8-sig')
assert MAIN.read_text(encoding='utf-8-sig')==before,'Inspect concurrent main-document changes before updating'
obs=json.loads((ROOT/'comparison-validation.json').read_text(encoding='utf-8'))['observations'];ready=str(obs['ready_for_implementation_prompt']).lower()
section=(ROOT/'section-27.md').read_text(encoding='utf-8').strip()
assert section.startswith('## 27. 사례 C v3: S12 보완 후 개정 0.9 전체 재실행')
new=[]
for line in before.splitlines(keepends=True):
    if line.startswith('- 최신 확인:'):
        new.append(line.replace('- 최신 확인:','- C v2 전체 확인:',1))
        new.append(f'- 최신 확인: S12의 상태·버전·기록 응답·작업 순서를 보완한 사례 C v3를 0.9로 새 분류·여섯 독립 검토·취합 각 1회 전체 실행했다. 최종 판단은 {obs["decision"]}, 구현 준비는 {ready}다. 보완 범위·실제 결과·자동 검사와 의미상 한계는 27절에 기록했다.\n')
    elif line.startswith('- 상태: 0.9의'):
        new.append(f'- 상태: 0.9의 failed/unavailable 보완은 24절, C의 검증 상태 대조는 25절, C v2 전체 실행과 준비 false는 26절, S12를 보완한 C v3 전체 실행은 27절에 있다. 최신 실제 판단은 {obs["decision"]}·구현 준비 {ready}다. 공통 규약 0.9를 유지하고 사례 자료와 관측의 변화를 구분했다. 최종 구현 프롬프트·서비스 구현은 수행하지 않았다.\n')
    elif line.startswith('- 13.2·13.5·13.7·13.8의 JSON은'):new.append(line.replace('14–26절','14–27절'))
    else:new.append(line)
text=''.join(new)
progress=f'이후 사용자 요청에 따라 S12의 초기 v1 완료·사용자 편집·지연 중복 완료 재전달을 구체화한 사례 C v3를 만들고 개정 0.9 전체 과정을 새로 1회 실행했다. 최신 관측은 {obs["decision"]}·구현 준비 {ready}다. 앞선 원본과 모든 사후 차이를 보존했으며 보완의 실제 범위·검사·남은 문제는 27절과 [S12 보완 전체 실행](ai-review-runs/2026-11-11-05/README.md)에 있다. 과거 단계의 다음 작업 목록은 당시 기록이며 최신 상태는 이 결과를 기준으로 읽는다.\n\n'
assert text.count('## 12. 이 문서를 이어서 기록하는 방법')==1
text=text.replace('## 12. 이 문서를 이어서 기록하는 방법',progress+'## 12. 이 문서를 이어서 기록하는 방법',1)
assert text.count('## 변경 이력')==1;text=text.replace('## 변경 이력',section+'\n\n\n## 변경 이력',1)
row=(ROOT/'changelog-row.md').read_text(encoding='utf-8').strip();assert row.startswith('| 2026-11-11 |') and row.endswith('|')
index=text.index('\n[source-code-review]:');text=text[:index].rstrip()+'\n'+row+'\n\n'+text[index:].lstrip('\n')
MAIN.write_text(text,encoding='utf-8');print(json.dumps({'section':27,'decision':obs['decision'],'implementation_ready':obs['ready_for_implementation_prompt']},ensure_ascii=False))
