import fs from 'node:fs';import path from 'node:path';import {R,world,json} from './test-support.mjs';
export async function loadScope(w){
 const refs=JSON.parse(fs.readFileSync(path.join(R,'wholeflow-observation-integration-v02/prerequisite-closure.json'))).files;
 for(const ref of refs){w.put(ref.record_ref,fs.readFileSync(ref.record_ref));w.read(ref);}
 const a='../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
 const parent=await w.load(path.join(R,'wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs'),new Map([[a,w.artifacts]]));
 const deps=await w.load(path.join(R,'wholeflow-scope-expectation-alignment-v01/dependencies.mjs'),new Map([[a,w.artifacts]]));
 const child=await w.load(path.join(R,'wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs'),new Map([[a,w.artifacts],['../wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs',{inspectCheckerAlignment:parent.inspectCheckerAlignment,validateCaseDerivation:parent.validateCaseDerivation}],['./dependencies.mjs',Object.fromEntries(Object.keys(deps).map(k=>[k,deps[k]]))]]));
 return {inspect:child.inspectScopeExpectationAlignment,metadata:JSON.parse(w.bytes(path.join(R,'wholeflow-scope-expectation-alignment-v01/alignment-metadata.json')))};
}
export async function scopeScenario(scenario){const w=world(),s=await loadScope(w),m=s.metadata;
 if(scenario==='missing-checker')w.files.delete(m.cases.D10.next.record_ref);
 if(scenario==='missing-continuity')w.files.delete(m.P03_continuity.record_ref);
 if(scenario==='expanded-approval'){const value=JSON.parse(w.read(m.historical_scoped_confirmation));value.fields.push({json_pointer:'/completion',confirmed_value:true});w.put(m.historical_scoped_confirmation.record_ref,json(value));}
 if(scenario==='fake-derived-plan'){const value=JSON.parse(w.read(m.next_plan));value.cases[0].case_id='FAKE';w.put(m.next_plan.record_ref,json(value));}
 if(scenario==='parent-change'){const parent=JSON.parse(w.bytes(path.join(R,'wholeflow-d02-expectation-alignment-v02/alignment-metadata.json')));w.put(parent.P02_continuity.record_ref,Buffer.from('changed'));}
 let error=null,value=null;try{value=s.inspect();}catch(e){error={message:e.message};}return {error,value};}
