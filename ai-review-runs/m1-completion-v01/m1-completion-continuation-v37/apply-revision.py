"""Apply narrowly scoped changes only to the new version."""
from pathlib import Path
import json
import hashlib
H=Path(__file__).resolve().parent;W=H.parents[2]
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03'
changes=[]
def edit(name,pairs):
    p=N/name;raw=p.read_bytes();s=raw.decode('utf-8')
    for before,after in pairs:
        assert s.count(before)==1,(name,before[:90],s.count(before))
        s=s.replace(before,after)
    p.write_text(s,encoding='utf-8',newline='\n')
    changes.append({'path':name,'before':hashlib.sha256(raw).hexdigest(),'after':hashlib.sha256(p.read_bytes()).hexdigest()})
edit('materials.mjs',[
 ("const MANIFEST_SHA=", "import {attachMeaningPolicy,stripMeaningPolicy,validateMeaningPolicyRequest,renderMeaningPolicy} from './meaning-judgment-policy.mjs';\nconst MANIFEST_SHA="),
 ("'attribute-schema.json','ATTRIBUTE-STATES.md'", "'attribute-schema.json','ATTRIBUTE-STATES.md','meaning-judgment-policy.mjs','meaning-judgment-policy.json','MEANING-JUDGMENT.md'"),
 ("return {system:p.system,outputSchema:p.outputSchema,inputBytes:Buffer.from(inputBytes)};", "if(name==='meaning')validateMeaningPolicyRequest(JSON.parse(inputBytes));\n  return {system:name==='meaning'?p.system+'\\n\\n'+renderMeaningPolicy():p.system,outputSchema:p.outputSchema,inputBytes:Buffer.from(inputBytes)};"),
 ("validateModelOutput,makeReviewRequest,validateReviewResponse};", "validateModelOutput,makeReviewRequest:(...args)=>attachMeaningPolicy(makeReviewRequest(...args)),baseReviewRequest:stripMeaningPolicy,validateReviewResponse:(request,response)=>{validateMeaningPolicyRequest(request);return validateReviewResponse(request,response);}};")
])
edit('index.mjs',[
 ("assert.deepEqual(requestBytes,frozen,'Calibration request bytes differ from frozen full request');requestBytes=frozen;", "assert.deepEqual(bytes(material.baseReviewRequest(meaningRequest)),frozen,'Calibration base request bytes differ from frozen full request');")
])
edit('host-assessment.mjs',[
 ("const requestKeys=", "import {meaningPolicyEnvelope,renderMeaningPolicy,validateMeaningPolicyRequest} from './meaning-judgment-policy.mjs';\nconst requestKeys="),
 ("'attribute_contract_schema','created_at'", "'attribute_contract_schema','meaning_judgment_policy','created_at'"),
 ("+'\\n\\n'+renderAttributeInstructions();", "+'\\n\\n'+renderAttributeInstructions()+'\\n\\n'+renderMeaningPolicy();"),
 ("schema_version:'F01-HOST-ASSESSMENT-REQUEST-0.2'", "schema_version:'F01-HOST-ASSESSMENT-REQUEST-0.3'"),
 ("attribute_contract_schema:attributeSchemaFor(binding.phase),created_at", "attribute_contract_schema:attributeSchemaFor(binding.phase),meaning_judgment_policy:meaningPolicyEnvelope(),created_at"),
 ("assert.equal(q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.2');", "assert.equal(q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.3');"),
 ("assert.equal(q.instructions,HOST_INSTRUCTIONS);", "assert.equal(q.instructions,HOST_INSTRUCTIONS);assert.deepEqual(q.meaning_judgment_policy,meaningPolicyEnvelope());"),
 ("const binding=bindingFor(", "validateMeaningPolicyRequest(JSON.parse(raw.meaning_request));\n const binding=bindingFor(")
])
edit('authority.mjs',[
 ("'attribute-policy.json','attribute-schema.json'].includes(n)", "'attribute-policy.json','attribute-schema.json','meaning-judgment-policy.json','historical-semantic-failure-pins.json'].includes(n)"),
 (" const frozen=descriptor(", " for(const pin of read(path.join(ROOT,'historical-semantic-failure-pins.json')).files){const p=path.resolve(ROOT,pin.path);verifyPin({record_ref:p,sha256:pin.sha256,bytes:pin.bytes});add(p);}\n const frozen=descriptor(")
])
edit('HOST-ASSESSMENT.md',[
 ('# Host assessment draft contract 0.2', '# Host assessment draft contract 0.2 — request policy 0.3\n\nThe new request includes [meaning judgment scope rules](MEANING-JUDGMENT.md), bound by version, digest and exact text. Facts can remain unknown while their faithful preservation is judgeable. The original 0.2 assessment and four-attribute vocabulary are unchanged. Genuine ambiguity, out-of-vocabulary states and disputed focal judgments still hold. No prior user approval is inferred.')
])
edit('README.md',[
 (next(x for x in (N/'README.md').read_text(encoding='utf-8').splitlines() if x.startswith('# ')), '# Narrow attribution regression — meaning scope revision 0.1\n\n[Shared judgment rules](MEANING-JUDGMENT.md) distinguish unknown facts from an unjudgeable source/output correspondence. Meaning system/request and host use one canonical policy. Frozen 57 source/output/gold/repeat data and generation prompt are unchanged. Local tests do not establish real model accuracy.')
])
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
prior=H.parent/'m1-completion-continuation-v36/execution-result-v01.json'
report_ref=read(prior)['report'];report=read(Path(report_ref['record_ref']))
row=next(x for x in report['rows'] if x['observation_id']=='AC08-R2')
files=[prior,Path(report_ref['record_ref']),Path(row['refs']['meaning_response']['record_ref'])]
import os
pins=[]
for p in files:
    raw=p.read_bytes();pins.append({'path':Path(os.path.relpath(p,N)).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
with (N/'historical-semantic-failure-pins.json').open('x',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps({'schema_version':'LOCAL-SEMANTIC-FAILURE-PINS-0.1','purpose':'Saved failure replay only; never model input','files':pins},ensure_ascii=False,indent=2)+'\n')
with (H/'source-edits-v01.json').open('x',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'edited_new_version_files':len(changes),'old_version_modified':False}))
