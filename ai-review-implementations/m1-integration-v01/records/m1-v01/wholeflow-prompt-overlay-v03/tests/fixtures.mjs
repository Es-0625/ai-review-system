import {readFileSync, mkdirSync, mkdtempSync, writeFileSync,appendFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {SCHEMA as candidateSchema} from '../../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {SCHEMA as baselineSchema} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {commonInstructions, outputSchema, baselineInstructions, baselineOutputSchema} from '../../d07-meaning-policy-v05/materials.mjs';
import {instructions} from '../../baseline-contract-alignment-v01/instructions.mjs';
import {sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export {sha256};
export const root=resolve(import.meta.dirname,'..');
export const recordRoot=resolve(root,'..');
export const roles=['n05_generation','n05_meaning','baseline_generation','baseline_meaning'];
export const marker='[EVIDENCE-DIRECTION-0.1]';
export const originals={
 n05_generation:{system:['shared-mandatory-rules.txt','shared-output-checks.txt','candidate-review.txt'].map(n=>readFileSync(join(recordRoot,'general-m07-candidate-proposal-v02/plan/prompts',n),'utf8')).join('\n'),outputSchema:{$schema:candidateSchema.$schema,$ref:'#/definitions/ModelOutput',definitions:structuredClone(candidateSchema.definitions)}},
 n05_meaning:{system:commonInstructions,outputSchema},
 baseline_generation:{system:instructions,outputSchema:{$ref:'#/definitions/BaselineTurn',definitions:baselineSchema.definitions}},
 baseline_meaning:{system:baselineInstructions,outputSchema:baselineOutputSchema}
};
export const good=()=>({status:'passed',authorized:true,action:'none',source_bindings:'passed',local_proof:'passed',environment:'passed'});
export const full=(system,schema)=>system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(schema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
export function request(role='n05_generation'){
 const inputBytes=Buffer.from('{"authored_local_fixture":true,"source":"unaltered"}');
 return {inputBytes,input_sha256:sha256(inputBytes),...structuredClone(originals[role]??{system:'Unchanged local role fixture',outputSchema:{type:'object'}})};
}
export function context(role,extra={}) {return {role,arm:role.startsWith('baseline_')?'baseline':'candidate',...extra};}
export function setup(create,config={}){
 const base=process.env.OVERLAY_FIXTURE_ROOT??join(root,'proof','manual-fixtures');mkdirSync(base,{recursive:true});
 const dir=mkdtempSync(join(base,'case-')),captures=[],state=good();let calls=0;
 writeFileSync(join(dir,'fixture-origin.json'),JSON.stringify({fixture_kind:'authored_local_simulation',actual_model_calls:0,historical_case_output:false,auth_probe_model_executed:false})+'\n',{flag:'wx'});
 const options={directory:join(dir,'factory'),traceDirectory:join(dir,'trace'),workingDirectory:dir,roots:[recordRoot,dir],executionMode:'simulation',
  readCurrent:async ctx=>{await config.onAsync?.({ctx,state});return structuredClone(state);},
  readCurrentSync:ctx=>{config.onSync?.({ctx,state});return structuredClone(state);},
  localRunnerFactory:async ctx=>{await config.onFactory?.(ctx);return async args=>{
   calls++;if(process.env.OVERLAY_LOCAL_CALL_JOURNAL)appendFileSync(process.env.OVERLAY_LOCAL_CALL_JOURNAL,JSON.stringify({fixture:dir,context:ctx,actual_model_calls:0,local_runner_invocations:1})+'\n');
   captures.push({context:ctx,...args});if(config.emitEvent!==false)await args.onEvent?.({type:'turn_started',dispatch_count:1,acknowledged:true});
   await config.onRun?.({args,ctx,state,dir});
   if(config.fail)throw config.fail;
   return {outputBytes:Buffer.from('{"local_output":true}'),usage:{input_tokens:null,output_tokens:null},transport:config.source===null?null:{status:'completed',kind:'synthetic_app_server_transport',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,...config.source}};
  };}
 };
 const controller=create(options);return {dir,options,controller,captures,state,calls:()=>calls};
}
export const read=ref=>JSON.parse(readFileSync(ref.record_ref,'utf8'));
export function rebind(ref,value){const b=Buffer.from(JSON.stringify(value,null,2)+'\n');writeFileSync(ref.record_ref,b);return {record_ref:ref.record_ref,sha256:sha256(b),bytes:b.length};}
