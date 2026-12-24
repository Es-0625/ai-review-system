from pathlib import Path
H=Path(__file__).resolve().parent;W=H.parents[2]
I=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-n05-stage-wiring-v01'
for f in ['n05/schema/contract.json','n05/src/artifacts.mjs']:
 p=I/f;t=p.read_text(encoding='utf-8');assert 'N05-CHECKS-0.1' in t
 p.write_text(t.replace('N05-CHECKS-0.1','N05-CHECKS-0.2').replace('N05-CHECK-0.1','N05-CHECK-0.2'),encoding='utf-8',newline='\n')
p=I/'n05/src/intake.mjs';t=p.read_text(encoding='utf-8')
t=t.replace('const check=(id,errors,refs=[])','const admissions=new WeakMap();\nconst fingerprint=value=>sha256(Buffer.from(JSON.stringify(value)));\nconst check=(id,errors,refs=[])')
target=' return {rows,subjects,bundle,control};';assert t.count(target)==1
t=t.replace(target," bundle.gate_rows=clone(rows);\n if(aggregate(rows)==='passed')admissions.set(bundle,fingerprint(bundle));\n"+target)
t=t.replace('export function buildModelInput(bundle,admissionRef){',"""export function buildModelInput(bundle,admissionRef){
 verifyWiringSources();
 proof(admissions.has(bundle)&&admissions.get(bundle)===fingerprint(bundle),'An unchanged passed receive bundle is required');
 for(const descriptor of bundle.subjects)readArtifact(descriptor,{roots:bundle.roots});
 const admission=strictParse(readArtifact(admissionRef,{roots:bundle.roots}));
 proof(admission.schema_version==='N05-CHECK-0.2'&&admission.checks_version===VERSIONS.checks&&admission.status==='passed'&&equal(admission.rows,bundle.gate_rows)&&equal(admission.request_identity,bundle.manifest.request_identity)&&equal(admission.subjects,bundle.subjects),'Exact passed admission record is required');""")
t=t.replace(" return {schema_version:'N05-INPUT-0.2'", " const result={schema_version:'N05-INPUT-0.2'")
target='review_catalog:clone(CATALOG)};';assert target in t
t=t.replace(target,target+"\n proof(shapeErrors('ModelInput',result).length===0,'Prepared N05 input fails the stage profile schema');return result;")
p.write_text(t,encoding='utf-8',newline='\n')
print('Admission checks and generation guard aligned.')
