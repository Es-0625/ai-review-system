import { readFile,mkdtemp } from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import { createHash } from 'node:crypto';
import { tmpdir } from 'node:os';
import path from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';
import { runAppServer } from '../candidate/transport/appserver.mjs';
import { CODEX } from '../candidate/transport/codex.mjs';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadPlan } from './plan.mjs';
import { runMultiturn,checkFreeze } from './session.mjs';
import { loadContinuation,verifyContinuation } from './continuation.mjs';

/** Local tests inject appServer. Importing this module never starts a process. */
export function createLiveAdapter({workingDirectory,verifyBeforeCall,appServer=runAppServer}) {
  if(typeof verifyBeforeCall!=='function')throw new TypeError('Pinned freeze verification is required');
  return async({inputBytes,input,slotDirectory,instructions,signal})=>{
    await verifyBeforeCall();
    const artifactDirectory=path.join(slotDirectory,`transport-${input.turn_id}`);
    try{return await appServer({inputBytes,artifactDirectory,workingDirectory,instructions,signal});}
    catch(error){
      if(error.record){
        error.transport=error.record;const usage=error.record.usage;
        error.usage={input_tokens:usage?.inputTokens??null,output_tokens:usage?.outputTokens??null,cached_input_tokens:usage?.cachedInputTokens??null,total_tokens:usage?.totalTokens??null,cost_usd:null,unavailable_reasons:{cost_usd:'No observed monetary charge from frozen transport'}};
        if(error.record.output_present)error.outputBytes=await readFile(path.join(artifactDirectory,'output.raw.json'));
      }
      throw error;
    }
  };
}
/** Current, pinned observations are required. Historic successful runs are not environment evidence. */
export async function validateLivePrerequisites({preflightPath,environmentPath,instructions}) {
  const pb=await readFile(preflightPath),eb=await readFile(environmentPath);const p=JSON.parse(pb),e=JSON.parse(eb);
  if(p.kind!=='f01_multiturn_local_protocol_preflight_acceptance'||p.status!=='passed'||p.expected_success_observed!==true||p.synthetic_500_response_request_count!==1||p.synthetic_unexpected_tool_blocked!==true)throw new Error('Current local preflight acceptance missing/failed');
  if(p.fixed_prompt_exact_match!==true||p.prompt_sha256!==sha256(instructions))throw new Error('Preflight fixed prompt mismatch');
  if(!Array.isArray(p.outbound_tool_names)||p.outbound_tool_names.length||p.working_directory_empty!==true)throw new Error('Preflight tool/workspace isolation incomplete');
  if(e.kind!=='local_environment_before_f01_multiturn'||e.versions?.node!==process.version||typeof e.versions?.codex!=='string'||!e.versions.codex.startsWith('codex-cli ')||!Array.isArray(e.files)||!e.files.length)throw new Error('Current environment observations missing/mismatched');
  const canonical=file=>path.resolve(file).replaceAll('\\','/').toLowerCase();
  for(const executable of [CODEX,process.execPath])if(!e.files.some(f=>typeof f.path==='string'&&canonical(f.path)===canonical(executable)))throw new Error('Runtime executable evidence missing: '+executable);
  if(new Set(e.files.map(f=>canonical(f.path))).size!==e.files.length)throw new Error('Duplicate runtime file observation');
  if(p.environment_sha256!==sha256(eb))throw new Error('Preflight is not bound to this exact environment record');
  if(p.transport_sha256!==sha256(await readFile(new URL('../candidate/transport/appserver.mjs',import.meta.url)))||p.transport_config_sha256!==sha256(await readFile(new URL('../candidate/transport/codex.mjs',import.meta.url))))throw new Error('Preflight transport/configuration binding mismatch');
  for(const file of e.files){
    if(typeof file.path!=='string'||!path.isAbsolute(file.path)||!/^[a-f0-9]{64}$/.test(file.sha256))throw new Error('Invalid environment file observation');
    const hash=createHash('sha256');for await(const chunk of createReadStream(file.path))hash.update(chunk);
    if(hash.digest('hex')!==file.sha256)throw new Error('Environment file mismatch: '+file.path);
  }
  return [{record_ref:preflightPath,sha256:sha256(pb)},{record_ref:environmentPath,sha256:sha256(eb)}];
}
export function parseArgs(argv) {
  if(argv.length===1&&argv[0]==='--check-only')return {mode:'check-only'};
  if(argv[0]!=='--execute')throw new Error('Usage: --check-only OR --execute with all required record paths');
  const options={mode:'execute'};
  for(let i=1;i<argv.length;i+=2){const key=argv[i];if(!['--run-dir','--freeze-record','--preflight-record','--environment-record','--resume-record'].includes(key)||!argv[i+1]||options[key])throw new Error('Invalid/duplicate execution option');options[key]=path.resolve(argv[i+1]);}
  for(const key of ['--run-dir','--freeze-record','--preflight-record','--environment-record'])if(!options[key])throw new Error(key+' is required for execution');
  return options;
}
export async function main(argv) {
  const options=parseArgs(argv),rootDirectory=fileURLToPath(new URL('..',import.meta.url));const evaluation=await loadPlan(rootDirectory);
  if(options.mode==='check-only')return {mode:'check-only',planned:evaluation.counts,plan_sha256:evaluation.plan_sha256,instructions_sha256:sha256(evaluation.instructions),actual_model_calls:0,live_preflight:'not_run',user_final_semantic:'not_run'};
  const integrity={freezePath:options['--freeze-record'],expectedFreezeSha256:sha256(await readFile(options['--freeze-record']))};
  const freeze=await checkFreeze(rootDirectory,integrity,evaluation);
  for(const file of [options['--preflight-record'],options['--environment-record']])if(!freeze.files.some(f=>path.resolve(rootDirectory,f.path)===file))throw new Error('Execution freeze omitted prerequisite record: '+file);
  const prerequisites=()=>validateLivePrerequisites({preflightPath:options['--preflight-record'],environmentPath:options['--environment-record'],instructions:evaluation.instructions});
  const provenance=await prerequisites();
  const continuation=options['--resume-record']?await validateResumePrerequisite({rootDirectory,freeze,resumeRecordPath:options['--resume-record']}):undefined;
  const workingDirectory=await mkdtemp(path.join(tmpdir(),'f01-multiturn-empty-'));const abort=new AbortController();
  const stop=()=>{if(!abort.signal.aborted)abort.abort(new Error('Operator interrupted multiturn evaluation'));};
  process.on('SIGINT',stop);process.on('SIGTERM',stop);
  const lines=readline.createInterface({input:process.stdin,terminal:false});lines.on('line',line=>{if(line.trim()==='stop')stop();});
  try{return await runMultiturn({rootDirectory,runDirectory:options['--run-dir'],mode:'live_evaluation',integrity,signal:abort.signal,continuation,
    model:createLiveAdapter({workingDirectory,verifyBeforeCall:async()=>{await checkFreeze(rootDirectory,integrity,evaluation);await prerequisites();if(continuation)await verifyContinuation(continuation);}}),
    runtimePolicy:{runtime:{control:'none',control_refs:[],authorization:{clarify:true,next_review:true,external_lookup:false,execute_changes:false,new_sessions:false},budget:{mode:'record_only',policy_id:null,status:'not_applicable'},input_status:'complete'},mandatory_limits:false,source:'Explicit execute entry; fixture permissions apply only to the synthetic domain. No real user delivery or downstream execution.',evidence_refs:provenance,working_directory:workingDirectory},
    onProgress:event=>process.stdout.write(JSON.stringify(event)+'\n')});}
  finally{lines.close();process.off('SIGINT',stop);process.off('SIGTERM',stop);}
}
export async function validateResumePrerequisite({rootDirectory,freeze,resumeRecordPath}){
  const descriptor=freeze.files.find(f=>path.resolve(rootDirectory,f.path)===path.resolve(resumeRecordPath));
  if(!descriptor)throw new Error('Execution freeze omitted resume authorization record');
  const continuation=await loadContinuation({rootDirectory,resumeRecordPath,expectedResumeRecordSha256:descriptor.sha256});
  await verifyContinuation(continuation);return continuation;
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url))main(process.argv.slice(2)).then(result=>process.stdout.write(JSON.stringify(result)+'\n')).catch(e=>{process.stderr.write(JSON.stringify({event:'controller_fatal',message:e.message})+'\n');process.exitCode=1;});
