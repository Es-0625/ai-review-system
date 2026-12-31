import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

export const N=path.resolve(import.meta.dirname,'..');
export const W=path.resolve(N,'../../../../..');
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export const jsonBytes=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
export const pin=file=>{const raw=fs.readFileSync(file);return {record_ref:path.resolve(file),sha256:crypto.createHash('sha256').update(raw).digest('hex'),bytes:raw.length};};
export const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
export const save=(file,value)=>{fs.writeFileSync(file,jsonBytes(value),{flag:'wx'});return pin(file);};
export function fixture(){
 const proof=process.env.TASK06_PROOF_DIR;
 if(!proof)throw new Error('Explicit TASK06_PROOF_DIR required');
 const fixtureRoot=path.join(proof,'fixtures');fs.mkdirSync(fixtureRoot,{recursive:true});
 const runDirectory=fs.mkdtempSync(path.join(fixtureRoot,'run-')),recordDirectory=path.join(runDirectory,'runtime-records');
 fs.mkdirSync(recordDirectory);fs.mkdirSync(path.join(runDirectory,'records'));
 const R=path.dirname(N),paths={roots:[W],environmentDirectory:path.join(runDirectory,'environment'),modelDirectory:path.join(runDirectory,'evaluation'),reportDirectory:path.join(runDirectory,'report'),boundDirectory:path.join(runDirectory,'bound'),controlFile:path.join(runDirectory,'probe-control.json'),authorizationFile:path.join(runDirectory,'probe-authorization.json'),evaluationControlFile:path.join(runDirectory,'evaluation-control.json'),evaluationAuthorizationFile:path.join(runDirectory,'evaluation-authorization.json'),formalCore:{root:path.resolve(R,'../..'),planDirectory:path.join(R,'formal-plan-09'),runDirectory:path.join(R,'formal-run-09')}};
 const source=pin(path.join(N,'source-manifest.json')),staticPlan=pin(path.join(N,'prepared-plan.json'));
 const plan=save(path.join(runDirectory,'records','plan-template.json'),{...read(staticPlan.record_ref),meaning_boundary_prepared_plan:staticPlan});
 const initial={schema_version:'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1',action:'pause',authorized:false,permission:null,plan,source_manifest:source,...limits};
 const initialRef=save(path.join(runDirectory,'records','initial-evaluation-control.json'),initial);
 save(paths.evaluationControlFile,initial);
 const coordinates={schema_version:'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1',run_directory:runDirectory,executable:false,preparation_only:true,plan,source_manifest:source,evaluation_initial_control:initialRef,paths,planned_conversations:156,planned_probe_model_turns:0,actual_model_calls:0,...limits};
 const coordinatesRef=save(path.join(runDirectory,'coordinates.json'),coordinates);
 const snapshotRef=save(path.join(recordDirectory,'evaluation-control-original.json'),initial);
 const before={schema_version:'M1-MEANING-EVALUATION-PRESERVATION-0.1',preparation_coordinates:coordinatesRef,control_snapshot:snapshotRef,evaluation_control:pin(paths.evaluationControlFile),plan,source_manifest:source,owned_paths:{run_directory:runDirectory,record_directory:recordDirectory},...limits};
 save(path.join(recordDirectory,'preservation-before.json'),before);
 const active={schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,permission:plan,plan,source_manifest:source};
 const bound={status:'passed',args:{planRef:plan,sourceManifestRef:source,controlFile:paths.evaluationControlFile,directory:paths.modelDirectory},reportDirectory:paths.reportDirectory};
 const activate=()=>{fs.writeFileSync(paths.evaluationControlFile,jsonBytes(active));return bound;};
 const preparation={coordinates_ref:coordinatesRef,coordinates};
 return {fixtureRoot,runDirectory,recordDirectory,paths,source,plan,initial,initialRef,coordinates,coordinatesRef,snapshotRef,before,active,bound,activate,preparation,originalBytes:jsonBytes(initial)};
}
export function runRecords(f){
 f.activate();
 save(path.join(f.recordDirectory,'evaluation-options-v01.json'),{runDirectory:f.runDirectory,preparationRef:f.coordinatesRef,bound:f.bound});
 save(path.join(f.recordDirectory,'readiness-result-v01.json'),{status:'passed_live_evaluation_readiness',preparation:f.coordinatesRef,planned_conversations:156,...limits});
}
export function receipt(f,calls=null){
 fs.mkdirSync(path.join(f.paths.modelDirectory,'records'),{recursive:true});
 const result={schema_version:'M1-WHOLEFLOW-PAIR-RESULT-0.2',status:'incomplete',plan:f.plan,source_manifest:f.source,rows:[{status:'unavailable',actual_model_calls:calls}],actual_model_calls:calls,automatic_retries:0,...limits};
 const artifact=save(path.join(f.paths.modelDirectory,'records','pair-result.json'),result);
 return {evaluation:{result,artifact},actual_model_calls:calls};
}
