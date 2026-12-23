"""Check new analysis source syntax and render historical data only in memory."""
from pathlib import Path
import hashlib
import importlib.util
import json

H = Path(__file__).resolve().parent
paths = [H/'write-terminal-documents-v04.py', H/'run-post-stage-v03.py',
         H/'verify-closed-analysis-v02.py', H.parent/'records/build-publication-selection-routing-boundary-actual-v04.py']
checked = []
for path in paths:
    raw = path.read_bytes()
    text = raw.decode('utf-8')
    compile(text, str(path), 'exec')
    scan = text.replace("'???' not in text", "'GUARD_LITERAL' not in text")
    assert '\ufffd' not in scan and '???' not in scan, path
    checked.append({'path':path.name, 'sha256':hashlib.sha256(raw).hexdigest(), 'bytes':len(raw)})
historical = H.parent/'m1-completion-continuation-v13/terminal-result-v01.json'
record = json.loads(historical.read_text(encoding='utf-8'))
# Explicit fixture-only schema adapter; prior record remains untouched.
assert 'routing_holds' not in record
record = {**record, 'routing_holds': []}
spec = importlib.util.spec_from_file_location('new_document_renderer', paths[0])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
documents = module.render(record, {})
assert len(documents) == 3
for path, text in documents.items():
    assert '\ufffd' not in text and '???' not in text
    assert 'M1' in text and 'R3' in text
    assert '3/1/152' not in text and '261개' not in text and '64개 검사' not in text
    assert not path.exists(), 'Final outputs must not be written while the trial is running'
result = {'status':'passed', 'syntax_checked_sources':checked,
          'historical_data_rendered_only_in_memory':str(historical.relative_to(H.parent)),
          'historical_record_sha256':hashlib.sha256(historical.read_bytes()).hexdigest(),
          'fixture_only_schema_adapter':{'routing_holds':[]}, 'rendered_documents':len(documents), 'rendered_files_written':0,
          'existing_post_run_folders':[p.name for p in H.glob('post-run-*')],
          'new_model_calls':0, 'actual_evaluation_cases_added':0,
          'prior_static_scan_failure_preserved':'analysis-helper-source-check-v01.failure.json',
          'M1_complete':False}
with (H/'analysis-helper-source-check-v03.json').open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(result, ensure_ascii=False))
