"""Preserve a failed delivery check, fix document links, and keep history exact."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
MAIN = ROOT.parent.parent / 'ai-review-system-design.md'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    failure = ROOT / 'reports/delivery-verification-failure-01.json'
    assert failure.is_file()
    frozen = json.loads((ROOT / 'holdout-manifest.json').read_text(encoding='utf8'))
    assert not (ROOT / 'holdout/authoring/qa-adjudication.md').exists()
    assert (ROOT / 'holdout/authoring/qa-adjudication.json').is_file()
    note = ('최초 최종 전달 검사는 주석 조정 기록을 존재하지 않는 MD 파일로 연결한 두 곳 때문에 실패했다. '
            '실제 보존된 JSON으로 링크를 정정하고 실패 기록을 남겼다. 문서 수치와 전달 검사는 새 번호로 다시 수행했으며 '
            '보호된 검색 구현·입력·정답·원응답은 변경하지 않았고 검색을 재실행하지 않았다. '
            f'[최초 전달 실패]({(ROOT / "reports/delivery-verification-failure-01.json").as_posix()})')
    edits = []
    for name in ('README.md', 'POST-RUN-AUDIT.md', 'reports/main-section45.md'):
        path = ROOT / name
        before = path.read_bytes()
        text = before.decode('utf8')
        text = text.replace('holdout/authoring/qa-adjudication.md', 'holdout/authoring/qa-adjudication.json')
        text = text.replace('reports/delivery-verification-01.json', 'reports/delivery-verification-02.json')
        text = text.replace('reports/report-numbers-check-01.json', 'reports/report-numbers-check-02.json')
        text = text.rstrip() + '\n\n' + note + '\n'
        after = text.encode('utf8')
        path.write_bytes(after)
        edits.append({'path': name, 'before_sha256': sha(before), 'after_sha256': sha(after)})
    before = MAIN.read_bytes()
    text = before.decode('utf8')
    begin, end = text.index('## 45. '), text.index('## 변경 이력')
    fragment = (ROOT / 'reports/main-section45.md').read_text(encoding='utf8').rstrip() + '\n\n\n'
    after = (text[:begin] + fragment.replace('\n', '\r\n') + text[end:]).encode('utf8')
    original = (ROOT / 'reports/main-before.md').read_bytes()
    first, section, log = [s.encode() for s in ('## 1. 사용자가 제시한 방향과 설계의 상태', '## 45. ', '## 변경 이력')]
    assert original[original.index(first):original.index(log)] == after[after.index(first):after.index(section)]
    assert original[original.index(log):].rstrip() in after
    assert b'\n' not in after.replace(b'\r\n', b'')
    MAIN.write_bytes(after)
    edits.append({'path': '../../ai-review-system-design.md', 'before_sha256': sha(before), 'after_sha256': sha(after)})
    # Keep original successful numeric-check code/result unchanged. The second
    # document check differs only in its exclusive output path.
    old_script = (ROOT / 'verify_report_numbers.py').read_bytes()
    assert old_script.count(b'report-numbers-check-01.json') == 1
    new_script = old_script.replace(b'report-numbers-check-01.json', b'report-numbers-check-02.json')
    with (ROOT / 'verify_report_numbers_final.py').open('xb') as stream:
        stream.write(new_script)
    assert all(sha((ROOT / row['path']).read_bytes()) == row['sha256'] for row in frozen['files'])
    record = {'corrected_at_utc': datetime.now(timezone.utc).isoformat(),
              'original_failure_path': str(failure.relative_to(ROOT).as_posix()),
              'original_failure_sha256': sha(failure.read_bytes()), 'document_edits': edits,
              'original_numeric_checker_sha256': sha(old_script),
              'new_numeric_checker_sha256': sha(new_script),
              'new_numeric_checker_change': 'Exclusive output suffix only: 01 to 02',
              'historical_sections_1_to_44_preserved': True, 'original_changelog_preserved': True,
              'input_manifest_unchanged': True, 'search_calls': 0, 'service_calls': 0}
    with (ROOT / 'reports/document-link-correction-01.json').open('x', encoding='utf8') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
    print({'corrected_documents': len(edits), 'original_failure_preserved': True, 'search_calls': 0})


if __name__ == '__main__':
    main()
