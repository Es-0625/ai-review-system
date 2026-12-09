import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join,resolve} from 'node:path';
import {randomUUID} from 'node:crypto';
import {ArtifactStore,readPath,readArtifact,sha256,aggregate,makeCheck} from '../src/artifacts.mjs';
import {VERSIONS,shapeErrors} from '../src/contracts.mjs';
import {receive,buildModelInput} from '../src/intake.mjs';
const root=fileURLToPath(new URL('../../',import.meta.url));
const originalRoot=resolve(root,'../../ai-review-evaluations/2026-12-01-basis-mt03-live-v01');
const store=new ArtifactStore(join(root,'records','compatibility',randomUUID())),results=[],baseline=[];
for(const repetition of ['R1','R3']){
 const path=join(originalRoot,'execution','slots','MT03-'+repetition,'E002.result.json');
 const raw=readPath(path,{roots:[originalRoot]});baseline.push(raw.descriptor);const past=JSON.parse(raw.bytes);
 const evidence=past.report.review_evidence;
 const auth=store.append('local-inspection-only',{schema_version:'N05-AUTHORIZATION-0.1',request_id:past.input.request_id,revision:past.state.revision,next_review:true,mode:'local_replay',source:'read-only compatibility fixture; not user authorization for a model run'});
 const control={revision:past.state.revision,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:auth,observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 const manifest={schema_version:'N05-RECEIVE-0.1',request_identity:{request_id:past.input.request_id,turn_id:past.input.turn_id,accepted_revision:past.state.revision,run_id:'COMPAT-'+repetition+'-'+randomUUID()},versions:VERSIONS,f01_handoff:past.artifacts.handoffPacket,f01_artifacts:{input:past.artifacts.input,output:past.artifacts.output,model_report:past.artifacts.modelReport,acceptance:past.artifacts.acceptance,state:past.artifacts.state},review_evidence:{ai_request:evidence?.request_record??null,ai_response:evidence?.response_record??null,user_final:null},current_control:control};
 const refs=[manifest.f01_handoff,...Object.values(manifest.f01_artifacts),...Object.values(manifest.review_evidence).filter(Boolean)];
 const acceptance=JSON.parse(readArtifact(manifest.f01_artifacts.acceptance,{roots:[originalRoot]}));
 refs.push(readPath(acceptance.checker_ref,{roots:[originalRoot]}).descriptor);
 for(const d of refs){readArtifact(d,{roots:[originalRoot]});baseline.push(d);}
 const manifestRef=store.append('receive-'+repetition.toLowerCase(),manifest);
 const result=await receive({manifest,roots:[originalRoot,store.directory],currentControl:control});
 const gateRef=store.append('gate-'+repetition.toLowerCase(),makeCheck(manifest.request_identity,'gate','admission',result.rows,[manifestRef,...result.subjects]));
 const payload=aggregate(result.rows)==='passed'?buildModelInput(result.bundle,gateRef):null;
 const payloadRef=payload?store.append('input-'+repetition.toLowerCase(),payload):null;
 const shape=payload?shapeErrors('ModelInput',payload):null;
 results.push({case:'MT03-'+repetition,status:aggregate(result.rows),rows:result.rows.map(({check_id,status,reason})=>({check_id,status,reason})),gate:gateRef,model_input:payloadRef,input_shape_errors:shape,base_revision:past.input.base_revision,accepted_revision:past.state.revision,initial_intake:result.bundle?.initial_intake??null,upstream_ai:result.bundle?.upstream_review?.ai.status??null,non_ascii_ids:payload?.source_id_map.filter(x=>/[^\x00-\x7f]/.test(x.original_id))??[],actual_model_calls:0,n05_output_created:false});
}
const preserved=baseline.every(d=>{const b=readFileSync(d.record_ref);return b.length===d.bytes&&sha256(b)===d.sha256;});
const saved=store.append('compatibility-result',{kind:'read_only_compatibility',actual_model_calls:0,original_files_unchanged:preserved,baseline,results});
console.log(JSON.stringify({record:saved,original_files_unchanged:preserved,results:results.map(({case:c,status,input_shape_errors,initial_intake,upstream_ai,non_ascii_ids})=>({case:c,status,input_shape_errors,initial_intake,upstream_ai,non_ascii_ids}))},null,2));
process.exitCode=preserved&&results.every(r=>r.status==='passed'&&r.input_shape_errors.length===0)?0:1;
