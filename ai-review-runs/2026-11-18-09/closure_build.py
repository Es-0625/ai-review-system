"""Read/materialize the blind corpus only after code approval and freeze."""
from collections import Counter
from pathlib import Path
import argparse
import sys
import textwrap
import pymupdf
from closure_artifacts import ROOT, bundle_files, inventory, load, now, sha, verify, write
from closure_continuation import validate_continuation_seal
sys.path.insert(0, str(ROOT/'service'))
from doc_service.provider import validate_metadata
from doc_service.search import tokenize
from evidence_validation import validate_annotations
from closure_qa_check import validate as validate_qa

DATASET = 'P1R-LOCAL-CLOSURE-HOLDOUT-2'

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--authoring', type=Path, default=ROOT/'holdout/authoring')
    args = parser.parse_args()
    directory = args.authoring.resolve()
    assert directory.is_relative_to(ROOT) and directory.is_dir()
    code_seal = ROOT/'reports/closure-code-seal.json'
    verify(load(code_seal)['files'])
    validate_continuation_seal(ROOT, load(code_seal))
    write(ROOT/'reports/closure-holdout-first-open.json', {
        'opened_utc': now(), 'code_seal_sha256': sha(code_seal),
        'first_root_semantic_access': True, 'authoring_directory': directory.relative_to(ROOT).as_posix(),
        'mechanism': 'Recorded assigned-work boundary; not an OS access barrier.'})
    authoring_files = inventory(p for p in directory.rglob('*') if p.is_file())
    qa_check = validate_qa(directory)
    documents = load(directory/'documents-raw.json')['documents']
    metadata = load(directory/'metadata-raw.json')['rows']
    tasks = load(directory/'queries-reviewed.json')['rows']
    catalog = load(directory/'evidence-catalog-reviewed.json')
    focus = load(directory/'task-focus-reviewed.json')['rows']
    qa = load(directory/'qa-review.json')
    assert qa['passed'] and qa['reviewed_tasks'] == 72 and qa['candidate_decisions'] == 864
    for name, expected in qa['reviewed_files'].items():
        assert sha(directory/name) == expected, name
    for name, expected in qa['raw_files'].items():
        assert sha(directory/name) == expected, name
    first = load(directory/'qa-first-pass.json')
    blind = load(directory/'queries-blind.json')['rows']
    assert len(blind) == 72 and all(set(t) == {'task_id', 'actor', 'query'} for t in blind)
    assert first['blind_sha256'] == sha(directory/'queries-blind.json')
    assert first['documents_sha256'] == sha(directory/'documents-raw.json')
    assert len(first['tasks']) == 72
    assert all(len(t['candidate_judgments']) == 12 for t in first['tasks'])
    assert qa['first_pass_sha256'] == sha(directory/'qa-first-pass.json')
    assert len(documents) == len(metadata) == 36 and len(tasks) == len(focus) == 72
    assert {d['doc_id'] for d in documents} == {f'BA{i:03d}' for i in range(1, 37)}
    assert {t['task_id'] for t in tasks} == {f'BB{i:03d}' for i in range(1, 73)}
    assert Counter(d['owner'] for d in documents) == {'P01': 12, 'P02': 12, 'P03': 12}
    assert Counter(t['actor'] for t in tasks) == {'P01': 24, 'P02': 24, 'P03': 24}
    assert Counter(t['answerability'] for t in tasks) == {'answerable': 60, 'unanswerable': 12}
    for family in {d['family_id'] for d in documents}:
        assert Counter(t['kind'] for t in tasks if t['family_id'] == family) == {
            'status_version': 4, 'temporal': 2, 'direct_fact': 2, 'terse_ambiguous': 1, 'token_variant': 1, 'unanswerable': 2}
    assert all(d['text'].strip() and '가상' in d['text'] for d in documents)
    assert {m['doc_id'] for m in metadata} == {d['doc_id'] for d in documents}
    for row in metadata:
        validate_metadata(row['recorded_ai_response'])
        assert row['version'] == 1 and 3 <= len(row['recorded_ai_response']['tags']) <= 5 and row['grounding']
    annotation_check = validate_annotations(tasks, documents, catalog, focus)
    bundle = ROOT/'holdout/bundle'
    assert not bundle.exists()
    (bundle/'assets/pdf').mkdir(parents=True)
    runtime = load(ROOT/'current-dev/bundle/runtime-contract.json')
    runtime.update(runtime_id=DATASET+'-runtime', scope='Unchanged owner/token/quota/clock conditions; new fictional content.')
    write(bundle/'runtime-contract.json', runtime)
    pdfs, checks = [], []
    font = Path('C:/Windows/Fonts/malgun.ttf')
    for d in documents:
        text = '\n'.join('\n'.join(textwrap.wrap(line, width=46, break_long_words=False, break_on_hyphens=False)) for line in d['text'].splitlines())
        expected = '\n'.join(line for line in text.splitlines() if line.strip())
        path = bundle/'assets/pdf'/f"{d['doc_id']}.pdf"
        with pymupdf.open() as pdf:
            page = pdf.new_page(width=595, height=842)
            page.insert_text((44,48), text, fontname='ClosureKorean', fontfile=str(font), fontsize=9, lineheight=1.6)
            pdf.set_metadata({'title': d['source_label'], 'author': 'Fictional local closure experiment', 'subject': DATASET})
            pdf.subset_fonts()
            pdf.save(path, garbage=4, deflate=True)
        with pymupdf.open(path) as pdf:
            actual = '\n'.join(p.get_text('text').strip() for p in pdf)
            assert actual == expected and pdf.page_count == 1, d['doc_id']
        assert tokenize(actual) == tokenize(d['text']) and path.stat().st_size <= 5242880
        pdfs.append({'doc_id': d['doc_id'], 'owner': d['owner'], 'version': 1,
                     'path': f"assets/pdf/{d['doc_id']}.pdf", 'filename': path.name, 'mime': 'application/pdf',
                     'expected_text': actual, 'sha256': sha(path), 'family_id': d['family_id']})
        checks.append({'doc_id': d['doc_id'], 'text_exact': True, 'tokens_unchanged': True, 'bytes': path.stat().st_size})
    write(bundle/'assets/documents.json', pdfs)
    write(bundle/'assets/metadata.json', [{k: m[k] for k in ('doc_id', 'version', 'recorded_ai_response')} for m in metadata])
    write(bundle/'assets/unsupported_inputs.json', [])
    write(bundle/'tasks.json', tasks)
    write(ROOT/'holdout/annotations/evidence-catalog.json', catalog)
    write(ROOT/'holdout/annotations/task-focus.json', {'rows': focus})
    after_authoring = inventory(p for p in directory.rglob('*') if p.is_file())
    assert authoring_files == after_authoring, 'Authoring input changed during build/QA validation'
    materialized_files = inventory(bundle_files('holdout') + [p for p in directory.rglob('*') if p.is_file()])
    write(ROOT/'reports/closure-input-build.json', {
        'passed': True, 'created_utc': now(), 'dataset': DATASET, 'documents': 36, 'tasks': 72,
        'authoring_directory': directory.relative_to(ROOT).as_posix(),
        'authoring_files': authoring_files, 'authoring_unchanged_during_build': True,
        'materialized_files': materialized_files,
        'pdf_checks': checks, 'annotation_check': annotation_check, 'qa_check': qa_check,
        'qa_sha256': sha(directory/'qa-review.json'), 'font_sha256': sha(font),
        'pymupdf_version': pymupdf.VersionBind, 'scope': 'Input/quote/QA identity, not search quality.'})
    print({'passed': True, 'documents': 36, 'tasks': 72})

if __name__ == '__main__':
    main()
