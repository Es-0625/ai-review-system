import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join} from 'node:path';
import {readArtifact,sha256,EvidenceError} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {directory,originalRoot,originals,targetRoles,unchangedRoles,marker,freeze,fullInstructions} from './materials.mjs';
import {BINDINGS,SOURCE_LOCK} from './pins.mjs';

const pinsBytes=readFileSync(new URL('./pins.mjs',import.meta.url));
const pinsRef={record_ref:join(directory,'pins.mjs'),sha256:sha256(pinsBytes),bytes:pinsBytes.length};
export const refFor=(path,bytes)=>({record_ref:path,sha256:sha256(bytes),bytes:bytes.length});
export const json=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
export const uniqueRefs=refs=>{const seen=new Map();for(const ref of refs){const old=seen.get(ref.record_ref);if(old)assert.deepEqual(old,ref,'Consumed artifact changed during inspection');else seen.set(ref.record_ref,ref);}return [...seen.values()];};
export function inspectPromptBindings(){
 const roots=[originalRoot],consumed=[];
 const get=ref=>{const b=readArtifact(ref,{roots});consumed.push(ref);return b;};
 const bindings=JSON.parse(get(BINDINGS)),lock=JSON.parse(get(SOURCE_LOCK));get(pinsRef);
 assert.equal(bindings.schema_version,'M1-PROMPT-OVERLAY-BINDINGS-0.1');assert.equal(lock.schema_version,'M1-PROMPT-OVERLAY-SOURCES-0.1');
 assert.deepEqual(Object.keys(bindings.roles),targetRoles);assert.deepEqual(bindings.unchanged_roles,unchangedRoles);
 for(const ref of lock.sources)get(ref);
 const block=get(bindings.overlay).toString('utf8');assert.equal(block.split(marker).length-1,1);assert.equal(sha256(block),bindings.overlay.sha256);
 const values=originals();
 for(const role of targetRoles){
  const binding=bindings.roles[role],value=values[role],schema=JSON.stringify(value.outputSchema,null,2),effective=value.system+'\n\n'+block;
  assert.equal(binding.arm,role.startsWith('baseline_')?'baseline':'candidate');assert.equal(value.system.includes(marker),false);
  assert.equal(sha256(value.system),binding.original_system_sha256,'Original system changed');assert.equal(sha256(schema),binding.schema_sha256,'Original schema changed');
  assert.equal(sha256(effective),binding.effective_system_sha256);assert.equal(sha256(fullInstructions(effective,value.outputSchema)),binding.full_instructions_sha256);
  assert.equal(binding.overlay_sha256,bindings.overlay.sha256);for(const ref of binding.materials)get(ref);
 }
 return freeze({status:'passed',bindingRef:BINDINGS,sourceLockRef:SOURCE_LOCK,bindings,block,consumed_refs:uniqueRefs(consumed)});
}
export function validateContext(context){
 assert.ok([...targetRoles,...unchangedRoles].includes(context?.role),'Unknown wholeflow model role');assert.ok(['candidate','baseline'].includes(context.arm),'Unknown arm');
 assert.ok(context.arm==='candidate'?!context.role.startsWith('baseline_'):!context.role.startsWith('f01_')&&!context.role.startsWith('n05_'),'Role belongs to a different comparison arm');
 if('index' in context)assert.ok(Number.isSafeInteger(context.index)&&context.index>0);
 assert.ok(context.turn_index==null||Number.isSafeInteger(context.turn_index)&&context.turn_index>=0);assert.ok(context.turn_id==null||typeof context.turn_id==='string');
}
export function snapshotRequest(args,role,inspection){
 assert.ok(args?.inputBytes instanceof Uint8Array,'Exact input bytes required');const input=Buffer.from(args.inputBytes);
 assert.equal(sha256(input),args.input_sha256,'Input hash mismatch');assert.equal(typeof args.system,'string');assert.ok(args.outputSchema&&typeof args.outputSchema==='object'&&!Array.isArray(args.outputSchema));
 const schemaText=JSON.stringify(args.outputSchema,null,2),schema=JSON.parse(schemaText);assert.equal(JSON.stringify(schema,null,2),schemaText,'Schema serialization cannot change after snapshot');
 const binding=inspection.bindings.roles[role];if(binding){assert.equal(sha256(args.system),binding.original_system_sha256,'Original system mismatch or duplicate overlay');assert.equal(sha256(schemaText),binding.schema_sha256,'Original schema mismatch');}
 const effective=binding?args.system+'\n\n'+inspection.block:args.system,full=fullInstructions(effective,schema);
 if(binding){assert.equal(sha256(effective),binding.effective_system_sha256);assert.equal(sha256(full),binding.full_instructions_sha256);}
 return {input,system:args.system,schema:schemaText,effective,full,overlay_applied:!!binding,
  outgoing:{inputBytes:input,input_sha256:args.input_sha256,system:effective,outputSchema:freeze(schema),signal:args.signal,onEvent:args.onEvent}};
}
export function problem(error){return {status:error?.status==='unavailable'?'unavailable':'failed',code:error?.code??'PROMPT_OVERLAY_INVALID',message:error?.message??String(error)};}
export function blocking(message,cause,response){const error=new EvidenceError(message,cause?.status==='unavailable'?'unavailable':'failed','PROMPT_OVERLAY_BLOCKED');error.cause=cause;if(response)error.response=response;return error;}

// The writer and reader share this one diagnostic precedence. Factory failures
// contribute failed states; an unavailable role remains unavailable in a mix.
export function deriveSummaryStatus(entryStates,factoryFailures){
 assert.ok(Array.isArray(entryStates)&&Array.isArray(factoryFailures));
 const states=[...entryStates,...factoryFailures.map(()=>'failed')];
 for(const state of states)assert.ok(['unavailable','failed','not_run','passed'].includes(state),'Unknown summary entry status');
 if(states.includes('unavailable'))return 'unavailable';
 if(states.includes('failed'))return 'failed';
 if(!states.length||states.includes('not_run'))return 'not_run';
 return 'passed';
}
