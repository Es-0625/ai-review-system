import fs from 'node:fs';import {join,resolve} from 'node:path';import {randomUUID} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {readHistoricalComparisonBundle} from '../../candidate/evaluation/comparison-bundle.mjs';
import {ownedRun,put,hash} from '../../candidate/acceptance-v02/owned-run.mjs';
import {collectShard} from '../../candidate/acceptance-v02/collect.mjs';
import {buildCommonReport} from '../../candidate/acceptance-v03/report.mjs';
import {loadPolicy} from '../../candidate/acceptance-v03/policy.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),HERE=import.meta.dirname,load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const plan=load(join(HERE,'frozen-local-plan.json')),entry=load(join(HERE,'entry-lock.json')),policy=loadPolicy(ROOT);
if(load(join(HERE,'original-preservation-before.json')).status!=='passed')throw new Error('Original preservation must pass');
function verify(){const c=candidateSnapshot(join(ROOT,'candidate')),a=readHistoricalComparisonBundle(ROOT);if(c.sha256!==plan.candidate_sha256||a.sha256!==plan.historical_bundle_sha256||hash(fs.readFileSync(process.execPath))!==plan.node_executable_sha256)throw new Error('Frozen product, archive or runtime changed');for(const r of entry.files){const b=fs.readFileSync(join(ROOT,r.path));if(hash(b)!==r.sha256||b.length!==r.bytes)throw new Error('Frozen entry changed: '+r.path);}return {candidate:c.sha256,historical:a.sha256};}
const before=verify(),files=plan.files.map(f=>join(ROOT,f)),directory=join(HERE,'local-run-01'),bindings={run_id:randomUUID(),candidate_sha256:before.candidate,historical_bundle_sha256:before.historical,execution_scope:'local_check',execution_policy_sha256:policy.sha256};
put(join(HERE,'execution-claim.json'),{bindings,files,repetitions:1,automatic_retries:0,full_suite:false,actual_model_calls:0});
await ownedRun({root:ROOT,directory,files,bindings,shardId:'observer-connection-local',concurrency:1});
const report=collectShard(directory,{expectedBindings:bindings,expectedFiles:files,expectedConcurrency:1});put(join(directory,'collected.json'),report);
const common=buildCommonReport(directory,report,{scope:'local_check',policy,expectedBindings:bindings});put(join(directory,'common-report.json'),common);
const after=verify();
const result={status:report.status==='passed'&&common.valid_for_scope?'passed':report.status==='passed'?'failed':report.status,candidate_sha256:before.candidate,candidate_sha256_after:after.candidate,historical_bundle_sha256:before.historical,historical_bundle_sha256_after:after.historical,counts:report.counts,errors:report.errors,common_errors:common.errors,functional:common.functional,performance:common.performance,safety:common.safety,quiescent:report.job?.quiescent,job_process_observations:report.job?.total_processes,nested_observations:report.nested_observations,delegations:report.delegations,actual_model_calls:0,actual_environment_or_transport_probes:0,full_suite:false,full_proof_issued:false,R3_B:'undetermined',approval_expanded:false,user_final:'not_run',M1_complete:false};put(join(directory,'summary.json'),result);console.log(JSON.stringify({...result,nested_observations:report.nested_observations?.length,delegations:report.delegations?.length}));process.exitCode=result.status==='passed'?0:1;
