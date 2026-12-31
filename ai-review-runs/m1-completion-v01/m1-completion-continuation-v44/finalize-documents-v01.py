"""Keep the reviewed draft exact and publish a separate final report/closure."""
from pathlib import Path
import hashlib
import json

C = Path(__file__).resolve().parent


def pin(path):
    raw = path.read_bytes()
    return dict(record_ref=str(path), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def put(path, text):
    with path.open('x', encoding='utf-8', newline='\n') as out:
        out.write(text)


report = C / 'RESULT-v01.md'
current = report.read_text(encoding='utf-8')
paragraphs = [
    '독립 명세 검토와 순차 품질 검토는 모두 Critical·Important·Minor 지적 0개로 통과했다. 부모 작업자도 저장된 원시 결과·소스·제어 복원·원본 보존을 직접 대조했다. 따라서 이번 **권한 연결 보완과 제한된 로컬 검증은 완료**로 기록한다. 전체 실사용 준비와 M1 완료는 별도다.\n\n',
    '검토자의 경로·표시 도구 오류는 품질 검토의 별도 감사 기록으로 남겼다. 부모의 완료 기록 작성기도 두 검토 보고서의 필드명 차이로 한 번 실패했고, 첫 수정 명령은 셸 인용 문제로 실행되지 않았다. 원 작성기를 보존하고 두 필드명을 명시한 새 작성기를 사용했다. 이는 제품 검사 실패와 구분하며, [기록 작성 도구 오류](PARENT-RECORD-WRITER-ERRORS-v01.json)에 도구 결과에서 옮긴 기록이라는 한계까지 표시했다.\n\n',
]
reviewed = current
for paragraph in paragraphs:
    assert reviewed.count(paragraph) == 1
    reviewed = reviewed.replace(paragraph, '')
assert hashlib.sha256(reviewed.encode('utf-8')).hexdigest() == 'b8cdff068a551b0cae416186f5f10221b52fe92e7ada3518440251cb67f1cc9b'
archive = C / 'document-finalization-v01'
archive.mkdir()
intermediate = archive / 'RESULT-after-review-v01.md'
put(intermediate, current)
put(C / 'RESULT-v02.md', current.replace('CLOSURE-v01.json', 'CLOSURE-v02.json'))
report.write_bytes(reviewed.encode('utf-8'))

resume = C.parent / 'START-HERE-v150.md'
put(archive / 'START-HERE-v150-before-finalization.md', resume.read_text(encoding='utf-8'))
resume.write_text(resume.read_text(encoding='utf-8').replace('RESULT-v01.md', 'RESULT-v02.md').replace('CLOSURE-v01.json', 'CLOSURE-v02.json'), encoding='utf-8', newline='\n')
previous = json.loads((C / 'CLOSURE-v01.json').read_text(encoding='utf-8'))
assert pin(intermediate)['sha256'] == previous['result_markdown']['sha256']
note = dict(
    schema_version='M1-C44-DOCUMENT-FINALIZATION-0.1',
    status='reviewed_draft_preserved_and_final_report_versioned',
    reason='Two conclusion/tool-error paragraphs were added after quality review; keep its reviewed draft descriptor valid and separate the final report.',
    reviewed_draft=pin(report), intermediate_report=pin(intermediate),
    final_report=pin(C / 'RESULT-v02.md'), final_resume=pin(resume),
    prior_closure=pin(C / 'CLOSURE-v01.json'),
    prior_closure_status='superseded; its former report bytes remain in intermediate_report',
    report_draft_restoration='inverse of the two recorded paragraph additions, verified against the exact reviewer SHA-256',
    model_outputs_or_test_records_reconstructed=False,
    product_sources_changed=False, product_tests_repeated=False,
)
put(C / 'DOCUMENT-FINALIZATION-v01.json', json.dumps(note, ensure_ascii=False, indent=2) + '\n')
final = dict(previous)
final.update(result_markdown=pin(C / 'RESULT-v02.md'), resume_point=pin(resume),
             document_finalization=pin(C / 'DOCUMENT-FINALIZATION-v01.json'),
             supersedes=pin(C / 'CLOSURE-v01.json'))
put(C / 'CLOSURE-v02.json', json.dumps(final, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(dict(status=note['status'], current_report='RESULT-v02.md', current_closure='CLOSURE-v02.json', reviewed_draft_sha256=pin(report)['sha256'])))
