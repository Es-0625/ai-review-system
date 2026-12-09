"""Append the final report while preserving historical sections byte-for-byte."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    old=(ROOT/'reports/main-before.md').read_bytes()
    assert MAIN.read_bytes()==old,'Main document changed since snapshot; inspect and merge first'
    audit_ref=read(ROOT/'reports/audit-final-reference.json')
    audit_path=ROOT/audit_ref['path']
    assert hashlib.sha256(audit_path.read_bytes()).hexdigest()==audit_ref['sha256']
    audit=read(audit_path);assert audit['passed'] and not audit['failures']
    trial=read(ROOT/'reports/holdout-01/summary.json')
    h1=[trial['arms'][a]['hit1_correct'] for a in ('body','metadata','improved')]
    h3=[trial['arms'][a]['hit3_correct'] for a in ('body','metadata','improved')]
    text=old.decode('utf8');start=text.index('## 1. 사용자가 제시한 방향과 설계의 상태');end=text.index('## 변경 이력')
    prefix=text[:start];history=text[start:end];changes=text[end:]
    prefix=prefix.replace('- 마지막 갱신: 2026-11-12 (Asia/Seoul)', '- 마지막 갱신: 2026-11-13 (Asia/Seoul)', 1)
    progress=('> **전체 진행상황 · 2026-11-13:** 검토 설계·0.9 실험·C v4 인계·P1-R 구현 완료 → 검색 품질 검증 진행 → 실제 사용자 검증·운영 준비 미완료. '
              f'이번 인용 상태·전체/부분 조건 분리, 새 평가 각1회, 독립 감사와 MD 기록 완료. 새 평가 첫 정답은 본문{h1[0]}/60·기존{h1[1]}/60·개선{h1[2]}/60이며 한계는35절에 기록했다.')
    prefix,n=re.subn(r'(?m)^> \*\*전체 진행상황[^\r\n]*',progress,prefix,count=1);assert n==1
    prefix=prefix.replace('- 최신 확인: 배경 업무를 질문 대상으로 오인하는 경로와','- 이전 배경·부정 범위 비교: 배경 업무를 질문 대상으로 오인하는 경로와',1)
    latest=(f'- 최신 확인: 인용 자체의 상태·수행 범위와 질문의 전체/부분 조건 충족 여부를 분리하고 별도 검사를 추가했다. 직전 평가를 개발로 전환했으며 새 평가 첫 정답은 본문/기존/개선 {h1[0]}/60·{h1[1]}/60·{h1[2]}/60, 상위3개는 {h3[0]}/60·{h3[1]}/60·{h3[2]}/60이다. 실제 효과·의미 한계·보존은35절과 [새 실행 기록](ai-review-runs/2026-11-13-01/README.md)에 남겼다.\r\n\r\n')
    section=(ROOT/'reports/main-section35.md').read_text(encoding='utf8').replace('\r\n','\n').rstrip()+'\n\n\n'
    section=section.replace('\n','\r\n')
    changes=changes.rstrip('\r\n')+'\r\n'
    changes+=f'| 2026-11-13 | 35절에 인용 상태·전체/부분 조건 분리, 범위·조건 검사, 직전 평가의 개발 전환, 새 세 검색 각1회({h1[0]}/60·{h1[1]}/60·{h1[2]}/60), 검증·한계·원본 보존을 추가하고 맨 위 진행상황을 갱신했다. |\r\n'
    result=(prefix+latest+history+section+changes).encode('utf8')
    assert b'\n' not in result.replace(b'\r\n',b'') and not result.startswith(b'\xef\xbb\xbf')
    a='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();b='## 35. '.encode();c='## 변경 이력'.encode()
    assert old[old.index(a):old.index(c)]==result[result.index(a):result.index(b)]
    MAIN.write_bytes(result)
    record={'historical_sections_1_to_34_preserved':True,'old_sha256':hashlib.sha256(old).hexdigest(),'new_sha256':hashlib.sha256(result).hexdigest()}
    with (ROOT/'reports/main-update-01.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2)
    print(record)
if __name__=='__main__':main()
