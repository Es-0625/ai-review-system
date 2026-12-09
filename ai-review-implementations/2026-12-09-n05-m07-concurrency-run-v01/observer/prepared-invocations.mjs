import path from 'node:path';
import crypto from 'node:crypto';
import {readJSON,hashFile,safeResolve,stable} from './io.mjs';
import {FROZEN_PLAN_SHA256} from './protection.mjs';
import {nativeReportArgs} from './native-reports.mjs';
import {ACTUAL_CLAIM,ACTUAL_DIRECTORY,verifyActualAuthority} from './actual-authority.mjs';
export function buildPreparedInvocations(root,runDirectory,preparation){
 root=path.resolve(root);const files=preparation.files.map(f=>({...f,entry:f.absolute_path}));
 return preparation.plan.schedule.map(cell=>{
  const cell_directory=path.join(runDirectory,'cells',cell.cell_id),trace_directory=path.join(cell_directory,'target-trace'),native_report_directory=path.join(cell_directory,'native-reports'),config_path=path.join(cell_directory,'prepared-config.json');
  const config={kind:'prepared_comparison',task_root:root,run_directory:runDirectory,cell_directory,trace_directory,native_report_directory,target_tracer:preparation.target_tracer,nonce:crypto.randomUUID(),cell,files,observer_pid:null,pins:{plan_sha256:FROZEN_PLAN_SHA256,manifest:preparation.snapshot.metadata.find(f=>f.path==='input-manifest.json'),runtime:preparation.snapshot.runtime,helpers:preparation.snapshot.helpers}};
  return {cell_id:cell.cell_id,arm:cell.arm,authority:false,execution_disabled:true,status:'not_run',exec_path:process.execPath,cwd:root,argv:[...nativeReportArgs(native_report_directory),'--require',path.join(root,'observer/parent-preload.cjs'),'--test','--test-reporter=tap',`--test-concurrency=${cell.file_concurrency}`,...files.map(f=>f.entry)],test_name_filter:null,target_tracer:preparation.target_tracer,environment:{M07_COMPARISON_OBSERVER_CONFIG:config_path},required_logs:{parent_lifecycle:path.join(cell_directory,'file-events.jsonl'),target_identity:path.join(cell_directory,'target-identity.json'),outer_stdout:path.join(cell_directory,'outer/stdout.log'),outer_stderr:path.join(cell_directory,'outer/stderr.log'),outer_events:path.join(cell_directory,'outer/events.jsonl'),outer_result:path.join(cell_directory,'outer/result.json'),target_trace:trace_directory,native_reports:native_report_directory,native_report_inventory:path.join(cell_directory,'native-report-inventory.json'),cell_audit:path.join(cell_directory,'audit.json')},config_path,config,activation:'Scope must separately authorize an explicit comparison, an observed parent PID must be bound, and CLI actual dispatch must be separately activated. Shared lifecycle and target routing are already present but the actual path has not been executed.'};
 });
}
export function validatePreparedConfig(config,{configPath}={}){
 const scope=readJSON(path.join(config.task_root,'scope.json'));
 if(scope.mode!=='explicit_comparison'||scope.actual_comparison_authorized!==true||scope.genuine_probes_authorized!==false||scope.model_evaluation_authorized!==false)throw new Error('Actual comparison is disabled by the on-disk scope; caller approval flags are not authority');
 const root=path.resolve(config.task_root),expectedRoot=path.resolve(import.meta.dirname,'..');if(root!==expectedRoot||config.kind!=='prepared_comparison')throw new Error('Fixed prepared comparison root required');
 const authority=verifyActualAuthority(root);if(!authority.complete)throw new Error('Actual comparison release authority unavailable: '+JSON.stringify(authority.issues));
 if(config.run_directory!==safeResolve(root,ACTUAL_DIRECTORY))throw new Error('Fixed single-use actual session required');
 const claim=readJSON(safeResolve(root,ACTUAL_CLAIM));
 if(claim.schema_version!=='M07-ACTUAL-COMPARISON-CLAIM-0.1'||claim.root!==root||claim.directory!==config.run_directory||claim.session_id!=='fixed-v01'||claim.observer_pid!==config.observer_pid)throw new Error('Exact actual session claim and observer PID required');
 const records=path.join(root,'records');safeResolve(records,path.relative(records,config.run_directory).split(path.sep).join('/'));
 if(!Number.isSafeInteger(config.observer_pid)||config.observer_pid<1||!/^[0-9a-f-]{36}$/.test(config.nonce??''))throw new Error('Observed parent PID and cell nonce must be bound before actual activation');
 if(configPath!==path.join(config.cell_directory,'activated-config.json'))throw new Error('Exact activated config path required');
 safeResolve(config.run_directory,path.relative(config.run_directory,configPath).split(path.sep).join('/'));
 if(stable(readJSON(configPath))!==stable(config))throw new Error('Activated config bytes and in-memory config differ');
 const planned=readJSON(path.join(config.cell_directory,'prepared-config.json'));
 if(stable({...config,observer_pid:null})!==stable(planned))throw new Error('Only observer PID binding may activate the planned config');
 const plan=readJSON(path.join(root,'plan/comparison-plan-v01.json')),manifestFile=path.join(root,'input-manifest.json'),manifest=readJSON(manifestFile);
 if(hashFile(path.join(root,'plan/comparison-plan-v01.json')).sha256!==FROZEN_PLAN_SHA256||hashFile(manifestFile).sha256!==config.pins?.manifest?.sha256)throw new Error('Prepared plan or input manifest changed');
 const expected=plan.files.map(f=>({...f,absolute_path:safeResolve(root,f.relative_path),entry:safeResolve(root,f.relative_path)})).sort((a,b)=>a.entry<b.entry?-1:a.entry>b.entry?1:0);
 if(stable(config.files)!==stable(expected)||stable(config.cell)!==stable(plan.schedule.find(c=>c.cell_id===config.cell?.cell_id)))throw new Error('Exact frozen prepared file roles and cell required');
 if(config.cell_directory!==path.join(config.run_directory,'cells',config.cell.cell_id)||config.trace_directory!==path.join(config.cell_directory,'target-trace')||config.native_report_directory!==path.join(config.cell_directory,'native-reports')||config.target_tracer!==path.join(root,'inputs/00-target/diagnostic-trace.mjs'))throw new Error('Prepared log or tracer path changed');
 safeResolve(config.run_directory,path.relative(config.run_directory,config.trace_directory).split(path.sep).join('/'));
 for(const file of [...expected.map(f=>f.entry),config.target_tracer]){const input=manifest.inputs.find(i=>file.startsWith(path.resolve(root,i.relative_root)+path.sep));if(!input)throw new Error('Prepared file outside pinned input');const relative=path.relative(path.resolve(root,input.relative_root),file).split(path.sep).join('/'),pin=input.files.find(f=>f.path===relative);safeResolve(path.resolve(root,input.relative_root),relative);const current=hashFile(file);if(!pin||pin.bytes!==current.bytes||pin.sha256!==current.sha256)throw new Error('Prepared input file changed');}
 for(const pin of config.pins.helpers){const current=hashFile(safeResolve(path.join(root,'observer'),pin.path));if(current.bytes!==pin.bytes||current.sha256!==pin.sha256)throw new Error('Prepared observer helper changed');}
 if(config.pins.runtime?.exec_path!==process.execPath||config.pins.runtime.node_version!==process.version||config.pins.runtime.sha256!==hashFile(process.execPath).sha256)throw new Error('Prepared runtime changed');
 return config;
}
