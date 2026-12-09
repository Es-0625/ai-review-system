import {resolve,join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact,EvidenceError,jsonBytes,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT,PROTOCOL,loadAssets} from '../v03/contracts.mjs';
import {MODEL_SETTINGS,SOURCE_IDS} from '../evaluation/comparison-plan.mjs';
export {ROOT,PROTOCOL};
export const requireValue=(ok,message,status='failed')=>{if(!ok)throw new EvidenceError(message,status);};
export const readJSON=(ref,roots=[ROOT])=>strictParse(readArtifact(ref,{roots}));
const LOCK_HASH='38746f9471d35aafd667756dbae5cdb732b6ac92f37b51d2f4ac478d15d78f2e';
export function loadControllerPlan(planDirectory=join(ROOT,'controller-plan-v03')){
 const directory=resolve(planDirectory),lock=readPath(join(directory,'bundle-manifest.json'),{roots:[ROOT]});
 requireValue(lock.descriptor.sha256===LOCK_HASH,'Pinned M07 controller plan lock changed');
 const entries=strictParse(lock.bytes);requireValue(entries.schema_version==='N05-M07-CONTROLLER-LOCK-0.3'&&entries.files.length===1&&entries.files[0].path==='plan.json','Controller lock shape differs');
 const item=entries.files[0],planRef={record_ref:join(directory,item.path),sha256:item.sha256,bytes:item.bytes},manifest=readJSON(planRef);
 const pinned=p=>{requireValue(typeof p?.path==='string'&&!p.path.includes('..')&&!/^(?:[a-z]:|[\\/])/i.test(p.path),'Controller pin escapes bundle');const descriptor={record_ref:join(ROOT,p.path),sha256:p.sha256,bytes:p.bytes};return {descriptor,bytes:readArtifact(descriptor,{roots:[ROOT]})};};
 requireValue(manifest.schema_version==='N05-M07-CONTROLLER-PLAN-0.3'&&manifest.criteria_version===PROTOCOL.criteria&&manifest.protocol==='m07-0.3','Controller protocol differs');
 requireValue(manifest.planned===6&&manifest.repetitions===1&&manifest.automatic_retries===0&&manifest.generation_model_calls===0&&manifest.live_evaluation_authorized===false&&manifest.user_final==='not_run'&&manifest.other_checks_status==='not_run','Controller count/authority scope differs');
 requireValue(equal(manifest.model_settings,MODEL_SETTINGS)&&equal(manifest.sources.map(s=>s.source_id),SOURCE_IDS),'Controller model/source order differs');
 requireValue(equal(manifest.schedule,SOURCE_IDS.map(id=>({slot_id:`${id}-M07-V03`,source_id:id,evaluator:'M07-V03',repeat:1}))),'Controller fixed six-slot schedule differs');
 const assets=Object.fromEntries(Object.entries(manifest.assets).map(([k,v])=>[k,pinned(v).descriptor]));
 requireValue(equal(assets.output_schema,loadAssets().output_schema),'Controller must reuse current authoritative 0.3 schema');
 const prompt_text=Object.fromEntries(['meaning_prompt','rubric'].map(k=>[k,new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(assets[k],{roots:[ROOT]}))]));
 const sources=manifest.sources.map(s=>{const input=pinned(s.input),output=pinned(s.output);return {...s,inputRef:input.descriptor,outputRef:output.descriptor,inputValue:strictParse(input.bytes),outputValue:strictParse(output.bytes)};});
 const fixture=pinned(manifest.fixture).descriptor;for(const sample of manifest.local_samples)pinned(sample.answer);
 return {directory,manifest,planRef,plan_sha256:lock.descriptor.sha256,schedule:manifest.schedule,sources,assets,prompt_text,system:prompt_text.meaning_prompt+'\n'+prompt_text.rubric,outputSchema:readJSON(assets.output_schema),fixture};
}
export function controllerPayload(source){return {schema_version:'N05-M07-CONTROLLER-PAYLOAD-0.3',criteria_version:PROTOCOL.criteria,source_input_sha256:source.inputRef.sha256,source_output_sha256:source.outputRef.sha256,input:readJSON(source.inputRef),output:readJSON(source.outputRef)};}
export const payloadBytes=source=>jsonBytes(controllerPayload(source));
export const instructionsFor=plan=>plan.system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(plan.outputSchema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
export const payloadHash=source=>sha256(payloadBytes(source));
