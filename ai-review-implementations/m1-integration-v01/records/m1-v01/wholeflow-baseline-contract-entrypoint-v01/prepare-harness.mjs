// Evaluate exact new prepare bytes with allowlisted in-memory dependencies only.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
const here=import.meta.dirname,r=path.dirname(here),hash=b=>createHash('sha256').update(b).digest('hex');
const json=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
const descriptor=file=>{const b=fs.readFileSync(file);return {record_ref:file,sha256:hash(b),bytes:b.length};};

export async function prepareScenario(scenario){
 const base=path.join(here,'fixtures');fs.mkdirSync(base,{recursive:true});
 const owned=fs.mkdtempSync(path.join(base,'prepare-'+scenario+'-')),virtual=path.join(owned,'virtual-records');
 assert.ok(path.relative(base,owned)&&!path.relative(base,owned).startsWith('..'));
 const directory=path.join(virtual,'wholeflow-baseline-contract-actual-v01'),files=new Map(),invocations=[],logs=[];let serial=0;
 const put=(file,b)=>{b=Buffer.from(b);files.set(path.resolve(file),b);return {record_ref:path.resolve(file),sha256:hash(b),bytes:b.length};};
 const load=file=>{const b=fs.readFileSync(file);put(file,b);if(file.startsWith(r+path.sep))put(path.join(virtual,path.relative(r,file)),b);return JSON.parse(b);};
 const loadRef=ref=>{const b=fs.readFileSync(ref.record_ref);assert.equal(hash(b),ref.sha256);assert.equal(b.length,ref.bytes);put(ref.record_ref,b);
  if(ref.record_ref.startsWith(r+path.sep))put(path.join(virtual,path.relative(r,ref.record_ref)),b);return b;};
 const sourcePath=path.join(r,'prepare-baseline-contract-wholeflow-v01.mjs');
 put(sourcePath,fs.readFileSync(sourcePath));
 const executePath=path.join(r,'execute-baseline-contract-wholeflow-v01.mjs');put(path.join(virtual,path.basename(executePath)),fs.readFileSync(executePath));
 const input=load(path.join(r,'wholeflow-input-contract-v02/summary.json'));
 const planned=JSON.parse(loadRef(input.input_contract_candidate));
 const manifestRef=load(path.join(r,'wholeflow-baseline-contract-source-v01/descriptor.json'));
 const manifest=JSON.parse(loadRef(manifestRef));for(const ref of manifest.files)loadRef(ref);
 const localSummary=load(path.join(r,'wholeflow-baseline-contract-proof-v01/summary.json'));
 const proof=JSON.parse(loadRef(localSummary.proof));
 for(const check of [...proof.checks,...proof.additional_boundary_checks]){
  for(const key of ['plan','summary','stdout'])loadRef(check[key]);
  const bound=JSON.parse(files.get(check.plan.record_ref));
  for(const file of Object.keys(bound.source_sha256))if(path.isAbsolute(file)&&!files.has(file))put(file,fs.readFileSync(file));
 }
 for(const file of ['formal-run-09/full-local-proof.json','d07-runtime-observation-v01/selection.json'])load(path.join(r,file));
 const prerequisite=JSON.parse(fs.readFileSync(path.join(r,'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')));
 const adoption={adoptionRef:prerequisite.adoption,prerequisiteRef:descriptor(path.join(r,'wholeflow-policy05-entrypoint-local-v01/adoption-prerequisites.json')),
  boundaryRef:descriptor(path.join(r,'wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs')),
  refs:JSON.parse(fs.readFileSync(prerequisite.adoption.record_ref)).evidence.refs};
 if(scenario==='wrong-r02')put(path.join(virtual,'wholeflow-input-contract-v02/summary.json'),json({...input,R02_confirmations:3}));
 if(scenario==='missing-proof')put(path.join(virtual,'wholeflow-baseline-contract-proof-v01/summary.json'),json({...localSummary,status:'failed'}));
 const readBytes=file=>{const b=files.get(path.resolve(file));assert.ok(b,'Non-allowlisted virtual read: '+file);return Buffer.from(b);};
 const context=vm.createContext({Buffer,process:{argv:['node',sourcePath,'--meaning-adoption',prerequisite.adoption.record_ref]},console:{log:v=>logs.push(v)}});
 const inContext=vm.runInContext('(value)=>JSON.parse(JSON.stringify(value))',context);
 const readArtifact=ref=>{const b=readBytes(ref.record_ref);assert.equal(hash(b),ref.sha256);assert.equal(b.length,ref.bytes);return b;};
 const readPath=file=>{const b=readBytes(file);
  // Runtime source descriptors retain original exact paths, even when the sealed
  // wrapper addresses their virtual aliases. New output descriptors stay virtual.
  const rel=path.relative(virtual,path.resolve(file));
  const canonical=!rel.startsWith('..')&&!path.isAbsolute(rel)&&!file.startsWith(directory+path.sep)?path.join(r,rel):path.resolve(file);
  return inContext({descriptor:{record_ref:canonical,sha256:hash(b),bytes:b.length}});};
 class ArtifactStore{constructor(location){this.location=location;}append(kind,value){return inContext(put(path.join(this.location,String(++serial).padStart(6,'0')+'-'+kind+'.json'),json(value)));}}
 const checkedWrite=file=>{const rel=path.relative(directory,path.resolve(file));assert.ok(rel&&!rel.startsWith('..')&&!path.isAbsolute(rel),'Virtual write must stay in owned run');};
 const modules=new Map([
  ['node:fs',{default:{readFileSync:readBytes,existsSync:file=>files.has(path.resolve(file)),mkdirSync:file=>{assert.equal(file,directory);invocations.push('synthetic_create_directory');},
   writeFileSync(file,bytes,options){checkedWrite(file);assert.equal(options.flag,'wx');assert.equal(files.has(path.resolve(file)),false);put(file,bytes);}}}],
  ['node:assert/strict',{default:assert}],['node:path',{join:path.join,resolve:path.resolve,isAbsolute:path.isAbsolute}],
  ['./general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',{ArtifactStore,readArtifact,readPath}],
  ['./wholeflow-controller-proposal-v10/preflight.mjs',{
   inspectFormalCore:()=>({candidate_sha256:'synthetic-formal-core-check'}),
   inspectSourceManifest:ref=>{assert.deepEqual(JSON.parse(readArtifact(ref)),manifest);for(const file of manifest.files)readArtifact(file);return {files:manifest.files.length};},
   inspectLocalChecks:(ref,source)=>{assert.equal(ref.sha256,localSummary.proof.sha256);assert.equal(source.sha256,manifestRef.sha256);return {checks:8};},
   inspectPlan:ref=>{const p=JSON.parse(readArtifact(ref));assert.equal(p.cases.length,26);assert.deepEqual(p.schedule,planned.schedule);return inContext(p);}}],
  ['./wholeflow-controller-proposal-v14/inspection-worker.mjs',{inspectExecutionAsync:async(args,options)=>{
   invocations.push('synthetic_preflight');assert.equal(options.environmentRequired,false);
   const permission=JSON.parse(readArtifact(args.permissionRef));assert.equal(permission.budget_mode,'record_only');assert.equal(permission.whole_execution_deadline_ms,null);assert.equal(permission.automatic_retries,0);
   assert.equal(args.sourceManifestRef.sha256,manifestRef.sha256);assert.equal(args.localProofRef.sha256,localSummary.proof.sha256);
   return inContext({status:'passed',synthetic_only:true});}}],
  ['./wholeflow-dispatch-proposal-v01/runtime.mjs',{verifyRuntimeSelection:async value=>{invocations.push('synthetic_runtime_selection');return inContext(value);}}],
  ['./wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs',{inspectMeaningAdoption:async value=>{
   assert.equal(value,prerequisite.adoption.record_ref);invocations.push('synthetic_adoption_verification');return inContext(adoption);}}],
 ]);
 const module=new vm.SourceTextModule(fs.readFileSync(sourcePath,'utf8'),{context,identifier:sourcePath,
  initializeImportMeta(meta){meta.filename=sourcePath;meta.dirname=virtual;},importModuleDynamically(){throw new Error('Dynamic imports forbidden');}});
 const imports=[];await module.link(specifier=>{assert.ok(modules.has(specifier),'Non-allowlisted import: '+specifier);imports.push(specifier);const exports=modules.get(specifier);
  return new vm.SyntheticModule(Object.keys(exports),function(){for(const [key,value]of Object.entries(exports))this.setExport(key,value);},{context});});
 let error=null;try{await module.evaluate();}catch(caught){error={name:caught.name,message:caught.message};}
 const saved=files.get(path.join(directory,'coordinates.json')),coordinates=saved?JSON.parse(saved):null;
 const snapshots=[];
 for(const [file,b]of files)if(file.startsWith(directory+path.sep)){
  const dest=path.join(owned,'captured',path.relative(directory,file));assert.ok(!path.relative(owned,dest).startsWith('..'));
  fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,b,{flag:'wx'});snapshots.push({saved_path:dest,sha256:hash(b),bytes:b.length});
 }
 const result={scenario:'prepare-'+scenario,harness:'sealed_prepare',source:descriptor(sourcePath),error,invocations,imports,coordinates,logs,snapshots,
  exact_source_executed_without_rewriting:true,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0,real_runtime_modules_loaded:0,real_actual_folder_created:false,
  prepared_plan:coordinates?JSON.parse(readArtifact(coordinates.args.planRef)):null,original_schedule:planned.schedule};
 fs.writeFileSync(path.join(owned,'scenario-result.json'),json(result),{flag:'wx'});return result;
}
