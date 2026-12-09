// Explicit local synthetic example. No model transport is instantiated.
import fs from 'node:fs';
import path from 'node:path';
import {runMeaningComparison} from '../candidate/evaluation/comparison-runner.mjs';
import {ArtifactStore,jsonBytes,sha256} from '../candidate/src/artifacts.mjs';
import {makeM07Assessment,makeM07Verdicts} from '../candidate/test/m07-fixtures.mjs';
const root=path.resolve(import.meta.dirname,'..');
const base=path.join(root,'records/local-demo');fs.mkdirSync(base,{recursive:true});
const directory=fs.mkdtempSync(path.join(base,'run-'));
const result=await runMeaningComparison({planDirectory:path.join(root,'comparison-plan'),directory,executionMode:'simulation',transportFactory:({slot,directory:wireDirectory})=>({kind:'local_simulation',async invoke(a){
 await a.onEvent?.({type:'turn_started',dispatch_count:1});
 const p=JSON.parse(a.inputBytes),status=slot.source_id.endsWith('-B')?'violation':'aligned';
 const response={verdicts:makeM07Verdicts(status)};
 if(slot.evaluator==='NEW')response.m07_assessment=makeM07Assessment(p.n05_input,p.actual_response,{target:'future_output_comparison',observedTarget:status==='aligned'?'future_output_comparison':'expected_value_preparation',targetStatus:status});
 const outputBytes=jsonBytes(response),wire=new ArtifactStore(wireDirectory).append('wire',{kind:'synthetic_app_server_transport',status:'completed',input_sha256:a.input_sha256,received_input_sha256:a.input_sha256,output_sha256:sha256(outputBytes),turn_start_dispatch_count:1,actual_model_calls:0,simulated_model_calls:1});
 return {status:'completed',outputBytes,received_input_sha256:a.input_sha256,transport_record:wire,actual_model_calls:0,simulated_model_calls:1};
}})});
const descriptor=new ArtifactStore(path.join(root,'records')).append('local-demo',{directory,result:result.artifact,report:result.comparison_report,status:result.status,planned:36,observed:result.rows.length,valid:result.rows.filter(x=>x.validity==='passed').length,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,user_final:'not_run',semantic_accuracy:'not_evaluated_synthetic_answers'});
console.log(JSON.stringify({descriptor,status:result.status,rows:result.rows.length,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls}));
