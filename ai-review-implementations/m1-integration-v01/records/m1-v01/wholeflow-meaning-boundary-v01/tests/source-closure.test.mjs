import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {N,pin,read} from './runtime-fixtures.mjs';
import {integrationSources} from '../source.mjs';
import {inspectSourceEdges} from '../runtime/source-edges.mjs';

test('Task7 final source closure is explicit and does not confer execution authority',()=>{
 const source=read(path.join(N,'source-manifest.json')),s=integrationSources();
 assert.equal(source.final_wholeflow_closure,true);assert.equal(s.profile.final_wholeflow_closure,true);
 assert.equal(s.profile.actual_execution_authority,false);
 for(const relative of ['entrypoint/build-local.mjs','runtime/final-proof.mjs','runtime/readiness.mjs','tests/source-closure.test.mjs','tests/readiness.test.mjs'])assert.ok(source.files.some(ref=>ref.record_ref===path.join(N,relative)),relative);
});
test('Task7 closure contains each literal reused import and exact generated policy checker materials',()=>{
 const manifest=read(path.join(N,'source-manifest.json')),by=new Map(manifest.files.map(ref=>[ref.record_ref,ref]));
 for(const ref of manifest.files){
  assert.deepEqual(pin(ref.record_ref),ref);
  if(!ref.record_ref.endsWith('.mjs'))continue;
  for(const match of fs.readFileSync(ref.record_ref,'utf8').matchAll(/(?:^|[;\n])\s*(?:import|export)\s+(?:[^;'"\n]*?\bfrom\s*)?['"]([^'"]+)['"]|(?:await|return|=>)\s*import\(\s*['"]([^'"]+)['"]\s*\)/gu)){
   match[1]??=match[2];
   if(!match[1].startsWith('.'))continue;
   const target=path.resolve(path.dirname(ref.record_ref),match[1]);
   assert.ok(by.has(target),'Missing literal import '+target);assert.deepEqual(by.get(target),pin(target));
  }
 }
 for(const relative of ['policy/boundaries.json','policy/meaning-judgment-policy.json','policy/materials.mjs','policy/f01-policy-binding.json','policy/f01-prompt-lock.json','prompt-overlay/n05_generation.txt','prompt-overlay/n05_meaning.txt','prompt-overlay/baseline_generation.txt','prompt-overlay/baseline_meaning.txt','checker/applied-expectations.json','checker/scoped-confirmations.json'])assert.deepEqual(by.get(path.join(N,relative)),pin(path.join(N,relative)));
 const helper=manifest.files.find(ref=>ref.record_ref.endsWith('m1-completion-continuation-v40\\control-restoration.mjs'));
 assert.equal(helper?.sha256,'51bafb2ad7eb6c93f506f34890648926b8a8e9b5ebedd6ff58c8889403eee158');
});
test('Task7 model-facing generator import graphs do not import checker expectations',()=>{
 const seen=new Set();
 function walk(file){
  if(seen.has(file))return;seen.add(file);
  assert.doesNotMatch(file,/[\\/]checker[\\/]|applied-expectations|scoped-confirmations/);
  const text=fs.readFileSync(file,'utf8');
  for(const m of text.matchAll(/(?:^|[;\n])\s*(?:import|export)\s+(?:[^;'"\n]*?\bfrom\s*)?['"]([^'"]+)['"]|(?:await|return|=>)\s*import\(\s*['"]([^'"]+)['"]\s*\)/gu)){const target=m[1]??m[2];if(target.startsWith('.'))walk(path.resolve(path.dirname(file),target));}
 }
 for(const relative of ['policy/materials.mjs','policy/f01-prompt.mjs','prompt-overlay/materials.mjs','prompt.mjs'])walk(path.join(N,relative));
 assert.ok(seen.size>4);
});
test('Task7 static source layers exclude future proof and retain exact checker plan binding',()=>{
 const source=read(path.join(N,'source-manifest.json')),inputs=read(path.join(N,'runtime/preparation-inputs.json')),plan=read(path.join(N,'prepared-plan.json'));
 assert.equal(inputs.schema_version,'M1-MEANING-PREPARATION-INPUTS-0.2');
 assert.equal(Object.hasOwn(inputs,'local_proof'),false);assert.equal(Object.hasOwn(inputs,'runtime_evidence'),false);
 for(const name of ['source-manifest.json','prepared-plan.json','source-files.json'])assert.equal(source.files.some(ref=>ref.record_ref===path.join(N,name)),false);
 assert.deepEqual(plan.checker_binding,{applied_expectations:pin(path.join(N,'checker/applied-expectations.json')),scoped_confirmations:pin(path.join(N,'checker/scoped-confirmations.json')),checker:pin(path.join(N,'checker/expectations.mjs'))});
});
test('Task7 computed import sites and configuration material containers have bounded exact declarations',()=>{
 assert.ok(fs.existsSync(path.join(N,'runtime/source-edges.json')),'Task7 explicit source edge declaration required');
 const edges=read(path.join(N,'runtime/source-edges.json')),source=read(path.join(N,'source-manifest.json')),by=new Map(source.files.map(ref=>[ref.record_ref,ref]));
 const sites=[];
 for(const ref of source.files){
  if(!ref.record_ref.endsWith('.mjs'))continue;
  fs.readFileSync(ref.record_ref,'utf8').split(/\r?\n/).forEach((text,index)=>{
   if(/\bimport\s*\(/u.test(text)&&!/\bimport\(\s*['"][^'"]+['"]\s*\)/u.test(text))sites.push({importer:ref,line:index+1,expression:text.trim()});
  });
 }
 assert.deepEqual(edges.computed_imports.map(({targets,selection,...site})=>site),sites);
 for(const edge of edges.computed_imports){assert.ok(edge.targets.length>0);for(const target of edge.targets)assert.deepEqual(by.get(target.record_ref),target);}
 assert.ok(edges.material_containers.length>0);
 for(const container of edges.material_containers){assert.deepEqual(by.get(container.descriptor.record_ref),container.descriptor);assert.ok(container.validation.length>0);}
 assert.equal(edges.historical_record_trees_repacked,false);
 assert.equal(inspectSourceEdges(edges,source).status,'passed');
 const omitted=structuredClone(edges);omitted.computed_imports.pop();assert.throws(()=>inspectSourceEdges(omitted,source));
 const file=path.join(process.env.TASK06_PROOF_DIR,'undeclared-import-fixture.mjs');
 fs.writeFileSync(file,'export const load = file => im'+'port(file);\n',{flag:'wx'});
 assert.throws(()=>inspectSourceEdges(edges,{...source,files:[...source.files,pin(file)]}));
});
test('Task7 Worker URL and process-selected helpers cannot be omitted or substituted in the source closure',()=>{
 const edges=read(path.join(N,'runtime/source-edges.json')),source=read(path.join(N,'source-manifest.json'));
 assert.ok(Array.isArray(edges.module_relative_urls),'Worker and module-relative URL declarations required');
 assert.ok(Array.isArray(edges.process_selected_code),'Explicit process-selected source helpers required');
 assert.ok(edges.module_relative_urls.filter(row=>row.kind==='worker').length>=10);
 assert.equal(inspectSourceEdges(edges,source).status,'passed');
 const omitted=structuredClone(edges);omitted.module_relative_urls.splice(omitted.module_relative_urls.findIndex(row=>row.kind==='worker'),1);assert.throws(()=>inspectSourceEdges(omitted,source));
 const changed=structuredClone(edges);changed.module_relative_urls.find(row=>row.kind==='worker').targets[0]=source.files[0];assert.throws(()=>inspectSourceEdges(changed,source));
 for(const edge of edges.process_selected_code)for(const target of edge.targets)assert.ok(source.files.some(ref=>JSON.stringify(ref)===JSON.stringify(target)));
 const helper=edges.process_selected_code.flatMap(edge=>edge.targets).find(ref=>ref.record_ref.endsWith('job-guard.py'));assert.ok(helper);assert.throws(()=>inspectSourceEdges(edges,{...source,files:source.files.filter(ref=>ref.record_ref!==helper.record_ref)}));
 const file=path.join(process.env.TASK06_PROOF_DIR,'undeclared-worker-fixture.mjs');fs.writeFileSync(file,'export const start = () => new Wo'+'rker(new U'+'RL(\'./missing-entry.mjs\',import.meta.url));\n',{flag:'wx'});
 assert.throws(()=>inspectSourceEdges(edges,{...source,files:[...source.files,pin(file)]}));
});
