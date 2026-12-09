"""Append section 43 while preserving the existing historical sections and log."""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def main():
    old = (ROOT / 'reports/main-before.md').read_bytes()
    assert MAIN.read_bytes() == old, 'Main changed since snapshot; inspect before merging'
    ref = read(ROOT / 'reports/audit-final-reference.json')
    audit_path = ROOT / ref['path']
    assert hashlib.sha256(audit_path.read_bytes()).hexdigest() == ref['sha256']
    audit = read(audit_path)
    assert audit['passed'] == ref['audit_passed'] == (not audit['failures'])
    verdict = '저장 결과 감사 통과' if audit['passed'] else '저장 결과 감사 실패 보존'
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    hits = [summary['arms'][a]['hit1_correct'] for a in ('body', 'metadata', 'improved')]
    text = old.decode('utf8')
    start, end = text.index('## 1. 사용자가 제시한 방향과 설계의 상태'), text.index('## 변경 이력')
    prefix, history, changes = text[:start], text[start:end], text[end:]
    progress = ('> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · '
        '② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
        '전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다. '
        f'이번 요청 100/100: AP047 본문 승인 근거 2쌍 보완·AP064 미결정 검사·개발 전환·새 세 검색 각 1회·{verdict}·MD 기록 완료. '
        f'새 평가 첫 정답 본문/기존/개선 {hits[0]}/60·{hits[1]}/60·{hits[2]}/60. '
        '근거 추출·업무 연결·질문 조건의 구분과 남은 한계는43절에 기록했다. 첫 작업 전체의 완료를 뜻하지 않는다.')
    prefix, count = re.subn(r'(?m)^> \*\*전체 진행상황[^\r\n]*', lambda _: progress, prefix, count=1)
    assert count == 1
    prefix = prefix.replace('- 최신 확인:', '- 이전 본문 승인 비교:', 1)
    latest = ('- 최신 확인: AP047의 확정 승인 근거2쌍과 AP064의 미결정 표현을 구분해 보완·검사했다. '
        f'새 평가 각1회 첫 정답은 본문/기존/개선 {hits[0]}/60·{hits[1]}/60·{hits[2]}/60이다. '
        '실제 결과와 미해결 항목은43절 및 [새 실행 기록](ai-review-runs/2026-11-18-04/README.md)에 기록했다.\r\n\r\n')
    section = (ROOT / 'reports/main-section43.md').read_text(encoding='utf8').replace('\r\n', '\n').rstrip() + '\n\n\n'
    if not audit['passed']:
        assert '감사 실패' in section
    changes = changes.rstrip('\r\n') + '\r\n'
    changes += ('| 2026-11-18 | 43절에 AP047 승인 근거2쌍 보완·AP064 미결정 검사·직전 평가 개발 전환·새 세 검색 각1회·실제 검증과 한계·원본 보존을 추가했다. '
                '네 작업0/4 완료와 이번 요청100/100을 구분해 표시했다. |\r\n')
    result = (prefix + latest + history + section.replace('\n', '\r\n') + changes).encode('utf8')
    first, new, log = (s.encode() for s in ('## 1. 사용자가 제시한 방향과 설계의 상태', '## 43. ', '## 변경 이력'))
    assert old[old.index(first):old.index(log)] == result[result.index(first):result.index(new)]
    assert old[old.index(log):].rstrip() in result
    assert b'\n' not in result.replace(b'\r\n', b'') and not result.startswith(b'\xef\xbb\xbf')
    MAIN.write_bytes(result)
    record = {'historical_sections_1_to_42_preserved': True, 'four_workstreams_completed': 0,
        'four_workstreams_total': 4, 'old_sha256': hashlib.sha256(old).hexdigest(),
        'new_sha256': hashlib.sha256(result).hexdigest()}
    with (ROOT / 'reports/main-update-01.json').open('x', encoding='utf8') as stream:
        json.dump(record, stream, indent=2)
    print(record)

if __name__ == '__main__':
    main()
