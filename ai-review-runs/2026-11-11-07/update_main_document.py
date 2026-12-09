"""Append the new experiment while preserving all previous numbered sections."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'


def main():
    original = (ROOT / 'reports/main-before.md').read_bytes()
    assert MAIN.read_bytes() == original, 'Main changed since the snapshot; inspect before updating.'
    text = original.decode('utf8').replace('\r\n', '\n')
    assert text.count('- 최신 확인:') == 1 and '## 30. ' not in text
    text = text.replace('- 최신 확인:', '- P1-R 구현 확인:', 1)
    marker = '\n## 1. 사용자가 제시한 방향과 설계의 상태\n'
    latest = ('- 최신 확인: 유사 문서·모호한 질의의 새 합성 자료 36개 PDF/60개 질의를 동결하고 P1-R 본문 검색과 메타데이터 포함 검색을 각각 1회 비교했다. '
              'Hit@1은 34/48→33/48, Hit@3은 43/48→45/48이며 전반적 우위는 확인되지 않았다. 개선·악화·무정답 처리 한계와 보존·검사 결과는 30절에 기록했다.\n')
    assert text.count(marker) == 1
    text = text.replace(marker, '\n' + latest + marker, 1)
    section = (ROOT / 'reports/main-section-30.md').read_text(encoding='utf8')
    assert text.count('## 변경 이력\n') == 1
    text = text.replace('## 변경 이력\n', section.rstrip() + '\n\n\n## 변경 이력\n', 1)
    changelog = ('| 2026-11-11 | 유사 문서·모호한 질의의 새 합성 자료를 동결하고 P1-R 본문/메타데이터 포함 검색의 단발 비교를 30절에 기록했다. '
                 '| 36개 PDF·60개 질의, 실제 요청 264개. 정답 있음 48개 Hit@1 34→33·Hit@3 43→45, 개선 4·악화 5·동일 39, 무정답 오탐 양쪽 12/12. '
                 '새 도구 시험 8/8과 실제 효용을 구분하고 기존 4,456개·동결 73개·최초 실행 85개 보존. 서비스 소스·정답·질의 사후 수정과 검색 개선·실시간 AI·실사용 검증 없음. |\n')
    boundary = '\n[source-code-review]:'
    assert text.count(boundary) == 1
    text = text.replace(boundary, changelog + boundary, 1)
    # Keep the existing CRLF encoding style and preserve numbered history exactly.
    with MAIN.open('w', encoding='utf8', newline='\r\n') as stream:
        stream.write(text)
    print('Appended section 30, latest status and one changelog row; snapshot retained.')


if __name__ == '__main__':
    main()
