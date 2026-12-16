"""Bind the exact original pair and synthetic meaning bytes from retained proof-001."""
from pathlib import Path
import importlib.util
import json

here = Path(__file__).resolve().parent
r = here.parent
spec = importlib.util.spec_from_file_location('dependencies', r / 'wholeflow-policy-integration-local-v03/dependencies.py')
dep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dep)
origin = r / 'wholeflow-policy-integration-local-v03/fixtures/conversation/case-TXfMsK/candidate/n05-2.meaning'
request = json.loads((origin / '000002-meaning-request.json').read_text('utf8'))
value = {'input': request['subjects']['model_input'], 'output': request['subjects']['raw_model_output'],
    'raw_meaning': dep.descriptor(origin / '000004-meaning-output.bin'),
    'source_proof': dep.descriptor(r / 'wholeflow-policy-integration-local-v03/proof-001/summary.json'),
    'synthetic_only': True, 'actual_model_calls': 0}
for key in ['input', 'output', 'raw_meaning']:
    assert dep.descriptor(value[key]['record_ref']) == value[key]
with (here / 'fixture-seed.json').open('x', encoding='utf8') as stream:
    json.dump(value, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
