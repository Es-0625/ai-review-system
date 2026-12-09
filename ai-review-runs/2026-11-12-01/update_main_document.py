"""Append this experiment to the unchanged snapshotted main Markdown."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent/'ai-review-system-design.md'
old=(ROOT/'reports/main-before.md').read_bytes()
assert MAIN.read_bytes()==old,'Main document changed since snapshot; inspect before merging'
text=old.decode('utf8')
assert '\n' not in text.replace('\r\n','')
title,rest=text.split('\r\n',1)
progress=('\r\n> **전체 진행상황 · 2026-11-12:** 검토 설계·0.9 실험·C v4 인계·P1-R 구현 완료 → 검색 품질 검증 진행 → 실제 사용자 검증·운영 준비 미완료. 이번 작업은 질문·배경/근거 검사 보완과 새 자료 각1회 비교를 마쳤고, 독립 감사·최종 기록 확인 중이다. 새 평가 첫 정답은 본문39/60·기존41/60·개선40/60이다.\r\n')
text=title+'\r\n'+progress+rest
text=text.replace('- 마지막 갱신: 2026-11-11 (Asia/Seoul)','- 마지막 갱신: 2026-11-12 (Asia/Seoul)',1)
text=text.replace('- 최신 확인: 승인 확인/상태 조건 구분','- 이전 승인·대상 비교: 승인 확인/상태 조건 구분',1)
latest=('- 최신 확인: 실제 질문과 배경을 구분하고 정답 문서 내부의 다른 업무 근거를 검사하도록 보완했다. 새 평가 각1회에서 첫 정답은 본문/기존/개선39/60·41/60·40/60, 상위3개는53/60·52/60·54/60이었다. 배경 대상 오인3개와 승인/완료 속성 혼동, 근거 미사용·미주석의 한계가 남았다. 결과·검증·보존은33절과 [새 실행 기록](ai-review-runs/2026-11-12-01/README.md)에 기록했다.\r\n\r\n')
text=text.replace('## 1. 사용자가 제시한 방향과 설계의 상태',latest+'## 1. 사용자가 제시한 방향과 설계의 상태',1)
section=(ROOT/'reports/main-section33.md').read_text(encoding='utf8').replace('\r\n','\n').replace('\n','\r\n')
assert '## 33. ' not in text
text=text.replace('## 변경 이력',section+'## 변경 이력',1)
if not text.endswith('\r\n'):text+='\r\n'
text+='| 2026-11-12 | 33절에 질문·배경 분리와 정답 내부 근거 대상 검사, 09 평가의 개발 전환, 새 세 검색 각1회 비교(39/60·41/60·40/60), 근거/속성 한계·검사·보존을 추가하고 맨 위 전체 진행상황을 표시했다. |\r\n'
new=text.encode('utf8')
assert not new.startswith(b'\xef\xbb\xbf')
start='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();hist='## 변경 이력'.encode();boundary='## 33. '.encode()
assert old[old.index(start):old.index(hist)]==new[new.index(start):new.index(boundary)]
MAIN.write_bytes(new)
record={'old_sha256':hashlib.sha256(old).hexdigest(),'new_sha256':hashlib.sha256(new).hexdigest(),
        'historical_sections_1_to_32_preserved':True,'phase':'results added; audit/final verification pending'}
with (ROOT/'reports/main-update-01.json').open('x',encoding='utf8') as f:json.dump(record,f,ensure_ascii=False,indent=2)
print(record)
