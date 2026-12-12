import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {spawnSync} from 'node:child_process';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),directory=join(HERE,'detail-check-01');fs.mkdirSync(directory);
const checks=[],probes=[];
function check(name,condition){checks.push({name,passed:!!condition});assert.ok(condition,name);}
for(const mode of ['enabled','disabled','unavailable']){
 const file=join(directory,mode+'.jsonl'),env={...process.env};delete env.N05_DETAIL_FILE;delete env.N05_DETAIL_ROOT;
 if(mode!=='disabled'){env.N05_DETAIL_FILE=file;env.N05_DETAIL_ROOT=ROOT;env.N05_DETAIL_CASE='U01';}
 if(mode==='unavailable')fs.writeFileSync(file,'existing evidence must not be overwritten');
 const r=spawnSync(process.execPath,[join(HERE,'detail-probe.mjs')],{cwd:ROOT,env,encoding:'utf8',timeout:15000,windowsHide:true});
 fs.writeFileSync(join(directory,mode+'.stdout.txt'),r.stdout??'');fs.writeFileSync(join(directory,mode+'.stderr.txt'),r.stderr??'');
 const value=r.status===0?JSON.parse(r.stdout):null;probes.push({mode,exit_code:r.status,signal:r.signal,error:r.error?.message??null,result:value});
 check(mode+'_values_and_exception_identity',r.status===0&&!r.signal&&!r.error&&value.calls===1&&!value.state.active);
 if(mode==='disabled')check('disabled_no_file_or_context',!fs.existsSync(file)&&value.state.sequence===0);
 if(mode==='unavailable')check('write_failure_preserves_existing_bytes_and_result',fs.readFileSync(file,'utf8')==='existing evidence must not be overwritten'&&value.state.errors===1&&r.stderr.includes('N05_DETAIL_WRITE_FAILED'));
 if(mode==='enabled'){
  const rows=fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);
  check('four_closed_roots_with_expected_outcomes',rows.length===4&&rows.map(r=>r.status).join(',')==='returned,threw,returned,returned');
  check('sequence_identity_and_supported_sync',rows.every((r,i)=>r.sequence===i+1&&r.case_id==='U01'&&r.schema_version==='N05-EVIDENCE-DETAIL-0.1'&&!r.async_unsupported&&r.previous_trace_errors===0));
  check('nested_child_not_counted_twice',rows.every(r=>Math.abs(r.duration_ms-r.root_observed_children_ms-r.root_unattributed_ms)<1e-6&&Math.abs(r.duration_ms-r.root_unattributed_ms-r.stages.reduce((n,s)=>n+s.exclusive_ms,0))<1e-6));
  check('per_stage_arithmetic_and_nonnegative',rows.every(r=>r.stages.every(s=>s.calls>0&&s.threw<=s.calls&&s.exclusive_ms>=0&&Math.abs(s.inclusive_ms-s.observed_children_ms-s.exclusive_ms)<1e-6)));
  check('inner_root_aggregated_under_outer',rows[3].stages.some(s=>s.stage==='nested_root.unit.inner')&&rows[3].stages.some(s=>s.stage==='child'));
  check('no_raw_error_or_function_values',!fs.readFileSync(file,'utf8').includes('Synthetic sentinel'));
 }
}
const result={status:'passed',checks,probes,actual_model_calls:0,product_regression:false};fs.writeFileSync(join(directory,'summary.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({status:result.status,checks:checks.length}));
