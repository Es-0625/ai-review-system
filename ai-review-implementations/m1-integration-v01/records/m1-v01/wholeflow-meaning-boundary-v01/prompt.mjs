import path from 'node:path';
import {sumRoleCalls} from '../wholeflow-attribution-preflight-v01/accounting.mjs';import assert from 'node:assert/strict';
import {ArtifactStore,readArtifact} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {createAttributionPromptFactory} from './attribution-factory.mjs';
export function createPromptOverlayFactory(options){
 const base=createAttributionPromptFactory(options),store=new ArtifactStore(path.join(options.attributionDirectory,'integration-records'));let final=null;
 function finishAttribution(originalFactoryRef,promptSummaryRef){
  if(final)return structuredClone(final);
  const rawRef=base.finishAttribution(),raw=JSON.parse(readArtifact(rawRef,{roots:options.roots}));
  const original=JSON.parse(readArtifact(originalFactoryRef,{roots:options.roots}));
  const wanted=original.roles.filter(r=>r.invoked&&r.role.startsWith('f01_'));
  assert.equal(wanted.length,raw.entries.length);
  const passed=raw.entries.every(x=>x.status==='passed')&&(raw.status==='passed'||!wanted.length);
  final=store.append('integration-summary',{schema_version:'F01-ATTRIBUTION-INTEGRATED-SUMMARY-0.1',status:passed?'passed':'unavailable',
   original_factory:originalFactoryRef,prompt_summary:promptSummaryRef,raw_summary:rawRef,entries:raw.entries,actual_model_calls:sumRoleCalls(raw.entries),
   actual_execution_authority:false,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false});
  return structuredClone(final);
 }
 return {...base,finishAttribution};
}
