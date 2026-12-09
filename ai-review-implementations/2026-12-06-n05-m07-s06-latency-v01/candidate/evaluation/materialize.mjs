import {mkdirSync,readFileSync} from 'node:fs';
import {resolve,dirname,join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {ArtifactStore as F01Store} from '../vendor/f01/artifacts.mjs';
import {createWorkflow} from '../vendor/f01/workflow.mjs';
import {ArtifactStore,jsonBytes,clone,readPath} from '../src/artifacts.mjs';
import {VERSIONS,strictParse} from '../src/contracts.mjs';

export async function materializeCase({caseId,planDirectory,directory}){
 const plan=resolve(planDirectory),root=resolve(directory);
 const manifestPlan=strictParse(readFileSync(join(plan,'evaluation-manifest.json')));
 const entry=manifestPlan.dataset.files.find(x=>x.case_id===caseId);
 if(!entry||!/^D[0-9]{2}$/.test(caseId))throw new Error('Unknown fixed evaluation case');
 const source=readPath(join(plan,entry.fixture),{roots:[plan]});
 const fixture=strictParse(source.bytes);
 if(fixture.record_kind!=='illustrative'||fixture.origin!=='hand_authored_development_fixture_not_a_model_result')throw new Error('Fixture origin must be explicit');
 mkdirSync(dirname(root),{recursive:true});mkdirSync(root); // never reuse incomplete original materialization
 const store=new ArtifactStore(join(root,'source'));
 const preparation=store.append('fixture-origin',{kind:'local_fixture',fixture:source.descriptor,actual_model_calls:0,source:'hand_authored_development_not_model_results',case_id:caseId});
 const {input,output}=fixture;
 const original=await createWorkflow({
  store:new F01Store(join(root,'f01')),
  model:async()=>({outputBytes:jsonBytes(output),transport:{kind:'local_fixture',actual_model_call:false,source_ref:preparation}}),
  runtimeProvider:async()=>({runtime:clone(input.runtime),mandatory_limits:false,record_ref:preparation.record_ref,control_sources:[]})
 }).process(jsonBytes(input));
 if(original.kind!=='model_output'||original.report?.adoption?.accepted!==true||!original.handoff_packet?.eligible)throw new Error('Local F01 acceptance failed: '+JSON.stringify(original.report??original.inputReport));
 const auth=store.append('authorization',{schema_version:'N05-AUTHORIZATION-0.1',request_id:input.request_id,revision:original.state.revision,next_review:true,mode:'local_replay',source:'local_fixture',source_ref:preparation});
 const currentControl={revision:original.state.revision,control:'none',pending_change:false,pending_block:false,next_review_authorized:true,authorization_ref:auth,observed_at:new Date().toISOString(),input_status:'complete',budget:{mode:'record_only',status:'not_applicable',policy_ref:null}};
 const manifest={schema_version:'N05-RECEIVE-0.1',request_identity:{request_id:input.request_id,turn_id:input.turn_id,accepted_revision:original.state.revision,run_id:'N05-P3-'+randomUUID()},versions:clone(VERSIONS),f01_handoff:original.artifacts.handoffPacket,f01_artifacts:{input:original.artifacts.input,output:original.artifacts.output,model_report:original.artifacts.modelReport,acceptance:original.artifacts.acceptance,state:original.artifacts.state},review_evidence:{ai_request:null,ai_response:null,user_final:null},current_control:clone(currentControl)};
 return {manifest,currentControl,roots:[root],source_refs:[source.descriptor,preparation],fixture_origin:'hand_authored_development_not_model_results',actual_model_calls:0,original,root};
}

