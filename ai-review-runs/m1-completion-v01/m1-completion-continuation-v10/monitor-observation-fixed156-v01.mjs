// Read-only progress snapshot. This does not issue execution or quality evidence.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),W=path.resolve(here,'../../..');
const read=p=>JSON.parse(fs.readFileSync(p));
const freeze=read(path.join(here,'observation-fixed156-v01/freeze.json'));
const actual=path.join(W,freeze.actual_directory),records=path.join(actual,'execution/records');
const names=fs.existsSync(records)?fs.readdirSync(records).filter(n=>/^\d+-progress\.json$/.test(n)).sort():[];
const progress=names.length?read(path.join(records,names.at(-1))):null;
const driverFile=path.join(actual,'driver-summary.json'),driver=fs.existsSync(driverFile)?read(driverFile):null;
const current=driver?null:freeze.schedule[progress?.completed_rows??0]?.slot_id;
const transport=current?path.join(actual,'execution',current,'transports'):null;
const roles=transport&&fs.existsSync(transport)?fs.readdirSync(transport).filter(n=>/^role-\d+-/.test(n)).sort():[];
const roleRecords=transport?path.join(transport,'records'):null;
const finished=roleRecords&&fs.existsSync(roleRecords)?fs.readdirSync(roleRecords).filter(n=>/^\d+-role-final\.json$/.test(n)).sort().map(n=>read(path.join(roleRecords,n))):[];
const startedFile=path.join(actual,'driver-started.json');
const start=fs.existsSync(startedFile)?read(startedFile).started_at:null;
const envFile=path.join(actual,'driver-records/000001-environment-return.json');
console.log(JSON.stringify({kind:'readonly_progress_not_final_evidence',elapsed_seconds:start?Math.round((Date.now()-Date.parse(start))/1000):null,
 planned:156,environment:fs.existsSync(envFile)?read(envFile).result.status:'not_recorded',
 completed_rows:progress?.completed_rows??0,latest:progress?{slot:progress.latest.slot_id,status:progress.latest.status,quality:progress.latest.observation?.quality_status,stop_reason:progress.stop_reason}:null,
 current_slot:current,created_roles:roles,finished_roles:finished.map(r=>({role:r.role,status:r.status,calls:r.actual_model_calls})),
 terminal:driver?{status:driver.status,counts:driver.counts,quality_counts:driver.quality_counts,actual_model_calls:driver.actual_model_calls,recorded_actual_model_calls:driver.recorded_actual_model_calls,failure:driver.failure,validation:driver.report_validation.status}:null,
 M1_complete:false}));
