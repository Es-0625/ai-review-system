"""Version the freeze writer; the original r01 writer remains byte-identical."""
from pathlib import Path
C=Path(__file__).resolve().parent
source=(C/'freeze-full-v01.py').read_text(encoding='utf-8')
source=source.replace("helpers={name:pin(C/name) for name in names}","names += ['freeze-full-v02.py','create-freeze-v02.py','focus-fixture-v01.py','extract-focused-red-v01.py','correct-fixture-namespace-v01.py','finish-implementation-v01.py','build-full-metadata-v02.py','create-metadata-v02.py']\nhelpers={name:pin(C/name) for name in names}")
source=source.replace("save(C/f'FREEZE-{label}.json',value)","assert label=='r02'\nvalue.update(previous_failed_freeze=pin(C/'FREEZE-r01.json'),fixture_correction=pin(C/'FIXTURE-CORRECTION-v01.json'),exact_test_diff=pin(C/'FIXTURE-NAMESPACE-DIFF-v01.patch'),focused_red=pin(C/'focus-red-r01/result.json'),focused_green=pin(C/'focus-green-r02/result.json'))\nsave(C/f'FREEZE-{label}.json',value)")
with (C/'freeze-full-v02.py').open('x',encoding='utf-8',newline='\n') as stream:stream.write(source)
print('Created the new freeze writer; no frozen source or r01 helper changed.')
