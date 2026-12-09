"""Describe the saved run without calling the service or changing frozen inputs."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
RUN = ROOT / 'reports/run-01'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_new(path, value):
    with path.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(value)


def json_new(path, value):
    write_new(path, json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def cell(value):
    return str(value).replace('|', '\\|').replace('\n', ' ')


def main():
    records = [json.loads(line) for line in (RUN / 'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
    tasks = {t['task_id']: t for t in read(ROOT / 'bundle/tasks.json')}
    responses = {(r['arm'], r['request_id']): r for r in
                 [json.loads(line) for line in (RUN / 'responses.jsonl').read_text(encoding='utf8').splitlines()]}
    assert len(records) == len(tasks) == 60
    for row in records:
        assert row['accepted_document_ids'] == tasks[row['task_id']]['accepted_document_ids']
        for arm in ('body', 'metadata'):
            assert row[arm]['response'] == responses[arm, 'query-' + row['task_id']]['response']

    # Seal the closed, first-run output, including SQLite stores and copied PDF blobs.
    output_files = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p), 'bytes': p.stat().st_size}
                    for p in sorted(RUN.rglob('*')) if p.is_file()]
    json_new(ROOT / 'reports/run-output-manifest.json', {
        'sealed_at_utc': datetime.now(timezone.utc).isoformat(), 'run_count': 1,
        'source_manifest_sha256': sha(ROOT / 'frozen-manifest.json'), 'files': output_files})

    additions = []
    changed = []
    for row in records:
        b, m = row['body'], row['metadata']
        body_ids = {r['doc_id'] for r in b['response']['data']['results']}
        for c in m['contributions']:
            if c['doc_id'] not in body_ids:
                assert c['field_scores']['body'] == 0
                additions.append({'task_id': row['task_id'], 'doc_id': c['doc_id'],
                                  'accepted': c['doc_id'] in row['accepted_document_ids'],
                                  'score': c['score']})
        if row['answerability'] == 'answerable' and b['hit1'] != m['hit1']:
            gold = next(c for c in m['contributions'] if c['doc_id'] in row['accepted_document_ids'])
            novel = [t['token'] for t in gold['matching_terms'] if t['body'] == 0]
            changed.append({'task_id': row['task_id'], 'change': 'gain' if m['hit1'] else 'loss',
                            'body_rank': b['first_relevant_rank'], 'metadata_rank': m['first_relevant_rank'],
                            'body_top_tie_size': b['top_tie_size'], 'metadata_top_tie_size': m['top_tie_size'],
                            'gold_metadata_only_matching_query_tokens': novel})
    answerable = [r for r in records if r['answerability'] == 'answerable']
    diagnostic = {
        'saved_responses_match_paired_rows': True,
        'answerable_gold_retrieved_at_any_returned_rank': {
            arm: sum(r[arm]['first_relevant_rank'] is not None for r in answerable) for arm in ('body', 'metadata')},
        'returned_query_document_pairs': {
            arm: sum(r[arm]['result_count'] for r in records) for arm in ('body', 'metadata')},
        'metadata_added_query_document_pairs': additions,
        'metadata_added_accepted_pairs': sum(r['accepted'] for r in additions),
        'sum_of_returned_metadata_arm_scores_by_field': {
            k: sum(c['field_scores'][k] for r in records for c in r['metadata']['contributions'])
            for k in ('body', 'title', 'category', 'tags')},
        'first_place_changes': changed,
        'note': 'Post-run descriptive diagnostics, not a new trial, independent gold truth, or causal isolation of title versus tags.'
    }
    json_new(ROOT / 'reports/result-analysis.json', diagnostic)

    labels = {'direct_fact': '직접 사실', 'status_version': '상태/버전',
              'purpose_paraphrase': '용도/의도', 'terse_ambiguous': '짧은 모호성',
              'token_variant': '표현 변화', 'unanswerable': '정답 없음'}
    lines = ['# 동결 질의 60개와 실제 순위', '',
             '2026-11-11 단발 실행의 저장된 원응답으로 작성했다. 재검색·정답 수정은 하지 않았다.', '',
             '- 본문/포함: 본문 검색 / 본문+제목+분류+태그 검색. 숫자는 첫 허용 정답의 실제 반환 순위다.',
             '- 정답 없음은 검색 실행 실패가 아니다. 이번 평가에서는 결과를 반환하면 오탐으로 집계한다.',
             '- `동점 n`은 최고 점수 문서 수다. doc_id 오름차순으로 첫 결과가 결정된다.',
             '- 복수 허용 정답 중 하나만 1위여도 Hit@1 성공이다. 모호한 의도 전체를 해결했다는 뜻은 아니다.', '',
             '| ID | 유형 | 질의 | 허용 정답 | 본문 순위 | 포함 순위 | 본문 1위(점수/동점 수) | 포함 1위(점수/동점 수) | Hit@1 변화 |',
             '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for row in records:
        cells = [row['task_id'], labels[row['kind']], row['query'], ', '.join(row['accepted_document_ids']) or '없음']
        cells += [row[a]['first_relevant_rank'] if row[a]['first_relevant_rank'] is not None else '해당 없음'
                  for a in ('body', 'metadata')]
        for arm in ('body', 'metadata'):
            results = row[arm]['response']['data']['results']
            cells.append(f"{results[0]['doc_id']} ({results[0]['score']}/동점 {row[arm]['top_tie_size']})" if results else '빈 결과')
        if row['answerability'] == 'unanswerable':
            change = '양쪽 오탐' if row['body']['false_positive'] and row['metadata']['false_positive'] else '별도 평가'
        else:
            delta = int(row['metadata']['hit1']) - int(row['body']['hit1'])
            change = {1: '개선', -1: '악화', 0: '동일'}[delta]
        lines.append('| ' + ' | '.join(cell(v) for v in [*cells, change]) + ' |')
    lines += ['', '## 첫 결과 정답 여부가 바뀐 모든 9개 질의', '',
              '각 질의의 본문 1위·포함 1위·허용 정답을 모두 표시한다. 기여 점수는 해당 문서의 본문/제목/분류/태그에서 질의 토큰이 출현한 횟수다. 분자나 정답을 보고 가중치를 조정하지 않았다.', '']
    for row in records:
        if row['task_id'] not in {c['task_id'] for c in changed}:
            continue
        lines += [f"### {row['task_id']} — {row['query']}", '',
                  f"의도: {row['intent']}", '', f"정답 근거: {row['gold_rationale']}", '',
                  '| 문서 | 본문 | 제목 | 분류 | 태그 | 합계 | 메타데이터에만 일치한 질의 토큰 |',
                  '| --- | --- | --- | --- | --- | --- | --- |']
        wanted = {row['body']['top1'], row['metadata']['top1'], *row['accepted_document_ids']}
        for c in row['metadata']['contributions']:
            if c['doc_id'] in wanted:
                f = c['field_scores']
                novel = ', '.join(t['token'] for t in c['matching_terms'] if t['body'] == 0) or '없음'
                lines.append('| ' + ' | '.join(cell(v) for v in [c['doc_id'], f['body'], f['title'], f['category'], f['tags'], c['score'], novel]) + ' |')
        lines.append('')
    lines += ['## 원자료', '',
              '- [전체 실제 요청](run-01/requests.jsonl) · [전체 실제 응답](run-01/responses.jsonl)',
              '- [모든 순위·동점·필드·토큰 기여](run-01/paired-results.jsonl)',
              '- [합성 원문](../authoring/documents-source.md) · [원래 메타데이터와 본문 근거](../authoring/metadata-raw.json)',
              '- [동결 입력·코드](../frozen-manifest.json) · [최초 실행 원본 해시](run-output-manifest.json)', '']
    write_new(ROOT / 'reports/query-results.md', '\n'.join(lines))
    print(json.dumps({'sealed_run_files': len(output_files), 'query_rows': len(records),
                      'changed_hit1': len(changed), 'metadata_added_pairs': len(additions),
                      'metadata_added_accepted_pairs': diagnostic['metadata_added_accepted_pairs']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
