import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import {ROOT,DEFAULT_MATERIALS,hash,bytes,read,descriptor,verifyPin,freeze} from './core.mjs';
import {attachMeaningPolicy,stripMeaningPolicy,validateMeaningPolicyRequest,renderMeaningPolicy} from './meaning-judgment-policy.mjs';
const MANIFEST_SHA='9ef8a2a55f8beb1615b9b60e27df27d25622edfc2e926da1cb6ff9bc4e4bc29b';
const STAGE=path.resolve(ROOT,'../wholeflow-f01-stage-contract-v01');
export function plannedRows(){return ['calibration','generation'].flatMap(phase=>Array.from({length:3},(_,r)=>Array.from({length:phase==='calibration'?10:9},(_,i)=>{const case_id=(phase==='calibration'?'AC':'AG')+String(i+1).padStart(2,'0');return {observation_id:`${case_id}-R${r+1}`,phase,case_id,repeat:r+1,logical_meaning_slot_id:case_id,role_count:phase==='calibration'?1:2,planned_status:'not_run'};})).flat());}
export async function loadMaterials({materialsDirectory=DEFAULT_MATERIALS,additionalSourcePins=[]}={}){
 const directory=path.resolve(materialsDirectory),parent=path.dirname(directory),descriptorFile=path.join(parent,'freeze-descriptor-v01.json');
 const manifestFile=path.join(directory,'frozen-manifest.json'),manifestRaw=fs.readFileSync(manifestFile);
 const freezeDescriptor=read(descriptorFile);assert.equal(freezeDescriptor.sha256,MANIFEST_SHA);assert.equal(freezeDescriptor.path,'regression-v01/frozen-manifest.json');assert.equal(hash(manifestRaw),MANIFEST_SHA,'Frozen manifest changed');assert.equal(manifestRaw.length,freezeDescriptor.bytes);
 const manifest=JSON.parse(manifestRaw);assert.equal(manifest.files.length,64);assert.equal(manifest.path_base,'parent of regression-v01');
 const pins=[descriptor(descriptorFile),descriptor(manifestFile)];
 for(const d of manifest.files){const file=path.resolve(parent,d.path);assert.ok(!path.relative(parent,file).startsWith('..'),'Manifest escapes frozen parent');pins.push({record_ref:file,sha256:d.sha256,bytes:d.bytes});}
 pins.forEach(verifyPin);
 const sourcePins=read(path.join(directory,'source-pins.json'));pins.push(...Object.values(sourcePins));
 // The frozen existing manifest also covers data files read by imported modules.
 verifyPin(sourcePins.active_source_manifest);pins.push(...read(sourcePins.active_source_manifest.record_ref).files);
 const dependencyFile=path.join(ROOT,'dependency-pins.json');pins.push(descriptor(dependencyFile));
 const dependencies=read(dependencyFile);assert.equal(dependencies.schema_version,'F01-REGRESSION-DEPENDENCIES-0.1');assert.ok(dependencies.files.length>=58);
 pins.push(...dependencies.files.map(d=>({record_ref:path.resolve(ROOT,d.path),sha256:d.sha256,bytes:d.bytes})),...structuredClone(additionalSourcePins));
 // Pin our implementation at run start as well as the persistent dependency lock.
 for(const name of ['index.mjs','core.mjs','materials.mjs','assessment.mjs','report.mjs','authority.mjs','transport.mjs','host-assessment.mjs','cli.mjs','attribute-policy.mjs','attribute-policy.json','attribute-schema.json','ATTRIBUTE-STATES.md','meaning-judgment-policy.mjs','meaning-judgment-policy.json','MEANING-JUDGMENT.md'])pins.push(descriptor(path.join(ROOT,name)));
 pins.forEach(verifyPin);
 const [{prepareLocalBundle,verifyLocalBundle,buildGenerationRequest},{makeReviewRequest,validateReviewResponse,meaningSchema},{validateInput,validateModelOutput},{preparePrompt},{fullInstructions}]=await Promise.all([
  import('../wholeflow-f01-stage-contract-v01/index.mjs'),import('../wholeflow-f01-stage-contract-v01/meaning.mjs'),import('../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs'),import('../wholeflow-f01-attribution-diagnostics-v01/prompt.mjs'),import('../wholeflow-stage-evaluation-v01/prompt-overlay/materials.mjs')]);
 const bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});
 const verify=()=>{pins.forEach(verifyPin);verifyLocalBundle(bundle);};verify();
 const schedule=read(path.join(directory,'schedule.json')),expectations=read(path.join(directory,'checker-expectations.json')),plan=read(path.join(directory,'plan.json'));
 assert.deepEqual(schedule.rows,plannedRows());assert.equal(schedule.dispatches.length,84);assert.equal(plan.execution_authority,false);assert.equal(expectations.model_visible,false);
 const plannedDispatches=schedule.rows.flatMap(row=>(row.phase==='calibration'?['meaning']:['generation','meaning']).map(name=>({dispatch_id:`${row.observation_id}-${name==='generation'?'generate':name}`,observation_id:row.observation_id,role:`f01_${name}`})));
 assert.deepEqual(schedule.dispatches.map(({dispatch_id,observation_id,role})=>({dispatch_id,observation_id,role})),plannedDispatches);
 const systems={},schemas={},schemaBytes={};for(const name of ['generation','meaning']){systems[name]=fs.readFileSync(path.join(directory,`materials/${name}-system.txt`),'utf8');schemaBytes[name]=fs.readFileSync(path.join(directory,`materials/${name}-schema.json`));schemas[name]=JSON.parse(schemaBytes[name]);}
 const readBytes=relative=>{verify();return fs.readFileSync(path.join(directory,relative));};
 const prepare=(role,inputBytes)=>{
  verify();const name=role==='f01_generation'?'generation':'meaning';
  const original=name==='generation'?buildGenerationRequest({inputBytes,bundle}).instructions:fs.readFileSync(path.join(STAGE,'prompts/meaning.txt'),'utf8');
  const outputSchema=name==='generation'?buildGenerationRequest({inputBytes,bundle}).output_schema:meaningSchema;
  const p=preparePrompt({role,request:{inputBytes,input_sha256:hash(inputBytes),system:original,outputSchema}}).request;
  assert.equal(p.system,systems[name],'Prepared system differs from frozen material');assert.deepEqual(p.outputSchema,schemas[name]);assert.deepEqual(bytes(p.outputSchema),schemaBytes[name]);
  if(name==='meaning')validateMeaningPolicyRequest(JSON.parse(inputBytes));
  return {system:name==='meaning'?p.system+'\n\n'+renderMeaningPolicy():p.system,outputSchema:p.outputSchema,inputBytes:Buffer.from(inputBytes)};
 };
 return {directory,pins:freeze(pins),manifest_sha256:MANIFEST_SHA,schedule:freeze(schedule),expectations:freeze(expectations),bundle,verify,readBytes,prepare,fullInstructions,validateInput,validateModelOutput,makeReviewRequest:(...args)=>attachMeaningPolicy(makeReviewRequest(...args)),baseReviewRequest:stripMeaningPolicy,validateReviewResponse:(request,response)=>{validateMeaningPolicyRequest(request);return validateReviewResponse(request,response);}};
}
