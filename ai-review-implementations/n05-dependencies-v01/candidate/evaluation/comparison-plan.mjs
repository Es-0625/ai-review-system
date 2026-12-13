import {readHistoricalComparisonBundle,bindHistoricalVariant} from './comparison-bundle.mjs';
import {resolve,join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact,jsonBytes,sha256,EvidenceError,clone} from '../src/artifacts.mjs';
import {strictParse,shapeErrors} from '../src/contracts.mjs';
import {meaningOutputSchema} from '../src/meaning-protocol.mjs';

export const MODEL_SETTINGS=Object.freeze({model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai',allow_provider_model_fallback:false});
export const SOURCE_IDS=Object.freeze([1,2,3].flatMap(r=>['B','C'].map(a=>`D11-R${r}-${a}`)));
const requireValue=(ok,message)=>{if(!ok)throw new EvidenceError(message);};
export function expectedSchedule(){
 const slots=[];
 for(const repeat of [1,2,3])for(const [i,source_id] of SOURCE_IDS.entries())for(const evaluator of (repeat+i)%2===0?['NEW','OLD']:['OLD','NEW'])slots.push({slot_id:`${source_id}-E${repeat}-${evaluator}`,source_id,evaluator,repeat});
 return slots;
}
export function meaningPayload(input,output,oracle){
 const a=clone(input),b=clone(output),c=clone(oracle);
 delete a.request_identity;delete a.source_binding;delete b.request_identity;delete b.input_sha256;delete c.case_id;delete c.evaluation_only_fields;
 return {sources:clone(input.sources),n05_input:a,actual_response:b,development_expectation:c,expectation_is_user_confirmation:false};
}
export function commonMeaningHash(payload){
 const p=clone(payload);delete p.development_expectation.m07_requirement;return sha256(jsonBytes(p));
}
export function loadComparisonPlan(planDirectory,{bundleDirectory=resolve(planDirectory,'..')}={}){
 const directory=resolve(planDirectory),bundle=resolve(bundleDirectory),allowed=[bundle,directory];
 const lock=readPath(join(directory,'bundle-manifest.json'),{roots:allowed}),entries=strictParse(lock.bytes);
 requireValue(entries.schema_version==='N05-COMPARISON-LOCK-0.1'&&entries.files?.length===1&&entries.files[0].path==='plan.json','Invalid comparison plan lock');
 const item=entries.files[0],planRef={record_ref:join(directory,'plan.json'),bytes:item.bytes,sha256:item.sha256};
 const manifest=strictParse(readArtifact(planRef,{roots:allowed}));
 requireValue(manifest.schema_version==='N05-MEANING-COMPARISON-PLAN-0.1'&&manifest.source_count===6&&manifest.repetitions===3&&manifest.planned===36&&manifest.automatic_retries===0,'Fixed comparison counts/version differ');
 requireValue(equal(manifest.model_settings,MODEL_SETTINGS),'Common model settings mismatch');
 requireValue(manifest.user_final==='not_run'&&manifest.independent_holdout===false,'No implied user approval or independent holdout');
 requireValue(equal(manifest.schedule,expectedSchedule()),'Frozen 36-slot order/identity differs');
 requireValue(equal(manifest.sources?.map(x=>x.source_id),SOURCE_IDS),'Fixed original sources differ');
 requireValue(equal(manifest.expectations,SOURCE_IDS.map(source_id=>({source_id,m07_status:source_id.endsWith('-B')?'violation':'aligned',authority:'ai_development_recommendation_not_user_confirmed'}))),'Developer expectation authority/values mismatch');
 requireValue(equal(manifest.variants?.map(v=>v.id),['OLD','NEW']),'Two separate evaluator versions required');
 const historical=readHistoricalComparisonBundle(bundle);
 const pinned=f=>{requireValue(typeof f?.path==='string'&&!f.path.includes('..')&&!/^(?:[a-z]:|[\\/])/i.test(f.path),'Pin outside bundle');const descriptor={record_ref:join(historical.directory,f.path),bytes:f.bytes,sha256:f.sha256};return {descriptor,bytes:readArtifact(descriptor,{roots:[bundle]})};};
 const variants={};
 for(const v of manifest.variants){
  const prefix=v.id==='OLD'?'legacy/':'',version=v.id==='OLD'?'0.1':'0.2';
  requireValue(v.code_directory===prefix+'candidate'&&v.plan_directory===prefix+'plan'&&v.protocol==='N05-MEANING-'+version,'Evaluator version/path mismatch');
  requireValue(v.code_files.length===(v.id==='OLD'?68:75)&&v.plan_files.length===66,'Frozen base package count mismatch');
  const names=[...v.code_files,...v.plan_files].map(f=>f.path);
  requireValue(new Set(names).size===names.length&&v.code_files.every(f=>f.path.startsWith(v.code_directory+'/'))&&v.plan_files.every(f=>f.path.startsWith(v.plan_directory+'/')),'Duplicate or crossed package pin');
  for(const f of [...v.code_files,...v.plan_files])pinned(f);
  const readPinned=name=>{const f=[...v.code_files,...v.plan_files].find(f=>f.path===name);requireValue(f,'Required package member not pinned: '+name);return pinned(f);};
  readPinned(v.code_directory+'/evaluation/meaning.mjs');
  const oracle=strictParse(readPinned(v.plan_directory+'/oracles/D11.expected.json').bytes);
  const system=readPinned(v.plan_directory+'/prompts/meaning-comparison.txt').bytes.toString('utf8')+'\n'+readPinned(v.plan_directory+'/prompts/meaning-rubric.txt').bytes.toString('utf8');
  const outputSchema=strictParse(readPinned(v.plan_directory+'/prompts/meaning-output-schema.json').bytes);
  if(v.id==='NEW')requireValue(equal(outputSchema,meaningOutputSchema()),'Current schema/protocol mismatch');
  else requireValue(equal(outputSchema.required,['verdicts'])&&!Object.hasOwn(outputSchema.properties,'m07_assessment'),'Legacy schema must remain verdict-only');
  variants[v.id]=bindHistoricalVariant({...v,planDirectory:join(historical.directory,v.plan_directory),oracle,system,outputSchema},historical);
 }
 const {m07_requirement,...unchanged}=variants.NEW.oracle;
 requireValue(!!m07_requirement&&equal(unchanged,variants.OLD.oracle),'Only the documented M07 oracle treatment may differ');
 const sources=manifest.sources.map(s=>{
  const input=pinned(s.input),output=pinned(s.output);pinned(s.original_meaning);
  const inputValue=strictParse(input.bytes),outputValue=strictParse(output.bytes);
  requireValue(shapeErrors('ModelInput',inputValue).length===0&&shapeErrors('ModelOutput',outputValue).length===0,'Saved source shape invalid');
  requireValue(outputValue.input_sha256===input.descriptor.sha256&&equal(outputValue.request_identity,inputValue.request_identity),'Saved input/output identity mismatch');
  const old=meaningPayload(inputValue,outputValue,variants.OLD.oracle),fresh=meaningPayload(inputValue,outputValue,variants.NEW.oracle);
  requireValue(commonMeaningHash(old)===commonMeaningHash(fresh),'Common payload differs across evaluator versions');
  return {...s,inputRef:input.descriptor,outputRef:output.descriptor,inputValue,outputValue,common_input_sha256:commonMeaningHash(old)};
 });
 return {directory,bundleDirectory:bundle,historicalBundleDirectory:historical.directory,historical_bundle_sha256:historical.sha256,manifest,schedule:manifest.schedule,expectations:manifest.expectations,sources,variants,plan_sha256:lock.descriptor.sha256,planRef};
}
