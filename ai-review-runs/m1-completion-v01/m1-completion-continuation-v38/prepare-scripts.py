"""Reuse the bounded zero-turn preflight runner with v03 source bindings."""
from pathlib import Path
D=Path(__file__).resolve().parent;P=D.parent/'m1-completion-continuation-v35'
def put(name,text):
    with (D/name).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
for name in ['run-preflight.mjs','execute-once.py']:
    text=(P/name).read_text(encoding='utf-8')
    if name.endswith('.mjs'):
        assert text.count('wholeflow-attribution-regression-live-v02')==2
        text=text.replace('wholeflow-attribution-regression-live-v02','wholeflow-attribution-regression-live-v03')
    put(name,text)
text=(P/'prepare-probe.mjs').read_text(encoding='utf-8')
for old,new in [('unchanged v02','unchanged v03'),('wholeflow-attribution-regression-live-v02','wholeflow-attribution-regression-live-v03'),('m1-completion-continuation-v34','m1-completion-continuation-v37'),('141','158'),('prepared-c35-v01','prepared-c38-v01'),('C35-attribution-policy02-preflight-v01','C38-meaning-scope-preflight-v01')]:
    assert old in text,old
    text=text.replace(old,new)
line="const D=import.meta.dirname,"
text=text.replace(line,"import {MEANING_POLICY_VERSION,meaningPolicyEnvelope,checkMeaningPolicyDocument} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/meaning-judgment-policy.mjs';\n"+line)
text=text.replace('writeOrCheckAttributeArtifacts({checkOnly:true});','writeOrCheckAttributeArtifacts({checkOnly:true});\ncheckMeaningPolicyDocument();\nassert.equal(prior.user_review_item.status,\'pending\');')
text=text.replace(' source_closure_files:'," meaning_policy_version:MEANING_POLICY_VERSION,meaning_policy_envelope:meaningPolicyEnvelope(),meaning_policy_source:descriptor(path.join(ROOT,'meaning-judgment-policy.json')),meaning_policy_module:descriptor(path.join(ROOT,'meaning-judgment-policy.mjs')),meaning_policy_document:descriptor(path.join(ROOT,'MEANING-JUDGMENT.md')),user_review_item:prior.user_review_item,\n source_closure_files:")
put('prepare-probe.mjs',text)
text=(P/'verify-preflight.mjs').read_text(encoding='utf-8')
for old,new in [('wholeflow-attribution-regression-live-v02','wholeflow-attribution-regression-live-v03'),('606','615'),('141','158'),('prior_C33_failure_and_counts_retained','prior_C36_failure_and_counts_retained'),('m1-completion-continuation-v33','m1-completion-continuation-v36'),('{valid:30,failed:1,unavailable:0,not_run:26}','{valid:17,failed:1,unavailable:0,not_run:39}'),('prior_actual_observations,31','prior_actual_observations,18'),('prior_actual_observations:31','prior_actual_observations:18'),('m1-completion-continuation-v32/run-preflight.mjs','m1-completion-continuation-v35/run-preflight.mjs'),('m1-completion-continuation-v32/execute-once.py','m1-completion-continuation-v35/execute-once.py'),("replaceAll('wholeflow-attribution-regression-live-v01','wholeflow-attribution-regression-live-v03')","replaceAll('wholeflow-attribution-regression-live-v02','wholeflow-attribution-regression-live-v03')")]:
    assert old in text,old
    text=text.replace(old,new)
extra="""
check('meaning_scope_policy_and_request_sources_bound',()=>{
 assert.equal(readiness.meaning_policy_version,'F01-MEANING-JUDGMENT-SCOPE-0.1');
 const refs=[readiness.meaning_policy_source,readiness.meaning_policy_module,readiness.meaning_policy_document,readiness.host_instruction_source];
 const source=read(p.source_manifest.record_ref).files;
 for(const ref of refs){verifyPin(ref);assert.deepEqual(source.find(x=>x.record_ref===ref.record_ref),ref);}
 assert.equal(read(readiness.meaning_policy_source.record_ref).policy_id,readiness.meaning_policy_version);
 assert.equal(readiness.meaning_policy_envelope.version,readiness.meaning_policy_version);
 assert.equal(readiness.meaning_policy_envelope.sha256,readiness.meaning_policy_source.sha256);
 assert.ok(fs.readFileSync(readiness.meaning_policy_document.record_ref,'utf8').includes(readiness.meaning_policy_envelope.text));
});
check('scoped_user_review_still_pending',()=>{
 assert.deepEqual(readiness.user_review_item,before.user_review_item);
 assert.equal(readiness.user_review_item.id,'C36-AC08-U01');assert.equal(readiness.user_review_item.status,'pending');
});
"""
marker="check('no_model_verifier_guard'"
assert text.count(marker)==1
text=text.replace(marker,extra+'\n'+marker)
text=text.replace('attribute_policy_version:readiness.attribute_policy_version,prior_actual_counts:','attribute_policy_version:readiness.attribute_policy_version,meaning_policy_version:readiness.meaning_policy_version,user_review_item:readiness.user_review_item,prior_actual_counts:')
put('verify-preflight.mjs',text)
print('Prepared v03-only imports, current proof binding and probe-only verifier; no execution.')
