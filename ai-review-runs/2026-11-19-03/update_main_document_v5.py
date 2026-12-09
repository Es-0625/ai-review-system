"""Append iteration 06 while preserving historical sections 1–44 and log."""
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
    reference = read(ROOT / 'reports/audit-final-reference.json')
    audit_path = ROOT / reference['path']
    assert hashlib.sha256(audit_path.read_bytes()).hexdigest() == reference['sha256']
    audit = read(audit_path)
    assert audit['passed'] == reference['audit_passed'] == (not audit['failures'])
    verdict = '저장 결과 감사 통과' if audit['passed'] else '저장 결과 감사 실패 보존'
    summary = read(ROOT / 'reports/holdout-01/summary.json')
    hits = [summary['arms'][arm]['hit1_correct'] for arm in ('body', 'metadata', 'improved')]
    text = old.decode('utf8')
    start = text.index('## 1. 사용자가 제시한 방향과 설계의 상태')
    end = text.index('## 변경 이력')
    prefix, history, changes = text[:start], text[start:end], text[end:]
    progress = ('> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · '
                '② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                '전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다. '
                f'이번 요청 100/100: AT048 냉수·온수 작업 연결 구분·AT042 서명된 실제 이송 보고 보완·개발 전환·새 세 검색 각 1회·{verdict}·MD 기록 완료. '
                f'새 평가 첫 정답 본문/기존/개선 {hits[0]}/60·{hits[1]}/60·{hits[2]}/60. '
                '냉수 불허 쪽지 회수와 새 평가의 남은 한계는45절에 기록했다. 첫 작업 전체의 완료를 뜻하지 않는다.')
    prefix, count = re.subn(r'(?m)^> \*\*전체 진행상황[^\r\n]*', lambda _: progress, prefix, count=1)
    assert count == 1
    prefix = prefix.replace('- 최신 확인:', '- 이전 작업별 승인 비교:', 1)
    latest = ('- 최신 확인: 냉수 질문에 온수 승인 근거를 연결하는 오류와 인수증에 서명한 실제 이송 보고의 상태 오판을 보완했다. '
              '직전 평가는 개발용으로 보존하고 독립 작성한 새 가상 자료로 세 검색을 각각 한 번 비교했다. '
              '결과와 한계는45절 및 [새 실행 기록](ai-review-runs/2026-11-18-06/README.md)에 기록했다.\r\n\r\n')
    section = (ROOT / 'reports/main-section45.md').read_text(encoding='utf8').replace('\r\n', '\n').rstrip() + '\n\n\n'
    assert section.startswith('## 45. ')
    if not audit['passed']:
        assert '감사 실패' in section
    changes = changes.rstrip('\r\n') + '\r\n'
    changes += ('| 2026-11-18 | 45절에 AT048 냉수·온수 작업 구분과 AT042 서명된 완료 보고 보완, 서명 증빙과 완료 사실의 분리, '
                '직전 평가 개발 전환, 새 세 검색 각1회, 실제 검증·남은 보완점과 원본 보존을 기록했다. '
                '네 작업0/4 완료와 이번 요청100/100을 구분했다. |\r\n')
    result = (prefix + latest + history + section.replace('\n', '\r\n') + changes).encode('utf8')
    first, added, log = (value.encode() for value in ('## 1. 사용자가 제시한 방향과 설계의 상태', '## 45. ', '## 변경 이력'))
    assert old[old.index(first):old.index(log)] == result[result.index(first):result.index(added)]
    assert old[old.index(log):].rstrip() in result
    assert b'\n' not in result.replace(b'\r\n', b'') and not result.startswith(b'\xef\xbb\xbf')
    record_path = ROOT / 'reports/main-update-01.json'
    assert not record_path.exists()
    MAIN.write_bytes(result)
    record = {'historical_sections_1_to_44_preserved': True, 'four_workstreams_completed': 0,
              'four_workstreams_total': 4, 'old_sha256': hashlib.sha256(old).hexdigest(),
              'new_sha256': hashlib.sha256(result).hexdigest()}
    with record_path.open('x', encoding='utf8') as stream:
        json.dump(record, stream, indent=2)
    print(record)


if __name__ == '__main__':
    main()
