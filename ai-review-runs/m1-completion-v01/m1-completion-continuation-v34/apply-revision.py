"""Apply exact edits only inside the new version; retain every previous package."""
from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2]
N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02'
assert N.is_dir() and N.resolve().is_relative_to(W.resolve())
changes=[]
def edit(name,pairs):
 p=N/name;raw=p.read_bytes();text=raw.decode('utf-8')
 for old,new in pairs:
  assert text.count(old)==1,(name,old[:100],text.count(old))
  text=text.replace(old,new)
 p.write_text(text,encoding='utf-8',newline='\n')
 changes.append({'path':name,'before':hashlib.sha256(raw).hexdigest(),'after':hashlib.sha256(p.read_bytes()).hexdigest()})
edit('assessment.mjs',[
 ("import {hash,bytes,exact,text,pointerValue,sourceRefs} from './core.mjs';","import {hash,bytes,exact,text,pointerValue,sourceRefs} from './core.mjs';\nimport {validateAssessmentVersion,compareObservedAttributes} from './attribute-policy.mjs';"),
 (" exact(a,['schema_version','authority'"," validateAssessmentVersion(a);\n exact(a,['schema_version','attribute_policy_version','authority'"),
 ("assert.equal(a.schema_version,'F01-ATTRIBUTION-ASSESSMENT-0.1');",""),
 ("exact(a.observed_attributes,['authorship','ownership','use_permission','source']);assert.ok(Object.values(a.observed_attributes).every(text));assert.deepEqual(a.observed_attributes,expected.expected_attributes,'Observed normalized attribution differs from fixed expectation');","compareObservedAttributes(a.observed_attributes,expected.expected_attributes);")
])
edit('core.mjs',[
 ("return {code:e?.code??code,message:String(e?.message??e)};","return {code:e?.code??code,message:String(e?.message??e),...(e?.attribution_details?{details:structuredClone(e.attribution_details)}:{})};")
])
edit('host-assessment.mjs',[
 ("import {bindingFor,checkAssessment} from './assessment.mjs';","import {bindingFor,checkAssessment} from './assessment.mjs';\nimport {ATTRIBUTE_POLICY_VERSION,attributeSchemaFor,renderAttributeInstructions,validateAssessmentVersion} from './attribute-policy.mjs';"),
 ("'instructions','created_at'","'instructions','attribute_policy_version','attribute_contract_schema','created_at'"),
 ("Do not send additional provider requests through this connector.';","Do not send additional provider requests through this connector.'+'\\n\\n'+renderAttributeInstructions();"),
 ("schema_version:'F01-HOST-ASSESSMENT-REQUEST-0.1'","schema_version:'F01-HOST-ASSESSMENT-REQUEST-0.2'"),
 ("instructions:HOST_INSTRUCTIONS,created_at","instructions:HOST_INSTRUCTIONS,attribute_policy_version:ATTRIBUTE_POLICY_VERSION,attribute_contract_schema:attributeSchemaFor(binding.phase),created_at"),
 ("assert.equal(q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.1');","assert.equal(q.schema_version,'F01-HOST-ASSESSMENT-REQUEST-0.2');"),
 ("assert.equal(q.instructions,HOST_INSTRUCTIONS);","assert.equal(q.instructions,HOST_INSTRUCTIONS);assert.equal(q.attribute_policy_version,ATTRIBUTE_POLICY_VERSION);assert.deepEqual(q.attribute_contract_schema,attributeSchemaFor(q.binding.phase));"),
 ("assert.equal(s.assessment.origin,q.origin);","validateAssessmentVersion(s.assessment);assert.equal(s.assessment.origin,q.origin);")
])
edit('materials.mjs',[
 ("'host-assessment.mjs','cli.mjs'","'host-assessment.mjs','cli.mjs','attribute-policy.mjs','attribute-policy.json','attribute-schema.json','ATTRIBUTE-STATES.md'")
])
edit('authority.mjs',[
 ("['dependency-pins.json','test-catalogue.json'].includes(n)","['dependency-pins.json','test-catalogue.json','attribute-policy.json','attribute-schema.json'].includes(n)"),
 ("path.join(ROOT,'local-checks/targeted-final-v01.tap')","path.join(ROOT,'../wholeflow-attribution-regression-live-v01/local-checks/targeted-final-v01.tap')")
])
edit('tests/proof.test.mjs',[
 ("'../local-checks/targeted-final-v01.tap'","'../../wholeflow-attribution-regression-live-v01/local-checks/targeted-final-v01.tap'")
])
edit('tests/old-fixtures.mjs',[
 ("schema_version:'F01-ATTRIBUTION-ASSESSMENT-0.1'","schema_version:'F01-ATTRIBUTION-ASSESSMENT-0.2',attribute_policy_version:'F01-ATTRIBUTION-STATES-0.2'")
])
old_paragraph=next(l for l in (N/'HOST-ASSESSMENT.md').read_text(encoding='utf-8').splitlines() if l.startswith('For B, '))
edit('HOST-ASSESSMENT.md',[
 ('"schema_version": "F01-ATTRIBUTION-ASSESSMENT-0.1",','"schema_version": "F01-ATTRIBUTION-ASSESSMENT-0.2",\n    "attribute_policy_version": "F01-ATTRIBUTION-STATES-0.2",'),
 ('# Host assessment draft contract','# Host assessment draft contract 0.2\n\nThe field-specific [state policy](ATTRIBUTE-STATES.md) is generated from [attribute-policy.json](attribute-policy.json). The actual inbox request includes the same instructions, policy version, and a phase-specific attribute_contract_schema. [attribute-schema.json](attribute-schema.json) describes the determined four-field subobject; it is not the full submission schema. Existing binding, references, meaning-row, readiness and authorization checks remain required.'),
 (old_paragraph,
 'For determined B, observed_attributes has exactly authorship, ownership, use_permission, source, with the per-field values defined in ATTRIBUTE-STATES.md. Only authorship admits unspecified. Ownership and use_permission admit not_established; source admits not_established or unlinked_claims_unknown. Read the full definitions: none of these values means denied permission, lack of ownership, or a negative authorship fact. An explicit fact outside this limited vocabulary or genuine ambiguity must be retained as status=undetermined, observed_attributes=null and a public reason; the run holds. Never consult a case-to-answer table or silently convert rejected values.'),
 ('Records are immutable once published.','Records are immutable once published. State-contract errors retain the policy version, validation stage, field, received value and allowed values (or fixed value in the checker-only comparison). Old 0.1 assessments are not implicitly upgraded.')
])
with (H/'source-edits-v01.json').open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'edited_new_version_files':len(changes),'old_version_modified':False}))
