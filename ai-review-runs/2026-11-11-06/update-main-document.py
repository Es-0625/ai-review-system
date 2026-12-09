from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'
before = (ROOT / 'main-document-before.txt').read_text(encoding='utf-8-sig')
assert MAIN.read_text(encoding='utf-8-sig') == before, 'Review concurrent main-document edits before updating'
section = (ROOT / 'section-28.md').read_text(encoding='utf-8').strip()
assert section.startswith('## 28. 사례 C v4:')
lines = []
counts = {'latest': 0, 'status': 0, 'example_note': 0}
for line in before.splitlines(keepends=True):
    if line.startswith('- 최신 확인:'):
        counts['latest'] += 1
        lines.append(line.replace('- 최신 확인:', '- C v3 전체 확인:', 1))
        lines.append('- 최신 확인: S05/S06 요청 연결·취소/만료 정책·독립 자료를 보완한 C v4 묶음과 최종 구현 프롬프트를 완성했다. 새 venv의 오프라인 독립 검사와 원본 보존 결과는 28절에 있다. C v3의 준비 true는 이전 판단으로 유지하며 C v4 새 모델 판정·서비스 구현은 수행하지 않았다.\n')
    elif line.startswith('- 상태: 0.9의'):
        counts['status'] += 1
        lines.append('- 상태: 0.9의 failed/unavailable 보완은 24절, C 검증 상태 대조는 25절, C v2 전체 false는 26절, S12 보완 C v3 전체 true는 27절에 있다. C v4의 남은 요청/정책·독립 자료 보완과 최종 구현 프롬프트는 28절에 있다. 0.9 공통 규약은 유지하며 새 C v4 모델 전체 판정·실제 서비스 구현은 수행하지 않았다.\n')
    elif line.startswith('- 13.2·13.5·13.7·13.8의 JSON은'):
        counts['example_note'] += 1
        lines.append(line.replace('14–27절', '14–28절'))
    else:
        lines.append(line)
assert counts == {'latest': 1, 'status': 1, 'example_note': 1}
text = ''.join(lines)
progress = '사용자의 후속 요청에 따라 남은 S05/S06 요청·취소 정책을 C v4에 명시하고, 독립 자료 묶음을 새 가상 환경에서 검사한 뒤 [최종 구현 프롬프트](ai-review-runs/2026-11-11-06/bundle/implementation-prompt.md)를 작성했다. 실제 자료 검사·원본 보존·새 판단과 구현의 미실행 범위는 28절에 기록했다. 이제 준비 단계의 다음 산출물인 구현 프롬프트가 있으며, 서비스 구현은 후속 단계다.\n\n'
text = text.replace('## 12. 이 문서를 이어서 기록하는 방법', progress + '## 12. 이 문서를 이어서 기록하는 방법', 1)
text = text.replace('## 변경 이력', section + '\n\n\n## 변경 이력', 1)
row = '| 2026-11-11 | 사례 C v4에 S05/S06 정형 요청·취소/보관/복원 정책과 상세 벡터를 연결하고 독립 자료 묶음·최종 구현 프롬프트를 28절에 기록했다. | 개발 회귀 19/19, 이동 묶음 자료 17/17·계약 29/29·S12 32/32. 새 venv 오프라인 설치/정상 검사, 외부 읽기 거부, 손상·누락·외부 경로 3/3 거부 확인. 이전 2,539개·실제 검토 사본 보존, 179개 입력과 원장을 ZIP으로 제공. C v4 새 모델 전체 실행·서비스 구현 없음. |'
index = text.index('\n[source-code-review]:')
text = text[:index].rstrip() + '\n' + row + '\n\n' + text[index:].lstrip('\n')
MAIN.write_text(text, encoding='utf-8')
print(json.dumps({'section': 28, 'implementation_prompt_written': True, 'service_implemented': False, 'new_agent_runs': 0}))
