import {resolve} from 'node:path';
import {readFixedPlan,inspectReadiness} from './plan.mjs';
import {executeBatch} from './pipeline.mjs';
const root=resolve(import.meta.dirname,'../..');
const [mode,planPath,planHash,authPath,authHash,...extra]=process.argv.slice(2);
let result;
try{
 if(extra.length||!['preflight','execute'].includes(mode)||!planPath||!/^[a-f0-9]{64}$/.test(planHash??'')||(mode==='preflight'&&(authPath||authHash)))throw Object.assign(new Error('P2_EXACT_ARGUMENTS_REQUIRED'),{code:'P2_EXACT_ARGUMENTS_REQUIRED'});
 const {plan,ref}=readFixedPlan(root,planPath,planHash);
 if(mode==='preflight')result=inspectReadiness(root,plan);
 else{
  const abort=new AbortController();process.once('SIGINT',()=>abort.abort());
  result=await executeBatch({root,plan,planRef:ref,authorizationRef:{path:authPath,sha256:authHash},signal:abort.signal});
 }
}catch(e){result={status:'failed',errors:[e.code??'P2_CLI_ERROR'],technical_ready:false,execution_authorized:false,actual_reproduction_cases_started:0,actual_model_calls:0,P2:'not_run'};}
console.log(JSON.stringify(result));process.exitCode=result.status==='passed'?0:2;
