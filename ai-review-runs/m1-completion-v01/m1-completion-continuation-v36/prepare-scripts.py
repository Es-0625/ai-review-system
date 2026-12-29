"""Create a separate record folder using the already tested live execution entrypoints."""
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent/'m1-completion-continuation-v33'
def put(name,text):
 with (D/name).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
for name in ['capture-preservation.py','prepare-evaluation.mjs','run-evaluation.mjs','execute-once.py','host-tools.mjs']:
 text=(P/name).read_text(encoding='utf-8')
 text=text.replace('wholeflow-attribution-regression-live-v01','wholeflow-attribution-regression-live-v02')
 text=text.replace('m1-completion-continuation-v32','m1-completion-continuation-v35')
 text=text.replace('START-HERE-v131.md','START-HERE-v134.md')
 text=text.replace('publication-receipt-attribution-regression-preflight-v01.json','publication-receipt-attribution-policy02-preflight-v01.json')
 text=text.replace("'C33-host-'","'C36-host-'")
 text=text.replace('source_closure_files:599,prior_local_tests:113','source_closure_files:606,prior_local_tests:141')
 if name=='host-tools.mjs':
  text=text.replace('host_instructions:c.q.instructions,','host_instructions:c.q.instructions,attribute_policy_version:c.q.attribute_policy_version,attribute_contract_schema:c.q.attribute_contract_schema,')
 put(name,text)
print('separate execution scripts created; no runtime invoked')

