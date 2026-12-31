"""Preserve the failed writer and restore the stable functional phase enum."""
from pathlib import Path
C=Path(__file__).resolve().parent
source=(C/'build-full-metadata-v01.py').read_text(encoding='utf-8')
needle="status='c45_current_runtime_full_local_contract'"
assert source.count(needle)==1
source=source.replace(needle,"status='task07_final_source_and_inactive_readiness'")
with (C/'build-full-metadata-v02.py').open('x',encoding='utf-8',newline='\n') as stream:stream.write(source)
print('Created v02 metadata writer with the established Task7 functional phase enum.')
