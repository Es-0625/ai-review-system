import fs from 'node:fs';
import path from 'node:path';
import {hashFile,safeResolve} from './io.mjs';
import {ACTUAL_ROOT,operationalError} from './actual-authority.mjs';

// Static control-flow evidence, tied to the full immutable input inventory. This
// does not claim to be a network capture, nor trust synthetic transport counters
// (the authored probe response intentionally contains a fabricated spawn_count).
const reviewed=[
 ['inputs/00-target/candidate/test/m07-latency-monitor.test.mjs',['monitorFixture','m.dispose()'],'Target exercises verifier Workers and gates, with local fixture construction.'],
 ['inputs/00-target/candidate/test/m07-latency-fixtures.mjs',["executionMode:'simulation'","throw new Error('Fixture transport not provided')"],'Default fixture transport throws; verifier fixture supplies a local Worker.'],
 ['inputs/10-peers/candidate/test/m07-latency-fixtures.mjs',["executionMode:'simulation'","throw new Error('Fixture transport not provided')"],'Peer default fixture is simulation with a throwing transport.'],
 ['inputs/10-peers/candidate/test/m07-latency-integration.test.mjs',["executionMode:'simulation'","runner:async args=>",'actual_model_calls,0'],'Integration supplies authored local response bytes and asserts the live request is refused.'],
 ['inputs/10-peers/candidate/test/m07-latency-integrity.test.mjs',['isolatedLiveFixture()','authored abort-resolved fixture, not a model response'],'Integrity tracks an authored Promise and mutates its private copied graph, without invoking model transport.'],
 ['inputs/10-peers/candidate/test/m07-latency-storage.test.mjs',["executionMode:'simulation'","runner:async args=>"],'Storage supplies local runners; observed Workers only validate local preparation.'],
 ['inputs/10-peers/candidate/test/m07-latency-isolated-fixtures.mjs',['runSyntheticProbe as runIsolatedAppServer','Synthetic executable bytes','synthetic-boundary-graph'],'Isolated fixture substitutes the external probe function before preparation. The live-shaped envelope is fabricated test evidence.'],
 ['inputs/10-peers/candidate/test/support/latency-probe-response.mjs',['export async function runSyntheticProbe','authored_synthetic_latency_fixture_not_authority'],'Probe response writes authored files; its metadata is not a real runtime/probe observation.'],
 ['inputs/10-peers/candidate/transport-latency-v01/n05.mjs',["executionMode==='simulation'",'Simulation requires an explicit local runner',"executionMode==='live')requireLiveScope()"],'Simulation requires a supplied runner; live entry calls the frozen refusing scope.'],
 ['inputs/10-peers/candidate/transport-latency-v01/scope.mjs',['export function requireLiveScope(){throw','LIVE_SCOPE_NOT_ENABLED'],'The selected release does not enable genuine live transport or probes.'],
 ['inputs/10-peers/candidate/controller-latency-v01/runner.mjs',["options.executionMode==='simulation'?options.transportFactory",'if(pre.record.status!==\'passed\')'],'Runner selects the local factory only after preparation, and refuses unsuccessful preparation before dispatch.'],
 ['inputs/10-peers/candidate/transport/runtime.mjs',['export async function verifyRuntimeSelection','export async function withIsolatedHome'],'Network-capable runtime functions are imported but are not invoked by the reviewed selected test paths; installed metadata alone is not proof of use.']
];
export function inspectProviderSources(preparation){
 const rows=[],issues=[];
 for(const [relative,markers,reason] of reviewed){
  try{
   const file=safeResolve(ACTUAL_ROOT,relative),current=hashFile(file),input=preparation.snapshot?.inputs.find(i=>relative.startsWith(i.relative_root+'/')),pin=input?.files.find(f=>f.path===relative.slice(input.relative_root.length+1));
   const source=fs.readFileSync(file,'utf8'),missing=markers.filter(marker=>!source.includes(marker));
   if(!pin||pin.bytes!==current.bytes||pin.sha256!==current.sha256||missing.length)issues.push({code:'PROVIDER_SOURCE_EVIDENCE_CHANGED',path:relative,missing});
   rows.push({path:relative,...current,reason,reviewed_markers:markers,missing_markers:missing});
  }catch(error){issues.push({code:'PROVIDER_SOURCE_EVIDENCE_UNAVAILABLE',path:relative,error:operationalError(error)});}
 }
 return {complete:issues.length===0&&preparation.complete===true,issues,method:'reviewed_pinned_source_control_flow',source_files:rows,provider_calls_inferred:issues.length===0&&preparation.complete===true?0:null,genuine_probe_calls_inferred:issues.length===0&&preparation.complete===true?0:null,model_calls_inferred:issues.length===0&&preparation.complete===true?0:null,provider_calls_observed:null,network_observation_performed:false,limitations:'Zero external calls is a source-grounded inference from the exact pinned selected paths and local replacements, not independent network monitoring. Selected metadata booleans, synthetic spawn/turn counters, fabricated permissions and installed runtime metadata are not external-call proof.'};
}
