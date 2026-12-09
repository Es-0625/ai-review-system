import fs from 'node:fs';
import path from 'node:path';
import {ACTUAL_ROOT,ACTUAL_SCHEDULE,checkActualEnvironment,operationalError} from './actual-authority.mjs';
import {claimSession,executeComparisonSequence} from './comparison-sequence.mjs';
import {inspectActualPreparation} from './actual-preflight.mjs';
import {buildPreparedInvocations,validatePreparedConfig} from './prepared-invocations.mjs';
import {createProtectionTracker} from './protection-tracker.mjs';
import {observeChild} from './legacy/diagnostic-observer.mjs';
import {auditTap} from './tap-audit.mjs';
import {auditLifecycle} from './lifecycle-audit.mjs';
import {auditTargetTrace} from './target-trace.mjs';
import {auditExposure} from './exposure.mjs';
import {auditCell} from './cell-audit.mjs';
import {collectNativeReports} from './native-reports.mjs';
import {writeJSON,readJSON} from './io.mjs';

export async function runActualComparison(){
 if(arguments.length)throw new Error('Fixed actual run accepts no arguments, paths, adapters or authorization flags');
 const claim=claimSession(ACTUAL_ROOT);
 let preflight=null,preparation=null,tracker=null,invocations=[],activated=new Map(),postchecks=new Map(),inventories=new Map();
 const snapshotAfter=cell=>{
  if(postchecks.has(cell.cell_id))return postchecks.get(cell.cell_id);
  const result=tracker.captureAfter(cell.cell_id);writeJSON(path.join(claim.directory,'cells',cell.cell_id,'protection-after.json'),result);postchecks.set(cell.cell_id,result);if(result.complete)tracker.accept(result);return result;
 };
 const nativeInventory=cell=>{
  if(inventories.has(cell.cell_id))return inventories.get(cell.cell_id);
  const invocation=invocations.find(i=>i.cell_id===cell.cell_id),result=collectNativeReports({directory:invocation.config.native_report_directory,argv:invocation.argv});writeJSON(path.join(invocation.config.cell_directory,'native-report-inventory.json'),result);inventories.set(cell.cell_id,result);return result;
 };
 const adapter={kind:'product_comparison',evidence_origin:'physical_product_execution',
  async preflight(directory){
   preflight=await inspectActualPreparation(directory);
   preflight.session_reserved=true;preflight.session_claim={path:claim.claim_path,session_id:claim.session_id,observer_pid:claim.observer_pid};
   if(preflight.complete){
    preparation=preflight.after;tracker=createProtectionTracker(ACTUAL_ROOT,preparation,{mode:'explicit_comparison'});invocations=buildPreparedInvocations(ACTUAL_ROOT,directory,preparation);
    for(const invocation of invocations){fs.mkdirSync(invocation.config.trace_directory);fs.mkdirSync(invocation.config.native_report_directory);writeJSON(invocation.config_path,invocation.config);writeJSON(path.join(invocation.config.cell_directory,'planned-invocation.json'),invocation);}
    writeJSON(path.join(directory,'prepared-invocations.json'),invocations);
   }
   return preflight;
  },
  async before(cell,cellDirectory){
   const environment=checkActualEnvironment(),protection=tracker.captureBefore(cell.cell_id);writeJSON(path.join(cellDirectory,'protection-before.json'),protection);
   let config_check={complete:false,issues:[{code:'ACTIVATION_NOT_ATTEMPTED'}]};
   if(environment.complete&&protection.complete){
    const invocation=invocations.find(i=>i.cell_id===cell.cell_id),config={...invocation.config,observer_pid:process.pid},configPath=path.join(cellDirectory,'activated-config.json');
    writeJSON(configPath,config);
    try{validatePreparedConfig(config,{configPath});activated.set(cell.cell_id,{invocation,config,configPath});config_check={complete:true,issues:[],config_path:configPath,observer_pid:process.pid,nonce:config.nonce};}catch(error){config_check={complete:false,issues:[{code:'ACTIVATED_CONFIG_INVALID',error:operationalError(error)}]};}
   }
   return {complete:environment.complete&&protection.complete&&config_check.complete,environment,protection,config_check,issues:[...environment.issues,...protection.issues,...config_check.issues]};
  },
  async launch(cell,cellDirectory){
   const {invocation,config,configPath}=activated.get(cell.cell_id);
   // Runtime PID/config and inherited guards are rechecked immediately before
   // the one node --test parent; neither is cleared or replaced to pass.
   const environment=checkActualEnvironment();if(!environment.complete)throw new Error('Inherited actual launch guard: '+JSON.stringify(environment.issues));validatePreparedConfig(config,{configPath});
   writeJSON(path.join(cellDirectory,'activated-invocation.json'),{cell_id:cell.cell_id,authority:true,execution_disabled:false,exec_path:process.execPath,node_version:process.version,cwd:ACTUAL_ROOT,argv:invocation.argv,observer_pid:process.pid,config_path:configPath,nonce:config.nonce,environment:{M07_COMPARISON_OBSERVER_CONFIG:configPath},inherited_environment_policy:'Inherited environment is not serialized; only the explicit config override is recorded. NODE_OPTIONS and NODE_TEST_CONTEXT must both be absent.',test_name_filter:null});
   return observeChild({directory:path.join(cellDirectory,'outer'),cwd:ACTUAL_ROOT,execPath:process.execPath,argv:invocation.argv,env:{...process.env,M07_COMPARISON_OBSERVER_CONFIG:configPath}});
  },
  async audit(cell,cellDirectory,outer){
   const {invocation,config}=activated.get(cell.cell_id),native_reports=nativeInventory(cell);
   let events=[],eventError=null;
   try{const raw=fs.readFileSync(path.join(cellDirectory,'file-events.jsonl'),'utf8');if(!raw.endsWith('\n'))throw new Error('Unterminated parent JSONL');events=raw.trimEnd().split('\n').map(line=>JSON.parse(line));}catch(error){eventError=operationalError(error);}
   const lifecycle=auditLifecycle({outer,events,files:preparation.files,nonce:config.nonce});if(eventError){lifecycle.complete=false;lifecycle.issues.push({code:'PARENT_EVENT_READ_ERROR',error:eventError});}
   const tap=auditTap(fs.readFileSync(path.join(cellDirectory,'outer/stdout.log'),'utf8'),preparation.expected_names,preparation.files.map(f=>f.absolute_path));
   let identity=null,identity_error=null;try{identity=readJSON(path.join(cellDirectory,'target-identity.json'));}catch(error){identity_error=operationalError(error);}
   const target=lifecycle.file_lifetimes.find(f=>f.role==='target');
   const trace=auditTargetTrace({directory:config.trace_directory,expectedNames:preparation.files.find(f=>f.role==='target').expected_names,targetPid:target?.pid,runnerPid:outer.child_pid,identity,expectedNonce:config.nonce,expectedEntry:target?.entry,targetLifetime:target});
   const exposure=auditExposure({arm:cell.arm,windows:trace.windows,peers:lifecycle.file_lifetimes.filter(f=>f.role==='peer'),clock:preflight.clock,target});
   const protection=snapshotAfter(cell),provider=preflight.provider;
   const audit=auditCell({started:outer.events.some(e=>e.event==='spawn'),tap,lifecycle,trace,clock:preflight.clock,exposure,protection,native_reports,provider_calls:provider.provider_calls_inferred,closed:Boolean(outer.close)&&lifecycle.closed});
   const named_cases_observed=new Set(tap.terminals.filter(t=>preparation.expected_names.includes(t.name)&&!t.directive).map(t=>t.name)).size;
   return {files:preparation.files.map(f=>f.absolute_path),argv:invocation.argv,tap,named_cases_observed,lifecycle,trace,identity,identity_error,clock:preflight.clock,exposure,protection,native_reports,provider_evidence:provider,provider_calls_inferred:provider.provider_calls_inferred,provider_calls_observed:null,audit};
  },
  async failureEvidence(cell){
   const evidence={};for(const [gate,read] of [['native_reports',()=>nativeInventory(cell)],['protection',()=>snapshotAfter(cell)]])try{evidence[gate]=read();}catch(error){evidence[gate]={complete:false,issues:[{code:'FAILURE_EVIDENCE_UNAVAILABLE',error:operationalError(error)}]};}return evidence;
  },
  async final(){return tracker?tracker.captureFinal():{complete:false,issues:[{code:'ACTUAL_INITIAL_PROTECTION_UNAVAILABLE'}]};}
 };
 return executeComparisonSequence({directory:claim.directory,plan:{schedule:ACTUAL_SCHEDULE},adapter});
}
