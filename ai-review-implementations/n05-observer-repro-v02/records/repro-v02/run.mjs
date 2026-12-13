import fs from 'node:fs';import {join,resolve} from 'node:path';import {randomUUID} from 'node:crypto';
import {ownedRun,hash,put} from '../../candidate/acceptance-v02/owned-run.mjs';
import {collectShard} from '../../candidate/acceptance-v02/collect.mjs';
import {buildCommonReport} from '../../candidate/acceptance-v03/report.mjs';
import {loadPolicy,executionContext} from '../../candidate/acceptance-v03/policy.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),load=p=>JSON.parse(fs.readFileSync(p,'utf8')),plan=load(join(HERE,'frozen-plan.json')),policy=loadPolicy(ROOT);
if(load(join(HERE,'original-preservation-before.json')).status!=='passed')throw new Error('Original preservation must pass before execution');
const entryLock=load(join(HERE,'execution-entry-lock.json'));
function verify(){for(const row of [...plan.files,...entryLock.files]){const b=fs.readFileSync(join(ROOT,row.path));if(b.length!==row.bytes||hash(b)!==row.sha256)throw new Error('Frozen diagnostic input changed: '+row.path);}if(hash(fs.readFileSync(process.execPath))!==plan.node_executable_sha256)throw new Error('Node executable changed');}
verify();put(join(HERE,'execution-claim.json'),{scope:'diagnostic',planned:plan.cases.map(c=>c.id),per_case_repetitions:1,automatic_retries:0,diagnostic_bundle_sha256:plan.diagnostic_bundle_sha256,actual_model_calls:0});
const base=join(HERE,'actual');fs.mkdirSync(base);const rows=[];let halted=null;
for(const item of plan.cases){
 verify();const directory=join(base,item.id),files=[join(ROOT,'fixtures/'+item.id+'.test.mjs')],bindings={run_id:randomUUID(),case_id:item.id,candidate_sha256:plan.diagnostic_bundle_sha256,diagnostic_bundle_sha256:plan.diagnostic_bundle_sha256,execution_scope:'diagnostic',execution_policy_sha256:policy.sha256};
 await ownedRun({root:ROOT,directory,files,bindings,shardId:item.id,concurrency:1,executionContext:executionContext(policy,'diagnostic')});
 const collected=collectShard(directory,{expectedBindings:bindings,expectedFiles:files,expectedConcurrency:1});put(join(directory,'collected.json'),collected);
 const common=buildCommonReport(directory,collected,{scope:'diagnostic',policy,expectedBindings:bindings});put(join(directory,'common-report.json'),common);
 const row={id:item.id,native_counts:collected.counts,collector_status:collected.status,collector_errors:collected.errors,functional:common.functional.status,performance:common.performance.status,safety:common.safety.status,record_integrity:common.record_integrity,quiescent:collected.job?.quiescent,owned_tree_complete:collected.job?.owned_tree_observation_complete,actual_model_calls:0};put(join(directory,'summary.json'),row);rows.push(row);console.log(JSON.stringify(row));
 verify();if(!collected.job?.quiescent||!collected.job?.owned_tree_observation_complete){halted={after:item.id,reason:'Termination or process ownership unconfirmed'};break;}
}
put(join(HERE,'execution-summary.json'),{status:halted?'halted':'completed_diagnostic_collection',planned:9,started:rows.length,rows,halted,not_run:plan.cases.filter(c=>!rows.some(r=>r.id===c.id)).map(c=>c.id),unchanged_input:true,automatic_retries:0,product_changes:false,full_suite_starts:0,full_proof_issued:false,actual_model_calls:0,R3_B:'undetermined',approval_expanded:false,M1_complete:false});process.exitCode=halted?1:0;
