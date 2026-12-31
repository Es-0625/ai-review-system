"""Copy exactly the 88 pinned source files, without historical evidence trees."""
from pathlib import Path
import hashlib,json
C=Path(__file__).resolve().parent
baseline=json.loads((C/'PRESERVATION-BEFORE-v01.json').read_text(encoding='utf-8'))
N=Path(baseline['original_source_root']);P=Path(baseline['new_source_root'])
def pin(file):
 raw=file.read_bytes();return dict(record_ref=str(file.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
assert len(baseline['owned_sources'])==88
assert not P.exists(), 'The new version must not already exist'
for row in baseline['owned_sources']:assert pin(Path(row['record_ref']))==row
P.mkdir();copied=[]
for row in baseline['owned_sources']:
 source=Path(row['record_ref']);relative=source.relative_to(N);target=P/relative
 target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb') as stream:stream.write(source.read_bytes())
 copied.append(dict(relative=relative.as_posix(),original=row,copied=pin(target)))
value=dict(schema_version='M1-C45-EXACT-COPY-0.1',original_source_root=str(N),new_source_root=str(P),owned_source_count=len(copied),historical_execution_trees_copied=False,files=copied)
with (C/'COPIED-SOURCE-v01.json').open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,indent=2);stream.write('\n')
print(json.dumps(dict(copied=len(copied),new_source_root=str(P))))
