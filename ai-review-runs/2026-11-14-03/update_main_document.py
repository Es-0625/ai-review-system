"""Append section 39, preserving sections 1–38 and previous change entries."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parent
MAIN=ROOT.parent.parent/'ai-review-system-design.md'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    old=(ROOT/'reports/main-before.md').read_bytes()
    assert MAIN.read_bytes()==old,'Main changed after snapshot; merge must be reviewed'
    ref=read(ROOT/'reports/audit-final-reference.json');path=ROOT/ref['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==ref['sha256']
    audit=read(path)
    assert audit['passed']==ref['audit_passed'] and len(audit['failures'])==ref['audit_failure_count']
    assert audit['passed']==(not audit['failures'])
    audit_label='독립 감사 통과' if audit['passed'] else f"독립 감사 실패 {len(audit['failures'])}건 보존"
    s=read(ROOT/'reports/holdout-01/summary.json');h1=[s['arms'][a]['hit1_correct'] for a in ('body','metadata','improved')]
    h3=[s['arms'][a]['hit3_correct'] for a in ('body','metadata','improved')]
    text=old.decode('utf8');start=text.index('## 1. 사용자가 제시한 방향과 설계의 상태');end=text.index('## 변경 이력')
    prefix=text[:start];history=text[start:end];changes=text[end:]
    progress=('> **전체 진행상황: 100/100 · 이번 요청 완료 · 2026-11-14.** 이 수치는 이번 보완·평가·기록 단계의 완료이며 서비스 완성도가 아니다. 검토 설계·P1-R 구현 완료 → 검색 품질 검증 진행 → 실제 사용자 검증·운영 준비 미완료. '
              f'시행 대상 오인·명확한 승인·완료 사실 판정 보완, 개발 전환·새 세 검색 각 1회·{audit_label}·MD 기록을 마쳤다. 새 평가 첫 정답은 본문 {h1[0]}/60·기존 {h1[1]}/60·개선 {h1[2]}/60이며 의미 정확성과 한계는 39절에 기록했다.')
    prefix,n=re.subn(r'(?m)^> \*\*전체 진행상황[^\r\n]*',lambda m:progress,prefix,count=1);assert n==1
    prefix=prefix.replace('- 마지막 갱신: 2026-11-13 (Asia/Seoul)','- 마지막 갱신: 2026-11-14 (Asia/Seoul)',1)
    prefix=prefix.replace('- 최신 확인: 감사 도구의','- 이전 감사·근거 비교: 감사 도구의',1)
    latest=(f'- 최신 확인: 시행을 실제 업무명으로 오인하는 경로와 명확한 승인·완료 사실을 불확실로 판단하는 경로를 보완하고 직전 평가를 개발용으로 전환했다. 새 평가 세 방식 각 1회에서 첫 정답은 본문/기존/개선 {h1[0]}/60·{h1[1]}/60·{h1[2]}/60, 상위 3개는 {h3[0]}/60·{h3[1]}/60·{h3[2]}/60이다. 실제 대상·상태·범위·조건 정확성, 감사·검증과 남은 보완점은 39절과 [새 실행 기록](ai-review-runs/2026-11-14-03/README.md)에 남겼다.\r\n\r\n')
    section=(ROOT/'reports/main-section39.md').read_text(encoding='utf8').replace('\r\n','\n').rstrip()+'\n\n\n'
    if not audit['passed']:assert '감사 실패' in section,'The original failed verdict must be explicit in the main document'
    section=section.replace('\n','\r\n')
    changes=changes.rstrip('\r\n')+'\r\n'
    changes+=f'| 2026-11-14 | 39절에 시행 대상 오인·명확한 승인·완료 사실 판정 보완, 개발 전환, 새 세 검색 각 1회({h1[0]}/60·{h1[1]}/60·{h1[2]}/60), 검증·한계·원본 보존을 추가하고 이번 요청의 100/100 진행 표시를 갱신했다. |\r\n'
    result=(prefix+latest+history+section+changes).encode('utf8')
    assert b'\n' not in result.replace(b'\r\n',b'') and not result.startswith(b'\xef\xbb\xbf')
    a='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();b='## 39. '.encode();c='## 변경 이력'.encode()
    assert old[old.index(a):old.index(c)]==result[result.index(a):result.index(b)]
    MAIN.write_bytes(result)
    record={'historical_sections_1_to_38_preserved':True,'old_sha256':hashlib.sha256(old).hexdigest(),'new_sha256':hashlib.sha256(result).hexdigest()}
    with (ROOT/'reports/main-update-01.json').open('x',encoding='utf8') as f:json.dump(record,f,indent=2)
    print(record)
if __name__=='__main__':main()
