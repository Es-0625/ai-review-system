"""Adapt the prior independent receipt verifier to the new immutable application."""
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent/'m1-completion-continuation-v32'
text=(P/'verify-preflight.mjs').read_text(encoding='utf-8')
for old,new in [
 ('wholeflow-attribution-regression-live-v01','wholeflow-attribution-regression-live-v02'),
 ('599','606'),('113','141'),
 ('권고대로 새 환경·전송 사전검사를 진행해줘.','권고대로 새 적용본에 실행 근거를 연결하고 환경·전송 사전검사까지 진행해줘.'),
 ('실제 평가는 아직 보류해줘.','실제 평가는 보류해줘.')
]:
 assert old in text,old
 text=text.replace(old,new)
extra="""
check('policy02_schema_host_source_bound',()=>{
 assert.equal(readiness.attribute_policy_version,'F01-ATTRIBUTION-STATES-0.2');
 for(const ref of [readiness.attribute_policy,readiness.attribute_schema,readiness.host_instruction_source])verifyPin(ref);
 assert.equal(read(readiness.attribute_policy.record_ref).schema_version,readiness.attribute_policy_version);
 assert.equal(read(readiness.attribute_schema.record_ref).title,readiness.attribute_policy_version);
 const source=read(p.source_manifest.record_ref).files;
 for(const ref of [readiness.attribute_policy,readiness.attribute_schema,readiness.host_instruction_source])assert.deepEqual(source.find(x=>x.record_ref===ref.record_ref),ref);
});
check('prior_C33_failure_and_counts_retained',()=>{
 const old=read(path.join(H,'../m1-completion-continuation-v33/results-v01.json'));
 assert.deepEqual(old.counts,before.prior_actual_counts);assert.deepEqual(old.counts,{valid:30,failed:1,unavailable:0,not_run:26});
 assert.equal(old.status,'held');assert.equal(before.prior_actual_observations,31);
});
check('runner_only_source_import_path_changed',()=>{
 const original=fs.readFileSync(path.join(H,'../m1-completion-continuation-v32/run-preflight.mjs'),'utf8');
 assert.equal(fs.readFileSync(path.join(H,'run-preflight.mjs'),'utf8'),original.replaceAll('wholeflow-attribution-regression-live-v01','wholeflow-attribution-regression-live-v02'));
 assert.deepEqual(fs.readFileSync(path.join(H,'execute-once.py')),fs.readFileSync(path.join(H,'../m1-completion-continuation-v32/execute-once.py')));
});
"""
marker="check('no_model_verifier_guard'"
assert text.count(marker)==1
text=text.replace(marker,extra+'\n'+marker)
old="semantic_accuracy:'not_evaluated',old_counts:before.old_counts,...INVARIANTS"
new="semantic_accuracy:'not_evaluated',attribute_policy_version:readiness.attribute_policy_version,prior_actual_counts:before.prior_actual_counts,prior_actual_observations:31,old_counts:before.old_counts,...INVARIANTS"
assert old in text
text=text.replace(old,new)
with (D/'verify-preflight.mjs').open('x',encoding='utf-8',newline='\n') as f:f.write(text)
print('prepared independent verifier with policy, preservation and probe-only checks')

