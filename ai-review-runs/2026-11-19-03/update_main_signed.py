"""Append section 46 while preserving the historical body and changelog bytes."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    before = (ROOT / 'reports/main-before.md').read_bytes()
    assert MAIN.read_bytes() == before, 'Main changed since the preserved snapshot'
    summary = json.loads((ROOT / 'reports/holdout-01/summary.json').read_text(encoding='utf8'))
    audit = json.loads((ROOT / 'reports/post-run-audit-01.json').read_text(encoding='utf8'))
    section = (ROOT / 'reports/main-section46.md').read_text(encoding='utf8')
    assert section.startswith('## 46. ') and '## 변경 이력' not in section
    text = before.decode('utf8').replace('\r\n', '\n')
    assert '## 46. ' not in text
    head, history = text.split('## 1. 사용자가 제시한 방향과 설계의 상태', 1)
    body, changelog = history.split('## 변경 이력', 1)
    first = '·'.join(f"{summary['arms'][arm]['hit1_correct']}/{summary['answerable_total']}"
                     for arm in ('body', 'metadata', 'improved'))
    audit_label = '통과' if audit['passed'] else '실패'
    progress = ('> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · '
                '② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                '전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다. 이번 요청 100/100: '
                'AV013 서명된 전량 설치 기록·AV049 결재 주체와 대상 분리 보완, 개발 전환, '
                f'새 세 검색 각 1회, 저장 결과 감사 {audit_label}, MD 기록 완료. '
                f'새 평가 첫 정답 본문/기존/개선 {first}. 남은 한계는46절에 기록했다. '
                '첫 작업 전체의 완료를 뜻하지 않는다.')
    lines = head.splitlines()
    assert lines[2].startswith('> **전체 진행상황')
    lines[2] = progress
    head = '\n'.join(lines).rstrip() + '\n\n'
    head = head.replace('- 최신 확인: 냉수 질문', '- 이전 냉수·서명 비교: 냉수 질문', 1)
    head += ('- 최신 확인: 서명된 전량 설치 기록의 상태와 결재 주체·대상의 경계를 보완했다. '
             '직전 평가를 개발용으로 전환하고 별도 작성한 새 가상 자료로 세 검색을 각각 한 번 비교했다. '
             '실제 결과와 남은 보완점은46절 및 '
             '[새 실행 기록](ai-review-runs/2026-11-18-07/README.md)에 기록했다.\n\n')
    added = section.rstrip() + '\n\n'
    updated = (head + '## 1. 사용자가 제시한 방향과 설계의 상태' + body + added
               + '## 변경 이력' + changelog.rstrip() + '\n'
               + '- 2026-11-18: AV013 서명된 전량 설치·AV049 결재 근거 연결 보완, '
                 '07 개발 전환·새 가상 세 검색 각1회·검증과 보존·남은 보완점을46절에 추가.\n')
    payload = updated.replace('\n', '\r\n').encode('utf8')
    start = '## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
    end = '## 변경 이력'.encode()
    assert before[before.index(start):before.index(end)] == payload[payload.index(start):payload.index(b'## 46. ')]
    assert before[before.index(end):].rstrip() in payload
    report = ROOT / 'reports/main-update-46.json'
    assert not report.exists()
    MAIN.write_bytes(payload)
    report.write_text(json.dumps({'updated_at_utc': datetime.now(timezone.utc).isoformat(),
        'before_sha256': sha(before), 'after_sha256': sha(payload), 'history_1_to_45_exact': True,
        'old_changelog_preserved': True, 'search_calls': 0, 'service_calls': 0}, indent=2), encoding='utf8')
    print({'written': str(MAIN), 'history_1_to_45_exact': True})


if __name__ == '__main__':
    main()
