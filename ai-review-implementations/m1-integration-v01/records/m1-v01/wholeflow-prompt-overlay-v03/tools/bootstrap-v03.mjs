// One-time bounded copy and preservation. No old proof/fixture trees are copied.
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {createHash} from 'node:crypto';
const directory=resolve(import.meta.dirname,'..'),prior=resolve(directory,'../wholeflow-prompt-overlay-v02'),first=resolve(directory,'../wholeflow-prompt-overlay-v01');
const hash=b=>createHash('sha256').update(b).digest('hex'),read=p=>JSON.parse(readFileSync(p));
const descriptor=p=>{const bytes=readFileSync(p);return {record_ref:p,sha256:hash(bytes),bytes:bytes.length};};
const matches=refs=>refs.every(ref=>{const actual=descriptor(ref.record_ref);return actual.sha256===ref.sha256&&actual.bytes===ref.bytes;});
const copyNames=['index.mjs','materials.mjs','contract.mjs','trace.mjs','factory.mjs','evidence-direction.txt','tests/fixtures.mjs','tests/overlay.test.mjs','tests/lifecycle.test.mjs','tests/live-shaped.test.mjs','tests/mixed-scenario.mjs','tests/summary-status.test.mjs','tools/freeze.mjs','tools/run-proof.mjs'];
const sourceNames=[...copyNames,'pins.mjs','bindings.json','source-lock.json','original-sources.json','README.md','SPEC.md','HISTORY.md','RESULT.md','result.json','tools/inspect-final.mjs'];
const proofNames=['proof/final/local-call-journal.jsonl','final-readcheck.json','preservation/before.json'];
for(const label of ['red-v01-mixed','green-mixed-summary','final'])for(const name of ['plan.json','result.json','stdout.tap','stderr.txt'])proofNames.push('proof/'+label+'/'+name);
const snapshot=join(directory,'preservation','v02-source-snapshot');mkdirSync(snapshot,{recursive:true});
if(existsSync(join(directory,'preservation','before.json')))throw new Error('Preservation baseline is single use');
const sources=sourceNames.map((name,i)=>{const source=descriptor(join(prior,name)),path=join(snapshot,String(i+1).padStart(3,'0')+'.bin');writeFileSync(path,readFileSync(source.record_ref),{flag:'wx'});return {name,source,snapshot:descriptor(path)};});
const earlier=read(join(prior,'preservation/before.json')),original=read(join(prior,'original-sources.json')).sources;
const preservedV01={source_refs:earlier.sources.map(s=>s.source),proof_refs:earlier.prior_proof_refs,final_sources:read(join(first,'proof/final/plan.json')).sources};
for(const refs of [original,preservedV01.source_refs,preservedV01.proof_refs,preservedV01.final_sources])if(!matches(refs))throw new Error('Earlier original/v01 preservation mismatch');
const reviewRoot=resolve(prior,'../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v10'),review=[];
for(const name of ['prompt-overlay-spec-review-v01.md','prompt-overlay-spec-review-v01.json','prompt-overlay-spec-review-v02.md','prompt-overlay-spec-review-v02.json','prompt-overlay-quality-review-v01.md','prompt-overlay-quality-review-v01.json'])if(existsSync(join(reviewRoot,name)))review.push(descriptor(join(reviewRoot,name)));
const before={schema_version:'M1-PROMPT-OVERLAY-V03-PRESERVATION-0.1',scope:'Explicit v02 source/test/build/docs byte snapshots; named v02/v01 proof descriptors and original39 only; no old generated tree copies',sources,prior_proof_refs:proofNames.map(name=>descriptor(join(prior,name))),prior_final_sources:read(join(prior,'proof/final/plan.json')).sources,preserved_v01:preservedV01,original_dependencies:original,review_refs:review};
writeFileSync(join(directory,'preservation','before.json'),JSON.stringify(before,null,2)+'\n',{flag:'wx'});
for(const name of copyNames){const target=join(directory,name);mkdirSync(dirname(target),{recursive:true});writeFileSync(target,readFileSync(join(prior,name)),{flag:'wx'});}
console.log(JSON.stringify({copied_sources:copyNames.length,v02_source_snapshots:sources.length,v02_proof_refs:before.prior_proof_refs.length,v02_final_sources:before.prior_final_sources.length,v01_source_refs:preservedV01.source_refs.length,v01_proof_refs:preservedV01.proof_refs.length,original_dependencies:original.length,review_refs:review}));
