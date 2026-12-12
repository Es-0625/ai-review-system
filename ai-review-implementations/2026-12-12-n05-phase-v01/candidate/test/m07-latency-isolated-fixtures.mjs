import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from './support/phase-observer.mjs';
import {fs,ROOT,join,dirname,pathToFileURL,jsonBytes,readPath,ArtifactStore} from './m07-latency-fixtures.mjs';
import {sha256} from '../src/artifacts.mjs';
import {checkActive,currentSignal,ownMonitor} from './m07-latency-test-lifecycle.mjs';
// Entire candidate and immutable plan/reference files are copied. All mutations
// below occur under a newly created test directory; original and historical run
// bytes are never changed. Each worker imports the copied graph independently.
async function isolatedLiveFixturePhaseBody(){
 checkActive();
 const base=join(ROOT,'records/latency-v01/isolated');fs.mkdirSync(base,{recursive:true});const copy=fs.mkdtempSync(join(base,'case-'));
 phaseSync('fixture.copy_directories',()=>{for(const e of fs.readdirSync(ROOT,{withFileTypes:true}))if(e.isDirectory()&&e.name!=='records')fs.cpSync(join(ROOT,e.name),join(copy,e.name),{recursive:true,errorOnExist:true,force:false});});
 phaseSync('fixture.copy_seeds',()=>{for(const rel of ['records/current-user-request.md','records/live-connection-v01/current-user-request.md','records/routing-preflight-v01/current-user-request.md',...JSON.parse(fs.readFileSync(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json'))).files.map(f=>f.path)]){fs.mkdirSync(dirname(join(copy,rel)),{recursive:true});fs.copyFileSync(join(ROOT,rel),join(copy,rel));}});
 const changes=[];
 const replace=(rel,from,to)=>{const file=join(copy,rel),before=fs.readFileSync(file,'utf8');if(!before.includes(from))throw new Error('Missing synthetic boundary seam '+rel);const after=before.replace(from,to);fs.writeFileSync(file,after);changes.push({path:rel,before_sha256:sha256(before),after_sha256:sha256(after)});};
 replace('candidate/controller-v06/provenance.mjs',' const checked=new Set();'," return {test_only:true,origin:'authored_synthetic_latency_fixture_not_authority'}; const checked=new Set();");
 replace('candidate/controller-v05/environment.mjs',"import {INSTALLED_RUNTIME,runIsolatedAppServer} from '../transport/runtime.mjs';","import {INSTALLED_RUNTIME} from '../transport/runtime.mjs'; import {runSyntheticProbe as runIsolatedAppServer} from '../test/support/latency-probe-response.mjs';");
 const synthetic=Buffer.from('Synthetic executable bytes for retained ENV_EXECUTABLE verification. Never executed.');fs.writeFileSync(join(copy,'records/synthetic-runtime.bin'),synthetic);
 replace('candidate/evaluation/environment.mjs',"sha256(readFileSync(INSTALLED_RUNTIME.executable))===INSTALLED_RUNTIME.sha256",`sha256(readFileSync(new URL('../../records/synthetic-runtime.bin',import.meta.url)))===${JSON.stringify(sha256(synthetic))}`);
 const mod=rel=>phaseAsync('fixture.import',()=>import(pathToFileURL(join(copy,'candidate',rel)))),f=(await mod('test/m07-latency-fixtures.mjs')).fixture();
 const [{REQUIRED_CONTROL_TESTS},{REQUIRED_V05_TESTS},{REQUIRED_V05_PROBE_TESTS},conditions]=await Promise.all([mod('evaluation/environment.mjs'),mod('controller-v05/preflight.mjs'),mod('controller-v05/environment.mjs'),mod('controller-v06/conditions.mjs')]);
 const code=f.binding.candidate_sha256,names=[...REQUIRED_CONTROL_TESTS,...REQUIRED_V05_TESTS,...REQUIRED_V05_PROBE_TESTS,...conditions.REQUIRED_LIVE18_TESTS];
 const raw=f.store.append('synthetic-full-proof-raw',{origin:'authored_synthetic_latency_fixture_not_authority',full_suite:true,candidate_sha256:code,candidate_sha256_after:code,exit_code:0,failed:0,actual_model_calls:0,test_count:2000,stdout:names.map(n=>'✔ '+n+' (1ms)').join('\n')});
 const proof=f.store.append('synthetic-full-proof',{origin:'authored_synthetic_latency_fixture_not_authority',schema_version:'N05-LOCAL-CHECK-0.1',candidate_sha256:code,exit_code:0,failed:0,actual_model_calls:0,test_count:2000,raw_test_record:raw});
 const quote='This is a fabricated permission quote solely for isolated local validator testing.';
 const request=f.store.writeBytes('synthetic-permission-quote',quote,'md');f.control.request=request;fs.writeFileSync(f.controlFile,jsonBytes(f.control));
 const permission=f.store.append('synthetic-permission',{schema_version:'N05-M07-LIVE18-PERMISSION-0.6',source_kind:'explicit_user_message',user_message:request,authorization_quote:quote,live_evaluation:true,environment_probe:true,planned:18,generation_calls:0,batch_ids:['EP01','EP02','EP03'],automatic_next_batch:false,automatic_retries:0,scope:f.plan.manifest.scope,plan_sha256:f.plan.plan_sha256,base_plan_sha256:f.plan.base.plan_sha256,candidate_sha256:code,directory:f.directory,control:readPath(f.controlFile,{roots:[copy]}).descriptor,local_check:proof});
 checkActive();f.options={executionMode:'live',directory:f.directory,batchId:'EP01',requestRef:request,controlFile:f.controlFile,authorizationRef:permission,localCheckRef:proof,signal:currentSignal()};
 const probe=await phaseAsync('fixture.synthetic_probe',async()=>(await mod('controller-v06/environment.mjs')).probeLive18Environment(f.options));if(probe.status!=='passed')throw new Error('Synthetic envelope preparation failed: '+probe.errors.join('; '));
 f.options.environmentEvidenceRef=probe.environmentEvidenceRef;f.binding=conditions.currentBindings(f.options,f.plan,code);
 f.copy=copy;f.boundaryChanges=changes;f.store.append('synthetic-boundary-graph',{test_only:true,actual_model_calls:0,genuine_probe_calls:0,changes});
 f.monitor=()=>(mod('controller-latency-v01/monitor.mjs')).then(m=>{checkActive();return ownMonitor(m.monitorFor({options:f.options,plan:f.plan,binding:f.binding,store:f.store}));});
 return f;
}

export async function isolatedLiveFixture(...args){return phaseAsync('fixture.isolated_total',()=>isolatedLiveFixturePhaseBody(...args),{});}
