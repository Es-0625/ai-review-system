import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve,dirname,extname} from 'node:path';
import {here,R,W,descriptor,json} from './preserve.mjs';
const runtime=join(R,'wholeflow-observation-wiring-v02'),files=new Map(),modules=new Set();
function add(file,kind='runtime_source'){const ref=typeof file==='string'?descriptor(file):file;assert.deepEqual(descriptor(ref.record_ref),ref);const old=files.get(ref.record_ref);if(!old)files.set(ref.record_ref,{...ref,kind});return ref;}
function imports(file,kind='runtime_source'){
 file=resolve(file);if(modules.has(file))return;modules.add(file);assert.ok(modules.size<320,'Static import bound exceeded');add(file,kind);const text=fs.readFileSync(file,'utf8');
 for(const m of text.matchAll(/(?:\bfrom\s*|\bimport\s*)['"](\.[^'"]+)['"]/g)){const next=resolve(dirname(file),m[1]);if(['.mjs','.js'].includes(extname(next)))imports(next,kind);else add(next,'static_material');}
 for(const m of text.matchAll(/new URL\(['"](\.[^'"]+)['"]\s*,\s*import\.meta\.url\)/g)){const next=resolve(dirname(file),m[1]);if(['.mjs','.js'].includes(extname(next)))imports(next,kind);else add(next,'static_material');}
}
const runtimeNames=['runner.mjs','inspection-worker.mjs','inspection-worker-entry.mjs','environment.mjs','report.mjs','bindings.mjs','slot-binding.mjs'];
for(const name of runtimeNames)imports(join(runtime,name));add(join(runtime,'contract.json'),'fixed_contract');
const oldManifest=join(R,'wholeflow-observation-quality-v04/dependency-manifest.json');add(oldManifest,'reviewed_dependency_inventory');
// Reviewed explicit original import/material closure supplies dynamically read
// N05 plan/rules/assets. It is not an execution proof or a directory crawl.
for(const ref of JSON.parse(fs.readFileSync(oldManifest)).runtime)add(ref,ref.record_ref.endsWith('.mjs')?'original_runtime_source':'static_material');
for(const n of ['bindings.json','source-lock.json','original-sources.json','pins.mjs','evidence-direction.txt'])add(join(R,'wholeflow-prompt-overlay-v03',n),'fixed_prompt_material');
const runtimeFiles=[...files.values()].map(({kind,...ref})=>ref).sort((a,b)=>a.record_ref.localeCompare(b.record_ref));
const runtimePath=join(runtime,'runtime-dependencies.json');
if(process.argv.includes('--runtime')){fs.writeFileSync(runtimePath,JSON.stringify({schema_version:'M1-WIRING-RUNTIME-DEPENDENCIES-0.1',strategy:'Bounded static imports plus reviewed explicit original dynamic materials; no execution manifest publication',files:runtimeFiles},null,2)+'\n');console.log(JSON.stringify({runtime_files:runtimeFiles.length}));}
else{
 assert.deepEqual(JSON.parse(fs.readFileSync(runtimePath)).files,runtimeFiles,'Refresh exact runtime inventory before final freeze');add(runtimePath,'runtime_inventory');
 for(const name of ['wiring.test.mjs','boundaries.test.mjs','failures.test.mjs','quality.test.mjs','environment-regression.test.mjs','fixtures.mjs','run-proof.mjs','preserve.mjs','freeze.mjs','plan-scenarios.mjs'])imports(join(here,name),'test_source');
 for(const name of ['README.md','scenarios.json'])add(join(here,name),'documentation');for(const name of ['README.md','API.md','SPEC.md'])add(join(runtime,name),'documentation');
 const {inspectScopeExpectationAlignment}=await import('../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs');const {scopeEvidence}=await import('../wholeflow-observation-wiring-v02/bindings.mjs');
 const refs=scopeEvidence(inspectScopeExpectationAlignment());for(const ref of refs)add(ref,'fixed_prerequisite_reference');
 for(const ref of JSON.parse(fs.readFileSync(join(runtime,'contract.json'))).review_refs)add(ref,'review_material');
 // Exact two historical inputs used by the unchanged O4 authored helper.
 const origin=join(W,'ai-review-evaluations/2026-12-01-basis-mt03-live-v01');
 for(const id of ['E001','E002']){const file=join(origin,'execution/slots/MT03-R1',id+'.result.json');add(file,'historical_fixture_reference');add(JSON.parse(fs.readFileSync(file)).artifacts.output,'historical_fixture_reference');}
 const referenceOnly=ref=>ref.kind==='historical_fixture_reference'||/[/\\](?:proof|full|fixtures|formal-run-[^/\\]+)[/\\]/.test(ref.record_ref)||/[/\\]wholeflow-[^/\\]*actual[^/\\]*[/\\]/.test(ref.record_ref)||/proof|driver-summary|historical|original-red|wholeflow-d02-expectation-alignment-v01/i.test(ref.record_ref)&&ref.kind==='fixed_prerequisite_reference';
 const inventory=[...files.values()].sort((a,b)=>a.record_ref.localeCompare(b.record_ref)).map(({kind,...ref})=>({ref,kind,snapshot:!referenceOnly({...ref,kind})}));
 const scoped=[...new Map(refs.map(ref=>[ref.record_ref,ref])).values()];json(join(here,'prerequisite-closure.json'),{method:'Explicit finite adapters for unchanged D02/P02 parent then reviewed D10/D13/P03 child gate, with original validators executed',files:scoped});
 json(join(here,'inventory.json'),{method:'Static import and material closure, exact finite prerequisite reads, named historical helper inputs; no recursive record-tree or descriptor traversal',runtime_files:runtimeFiles.length,files:inventory.map(i=>i.ref),entries:inventory,snapshot_count:inventory.filter(i=>i.snapshot).length,reference_only_count:inventory.filter(i=>!i.snapshot).length});
 console.log(JSON.stringify({inventory:inventory.length,snapshots:inventory.filter(i=>i.snapshot).length,reference_only:inventory.filter(i=>!i.snapshot).length,prerequisites:scoped.length}));
}
