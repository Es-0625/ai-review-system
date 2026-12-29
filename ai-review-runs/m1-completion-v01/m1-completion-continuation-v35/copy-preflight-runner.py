"""Copy the already reviewed preflight runner into a new continuation, updating the source path only."""
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent/'m1-completion-continuation-v32'
for name in ['run-preflight.mjs','execute-once.py']:
 raw=(P/name).read_text(encoding='utf-8')
 if name.endswith('.mjs'):
  assert raw.count('wholeflow-attribution-regression-live-v01')==2
  raw=raw.replace('wholeflow-attribution-regression-live-v01','wholeflow-attribution-regression-live-v02')
 with (D/name).open('x',encoding='utf-8',newline='\n') as f:f.write(raw)
print('copied bounded preflight runner and single-execution log wrapper')

