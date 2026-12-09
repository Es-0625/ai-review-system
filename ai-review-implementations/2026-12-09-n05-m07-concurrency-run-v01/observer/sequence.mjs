import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {verifyPreparation} from './protection.mjs';
import {writeJSON,safeResolve} from './io.mjs';
import {buildPreparedInvocations} from './prepared-invocations.mjs';
const schedule=[['C01-A1','A',1],['C02-B1','B',4],['C03-B2','B',4],['C04-A2','A',1]];
export function initialState(plan){
 if(JSON.stringify(plan.schedule.map(c=>[c.cell_id,c.arm,c.file_concurrency]))!==JSON.stringify(schedule))throw new Error('Frozen ABBA plan required');
 return {schema_version:'M07-LOCAL-SYNTHETIC-SEQUENCE-0.1',authority:false,synthetic_only:true,actual_comparison_cells:0,provider_calls:0,retries:0,replacement_cells:0,cells:plan.schedule.map(c=>({...c,status:'not_run',execution_outcome:'not_run',evidence_status:'unavailable',exposure:'unavailable',can_continue:false,precheck_attempted:false,precheck_failed:false})),revision:0};
}
export function beginCell(state,cellId){
 const next=structuredClone(state),index=next.cells.findIndex(c=>c.cell_id===cellId),cell=next.cells[index];
 if(!cell)throw new Error('Unknown cell outside frozen plan');
 if(cell.status!=='not_run'||cell.precheck_attempted)throw new Error('Cell reuse/retry after a process or precheck attempt is forbidden');
 for(const prior of next.cells.slice(0,index))if(prior.status!=='closed'||prior.execution_outcome!=='passed'||prior.evidence_status!=='complete'||!prior.can_continue||prior.exposure!==(prior.arm==='A'?'serial_isolated':'concurrent_overlap_valid'))throw new Error('Prior cell must be closed with complete continuation evidence in plan order');
 if(next.cells.some(c=>c.status==='running'))throw new Error('Current cell is not closed');
 cell.status='running';cell.precheck_attempted=true;next.revision++;return next;
}
export function rejectPrecheck(state,cellId,reasons){
 const next=beginCell(state,cellId),cell=next.cells.find(c=>c.cell_id===cellId);
 Object.assign(cell,{status:'not_run',execution_outcome:'not_run',evidence_status:'partial',can_continue:false,precheck_failed:true,precheck_failure_reasons:structuredClone(reasons)});
 return next;
}
export function finishCell(state,cellId,audit){
 const next=structuredClone(state),cell=next.cells.find(c=>c.cell_id===cellId);
 if(!cell||cell.status!=='running')throw new Error('Cell must be running and cannot be closed twice');
 Object.assign(cell,audit,{status:'closed'});next.revision++;return next;
}
export function prepareRun({root,directory}={}){
 const preparation=verifyPreparation(root);if(!preparation.complete)throw new Error('Preparation blocked: '+JSON.stringify(preparation.issues));
 const records=path.join(path.resolve(root),'records');fs.mkdirSync(records,{recursive:true});
 const destination=directory?path.resolve(directory):path.join(records,'prepared-'+crypto.randomUUID());
 const relative=path.relative(records,destination).split(path.sep).join('/');safeResolve(records,relative);
 if(fs.existsSync(destination))throw new Error('Run root already exists; reuse is forbidden');fs.mkdirSync(destination);
 const state=initialState(preparation.plan),invocations=buildPreparedInvocations(path.resolve(root),destination,preparation);fs.mkdirSync(path.join(destination,'cells'));for(const invocation of invocations){fs.mkdirSync(invocation.config.cell_directory);fs.mkdirSync(invocation.config.trace_directory);fs.mkdirSync(invocation.config.native_report_directory);writeJSON(invocation.config_path,invocation.config);writeJSON(path.join(invocation.config.cell_directory,'planned-invocation.json'),invocation);}writeJSON(path.join(destination,'run-plan.json'),{authority:false,execution_disabled:true,plan:preparation.plan,files:preparation.files,target_tracer:preparation.target_tracer,invocations});writeJSON(path.join(destination,'protection-before.json'),preparation);writeJSON(path.join(destination,'state-000.json'),state);
 return {directory:destination,state,preparation};
}
