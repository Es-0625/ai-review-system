"""Apply only the two gaps reproduced in red-alignment-v01; retain before bytes."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;W=H.parents[2];I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01'
replacements={
 'index.mjs':[(
  'model:args=>{verifyLocalBundle(bundle);buildGenerationRequest({inputBytes:args.inputBytes,bundle});return model(args);},',
  'model:args=>{verifyLocalBundle(bundle);const prepared=buildGenerationRequest({inputBytes:args.inputBytes,bundle});return model({...args,instructions:prepared.instructions,outputSchema:prepared.output_schema,generationRequest:prepared});},'
 )],
 'prompts/meaning.txt':[
  ('blocking·kind·affects·summary_ids·depends_on 재분류','blocking·kind·affects·summary_ids·depends_on·requirement_stage 재분류'),
  ('정보 부재이면 refs=[]를 허용하며 존재하지 않는 Ref를 만들지 않는다.','정보 부재의 일반 규칙은 유지하되 later_review의 affects=[] 예외에는 제공 근거가 필요하다. 존재하지 않는 Ref를 만들지 않는다.')
 ]
}
rows=[]
for relative,edits in replacements.items():
 p=I/relative;raw=p.read_bytes();saved=H/'local-checks/red-alignment-v01/sources'/relative
 assert raw==saved.read_bytes(),relative
 text=raw.decode('utf-8')
 for before,after in edits:
  assert text.count(before)==1,(relative,before)
  text=text.replace(before,after)
 new=text.encode('utf-8');p.write_bytes(new)
 rows.append({'path':relative,'before_source_snapshot':saved.relative_to(W).as_posix(),
  'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(new).hexdigest(),'substitutions':len(edits)})
with (H/'alignment-patch-v02.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'changes':rows,'original_sources_modified':False,'actual_model_calls':0},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'updated_files':len(rows),'original_sources_modified':False,'actual_model_calls':0}))
