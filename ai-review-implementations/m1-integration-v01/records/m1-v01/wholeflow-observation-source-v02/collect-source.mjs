// One-time bounded packaging. No directory recursion or generic descriptor traversal.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
import {inspectScopeExpectationAlignment} from '../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs';
import {scopeEvidence} from '../wholeflow-observation-wiring-v02/bindings.mjs';
import {inspectPromptBindings} from '../wholeflow-prompt-overlay-v03/index.mjs';
const here=import.meta.dirname,R=path.dirname(here),W=path.resolve(R,'../../../..'),E=path.join(R,'wholeflow-observation-entrypoint-v02');
const desc=p=>{p=path.resolve(p);const b=fs.readFileSync(p);return {record_ref:p,sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};};
const parse=p=>JSON.parse(fs.readFileSync(p));
const regenerate=process.argv[2]==='--regenerate-after-preserved-generation-001';assert.ok(process.argv.length===2||regenerate&&process.argv.length===3);
const save=(p,v)=>{
 if(regenerate){assert.equal(path.dirname(p),here);assert.ok(['admission-references.json','dependencies.json','manifest.json','descriptor.json'].includes(path.basename(p)));assert.ok(fs.readFileSync(path.join(here,'generation-001',path.basename(p))).equals(fs.readFileSync(p)),'Original generation must be preserved byte-for-byte before regeneration');}
 fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:regenerate?'w':'wx'});
};
const entries=new Map(),edges=[],directories=new Set(),external=new Set();
function add(value,role){const ref=typeof value==='string'?desc(value):value;assert.deepEqual(desc(ref.record_ref),ref);const prior=entries.get(ref.record_ref);if(prior){assert.deepEqual(prior.ref,ref);prior.roles.add(role);}else entries.set(ref.record_ref,{ref,roles:new Set([role])});return ref;}
const w2=add(path.join(R,'wholeflow-observation-wiring-v02/runtime-dependencies.json'),'runtime_inventory');for(const ref of parse(w2.record_ref).files)add(ref,'reviewed_runtime');
add(path.join(R,'wholeflow-observation-wiring-v02/contract.json'),'wiring_contract');
const o4=add(path.join(R,'wholeflow-observation-quality-v04/dependency-manifest.json'),'observation_inventory');for(const ref of parse(o4.record_ref).runtime)add(ref,'retained_observation_runtime');
const scope=inspectScopeExpectationAlignment(),scopeRefs=scopeEvidence(scope),scopeFixed=parse(path.join(R,'wholeflow-observation-integration-v02/prerequisite-closure.json')).files;
const unique=refs=>[...new Map(refs.map(ref=>[ref.record_ref,ref])).values()].sort((a,b)=>a.record_ref.localeCompare(b.record_ref));assert.deepEqual(unique(scopeRefs),unique(scopeFixed));
for(const ref of scopeFixed)add(ref,'checker_prerequisite_not_model_payload');
const prompt=inspectPromptBindings();assert.equal(prompt.consumed_refs.length,48);for(const ref of prompt.consumed_refs)add(ref,'fixed_prompt_consumed');
const prerequisite=add(path.join(R,'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json'),'admission_prerequisite_manifest');assert.equal(prerequisite.sha256,'3509e228962574ab452d13417f26410646c8cbabf6e79c1c03af3ee5ce6de9a7');
const adoption=parse(prerequisite.record_ref),gateSource=adoption.required_gate_refs['source-manifest.json'];add(gateSource,'admission_source_manifest');
for(const ref of parse(gateSource.record_ref).files)add({record_ref:path.join(adoption.gate_directory,ref.path),sha256:ref.sha256,bytes:ref.bytes},'admission_verifier_source');
const seeds=['prepare-observation-wholeflow-v02.mjs','execute-observation-wholeflow-v02.mjs','wholeflow-observation-entrypoint-v02/final-report.mjs','wholeflow-observation-proof-v02/proof-contract.mjs','wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs'];
const queue=seeds.map(f=>path.join(R,f)),seen=new Set();
while(queue.length){const file=path.resolve(queue.pop());if(seen.has(file))continue;seen.add(file);assert.ok(seen.size<=512,'Bounded static source collection exceeded');add(file,'static_import_or_literal_material');if(path.extname(file)!=='.mjs')continue;
 const text=fs.readFileSync(file,'utf8');
 const imports=[...text.matchAll(/(?:\bfrom\s*|\bimport\s*\(?\s*)['"]([^'"]+)['"]/g)].map(m=>m[1]);
 const materials=[...text.matchAll(/(?:new\s+URL|readText|read|readBound)\(\s*['"](\.[^'"]+)['"]/g)].map(m=>m[1]);
 for(const spec of [...imports,...materials]){if(!spec.startsWith('.')){external.add(spec);continue;}const target=path.resolve(path.dirname(file),spec);if(fs.statSync(target).isDirectory()){directories.add(target);continue;}edges.push({from:file,to:target,specifier:spec});queue.push(target);}
}
// Explicit dynamic reads, independent of literal import discovery.
for(const name of ['evaluation-manifest.json','prompts/shared-mandatory-rules.txt','prompts/shared-output-checks.txt','prompts/candidate-review.txt'])add(path.join(R,'general-m07-candidate-proposal-v02/plan',name),'runtime_model_material');
add(path.join(R,'general-m07-candidate-proposal-v02/candidate/vendor/basis/f01-rules-v07.json'),'runtime_rules');
add(path.join(R,'d07-runtime-observation-v01/selection.json'),'runtime_selection_descriptor_not_auth');
const files=unique([...entries.values()].map(e=>e.ref));
const admission={schema_version:'M1-OBSERVATION-ADMISSION-REFERENCES-0.1',prerequisite,files:adoption.files,declared_gate_dependency_files:adoption.gate_dependency_files,declared_actual18_files:adoption.actual18_files,
 scope:'Exact immutable original631 prerequisites verified by the original adoption boundary before its dynamic verifier and after awaits. Not added wholesale to per-role runtime source checks. No generic descriptor crawl.',model_payload:false,source_binding_is_not_new_execution:true};
save(path.join(here,'admission-references.json'),admission);
const runtime={schema_version:'M1-OBSERVATION-ENTRYPOINT-DEPENDENCIES-0.1',files,entries:[...entries.values()].map(e=>({file:e.ref,roles:[...e.roles].sort()})),static_edges:edges,external_imports:[...external].sort(),directory_references_not_recursed:[...directories].sort(),
 explicit_counts:{wiring_runtime:167,scope_consumed:74,prompt_consumed:48,admission_references:adoption.files.length},admission:desc(path.join(here,'admission-references.json')),
 model_payload_scope:'Only original generation inputs/schemas and reviewed PO3 overlay reach transports. Checker/raw/calibration/prerequisites remain reader evidence.',actual_model_calls:0};
save(path.join(here,'dependencies.json'),runtime);
const manifest={schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files,dependency_closure:desc(path.join(here,'dependencies.json')),admission_only:runtime.admission,
 scope:'Reviewed W2/O4 runtime, exact PO3 consumed and S finite reader refs; new entrypoint static/literal imports and explicit dynamic verifier/plan/F01 material. Admission calibration is separately pinned; no directory scan.',source_binding_is_not_statement_coverage:true,actual_model_calls:0};
save(path.join(here,'manifest.json'),manifest);save(path.join(here,'descriptor.json'),desc(path.join(here,'manifest.json')));
console.log(JSON.stringify({source_files:files.length,static_files:seen.size,scope_refs:scopeFixed.length,prompt_refs:prompt.consumed_refs.length,admission_refs:adoption.files.length,manifest:desc(path.join(here,'manifest.json'))}));
