import {mkdirSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,makeCheck,jsonBytes,aggregate} from '../src/artifacts.mjs';
import {shapeErrors} from '../src/contracts.mjs';
import {materializeCase} from '../evaluation/materialize.mjs';
import {receive,buildModelInput} from '../src/intake.mjs';
import {ROOT,loadControllerPlan,requireValue,readJSON} from './plan.mjs';

export async function materializeControllerInput({directory,planDirectory}={}){
 const root=resolve(directory),store=new ArtifactStore(root),result={status:'failed',actual_model_calls:0,new_model_output:'not_run',outputRef:null,inputRef:null,not_authorized_for_live_use:true,saved_outputs_rebound:false};
 try{
  const plan=loadControllerPlan(planDirectory),fixture=readJSON(plan.fixture);
  requireValue(fixture.schema_version==='N05-F01-FIXTURE-0.2'&&fixture.record_kind==='illustrative'&&fixture.origin==='hand_authored_development_fixture_not_a_model_result'&&fixture.not_authorized_for_live_use===true,'Revised fixture origin/live restriction differs');
  const adapted=join(root,'fixture-plan');mkdirSync(adapted);writeFileSync(join(adapted,'D11.f01-fixture.json'),readArtifact(plan.fixture,{roots:[ROOT]}),{flag:'wx'});writeFileSync(join(adapted,'evaluation-manifest.json'),jsonBytes({dataset:{files:[{case_id:'D11',fixture:'D11.f01-fixture.json'}]}}),{flag:'wx'});
  const materialized=await materializeCase({caseId:'D11',planDirectory:adapted,directory:join(root,'f01-materialized')});
  result.manifest=store.append('receive-manifest',materialized.manifest);result.fixture=plan.fixture;
  const intake=await receive({manifest:materialized.manifest,currentControl:materialized.currentControl,roots:[ROOT,root],executionMode:'local_replay'});
  const check=makeCheck(materialized.manifest.request_identity,'intake','controller_materialize',intake.rows,intake.subjects);result.admission=store.append('n05-admission',check);requireValue(aggregate(intake.rows)==='passed','Revised F01/N05 intake failed: '+JSON.stringify(intake.rows.filter(x=>x.status!=='passed')));
  const input=buildModelInput(intake.bundle,result.admission);requireValue(shapeErrors('ModelInput',input).length===0,'Materialized N05 input shape differs');result.inputRef=store.append('new-n05-input',input);
  result.provenance=store.append('materialization-provenance',{schema_version:'N05-M07-MATERIALIZATION-0.3',origin:fixture.origin,source_fixture:plan.fixture,source_refs:materialized.source_refs,f01_artifacts:materialized.original.artifacts,receive_manifest:result.manifest,admission:result.admission,new_input:result.inputRef,new_output:null,actual_model_calls:0,not_authorized_for_live_use:true,saved_outputs_rebound:false});result.status='passed';
 }catch(error){result.error=error.message;result.status=error.status??'failed';}
 try{result.artifact=store.append('materialization-result',result);}catch(error){result.persistence_error=error.message;result.status='unavailable';}return result;
}
