"""Append section 42 while preserving sections 1–41 and the old change log."""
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
    assert MAIN.read_bytes() == old, 'Main changed after snapshot; merge must be reviewed'
    reference = read(ROOT / 'reports/audit-final-reference.json')
    audit_path = ROOT / reference['path']
    assert hashlib.sha256(audit_path.read_bytes()).hexdigest() == reference['sha256']
    audit = read(audit_path)
    assert audit['passed'] == reference['audit_passed'] == (not audit['failures'])
    assert len(audit['failures']) == reference['audit_failure_count']
    verdict = '독립 감사 통과' if audit['passed'] else f"독립 감사 실패 {len(audit['failures'])}건 보존"
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    counts = [summary['arms'][arm]['hit1_correct'] for arm in ('body', 'metadata', 'improved')]
    text = old.decode('utf8')
    start = text.index('## 1. 사용자가 제시한 방향과 설계의 상태')
    end = text.index('## 변경 이력')
    prefix, history, changes = text[:start], text[start:end], text[end:]
    progress = (
        '> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · ② 검토 체계 범용성 검증, '
        '③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** 전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다. '
        f'이번 요청 100/100: 본문 승인 근거 12쌍 보완·개발 전환·새 세 검색 각 1회·{verdict}·MD 기록 완료. '
        f'새 평가 첫 정답 본문/기존/개선 {counts[0]}/60·{counts[1]}/60·{counts[2]}/60. '
        '12쌍의 추출·업무 연결 구분과 남은 한계는 42절에 기록했다. 첫 작업 전체의 완료를 뜻하지 않는다.'
    )
    prefix, replacements = re.subn(r'(?m)^> \*\*전체 진행상황[^\r\n]*', lambda _: progress, prefix, count=1)
    assert replacements == 1
    prefix = prefix.replace('- 최신 확인: 허가·결재·취소 질문의', '- 이전 허가 질문 비교: 허가·결재·취소 질문의', 1)
    latest = (
        f'- 최신 확인: 질문 해석이 맞았지만 누락된 본문 승인 근거 12쌍을 개발 대상으로 보완했다. '
        f'새 평가 세 방식 각 1회에서 첫 정답은 본문/기존/개선 {counts[0]}/60·{counts[1]}/60·{counts[2]}/60이다. '
        '본문 추출과 업무·상태·조건 정확성을 구분한 실제 결과, 네 작업의 진행 상태와 남은 보완점은 '
        '42절과 [새 실행 기록](ai-review-runs/2026-11-18-03/README.md)에 남겼다.\r\n\r\n'
    )
    section = (ROOT / 'reports/main-section42.md').read_text(encoding='utf8').replace('\r\n', '\n').rstrip() + '\n\n\n'
    if not audit['passed']:
        assert '감사 실패' in section
    section = section.replace('\n', '\r\n')
    changes = changes.rstrip('\r\n') + '\r\n'
    changes += (
        '| 2026-11-18 | 42절에 본문 승인 근거 12쌍 보완·직전 평가 개발 전환·새 세 검색 각 1회·검증과 한계·원본 보존을 추가했다. '
        '상단에 네 작업 0/4 완료와 이번 요청 100/100을 구분해 표시했다. |\r\n'
    )
    result = (prefix + latest + history + section + changes).encode('utf8')
    a, b, c = (value.encode() for value in ('## 1. 사용자가 제시한 방향과 설계의 상태', '## 42. ', '## 변경 이력'))
    assert old[old.index(a):old.index(c)] == result[result.index(a):result.index(b)]
    assert old[old.index(c):].rstrip() in result
    assert b'\n' not in result.replace(b'\r\n', b'') and not result.startswith(b'\xef\xbb\xbf')
    MAIN.write_bytes(result)
    record = {'historical_sections_1_to_41_preserved': True, 'four_workstreams_completed': 0,
              'four_workstreams_total': 4, 'old_sha256': hashlib.sha256(old).hexdigest(),
              'new_sha256': hashlib.sha256(result).hexdigest()}
    with (ROOT / 'reports/main-update-01.json').open('x', encoding='utf8') as stream:
        json.dump(record, stream, indent=2)
    print(record)

if __name__ == '__main__':
    main()
