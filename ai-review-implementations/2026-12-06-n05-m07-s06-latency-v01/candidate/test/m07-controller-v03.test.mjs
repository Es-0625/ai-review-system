import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {syncBuiltinESMExports} from 'node:module';
import {spawnSync} from 'node:child_process';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';
import {ArtifactStore,jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
import {validateReview} from '../src/review-validator.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),planDirectory=join(ROOT,'controller-plan-v03');
const read=p=>JSON.parse(fs.readFileSync(p));
const ref=p=>readPath(p,{roots:[ROOT]}).descriptor;
function directory(){const p=join(ROOT,'records/controller-tests');fs.mkdirSync(p,{recursive:true});return fs.mkdtempSync(join(p,'case-'));}
async function api(module){const p=join(ROOT,'candidate/controller-v03',module+'.mjs');assert.ok(fs.existsSync(p),'Missing controller module '+module);return import(p.replaceAll('\\','/').replace(/^([A-Z]):/,'file:///$1:'));}
async function setup({alter,wireChange,after,pending=false,fail=false}={}){
 const directoryPath=directory(),calls=[];
 const transportFactory=({slot,directory:transportDirectory})=>createN05Transport({executionMode:'simulation',artifactDirectory:transportDirectory,workingDirectory:directoryPath,runner:async args=>{
  calls.push(slot.slot_id);await args.onEvent?.({type:'turn_started',method:'turn/start',dispatch_count:1});
  let answer=read(join(ROOT,'plan-v03/samples',slot.source_id+'.meaning.json'));
  if(alter)answer=alter(answer,slot);
  const outputBytes=Buffer.isBuffer(answer)?answer:jsonBytes(answer);
  if(pending)await new Promise((done,reject)=>{const timer=setTimeout(()=>reject(new Error('Local transport was not interrupted')),2000);args.signal.addEventListener('abort',()=>{clearTimeout(timer);done();},{once:true});after?.(slot,args);});else await after?.(slot,args);
  const transport={kind:'synthetic_app_server_transport',status:'completed',spawn_count:1,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0};
  wireChange?.(transport,slot);
  const response={outputBytes,transport,usage:null};if(fail){const e=new Error('Primary synthetic transport failure');e.response=response;throw e;}return response;
 }});
 return {directory:directoryPath,calls,options:{protocol:'m07-0.3',planDirectory,directory:directoryPath,executionMode:'simulation',transportFactory}};
}
const run=options=>runMeaningComparison(options);
async function control(f,action='none',authorized=true){const {loadControllerPlan}=await api('plan');const p=join(f.directory,'control.json');fs.writeFileSync(p,jsonBytes({schema_version:'N05-M07-CONTROLLER-CONTROL-0.3',action,authorized,revision:1,plan_sha256:loadControllerPlan(planDirectory).plan_sha256}));return p;}

test('explicit M07 0.3 reaches existing comparison entry and denies unapproved live before factory',async()=>{
 let calls=0;const r=await run({protocol:'m07-0.3',executionMode:'live',planDirectory:join(ROOT,'comparison-plan'),directory:directory(),transportFactory:()=>{calls++;throw new Error('must not spawn');}});
 assert.equal(r.schema_version,'N05-M07-CONTROLLER-RUN-0.3');assert.equal(r.status,'on_hold');assert.equal(r.actual_model_calls,0);assert.equal(calls,0);
});
test('unknown explicit protocol rejects rather than silently adopting legacy',async()=>{await assert.rejects(run({protocol:'m07-99',executionMode:'live',planDirectory:join(ROOT,'comparison-plan'),directory:directory()}),/protocol/i);});
test('selected installed runtime exactly matches observed path version and hash',()=>{const observed=read(join(ROOT,'records/routing-preflight-v01/installed-runtime-observation.json'));assert.deepEqual({...INSTALLED_RUNTIME,executable:resolve(INSTALLED_RUNTIME.executable)},{executable:resolve(observed.executable),version:observed.version,sha256:observed.sha256});});
test('controller plan pins six exact original pairs and controller prompt without local-only execution claim',async()=>{
 const {loadControllerPlan}=await api('plan');const p=loadControllerPlan(planDirectory);assert.equal(p.schedule.length,6);assert.equal(p.sources.length,6);assert.equal(p.manifest.live_evaluation_authorized,false);
 assert.match(p.system,/N05-M07-MEANING-0.3/);assert.doesNotMatch(p.system,/connected to a local authored-answer workflow only/);
 for(const s of p.sources)assert.equal(s.outputValue.input_sha256,s.inputRef.sha256);
});
test('six local controller slots retain R3-B uncertainty and narrow approval without old scores',async()=>{
 const f=await setup(),r=await run(f.options);assert.equal(f.calls.length,6);assert.equal(r.status,'finished',JSON.stringify(r));assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,6);assert.ok(r.report);
 assert.ok(r.rows.every(x=>x.status==='completed'&&x.validity==='passed'));const b=r.rows.find(x=>x.source_id==='D11-R3-B');
 assert.equal(b.assessment.first_action.acceptability,'aligned');assert.equal(b.assessment.future_comparison_intent.status,'recognized');assert.equal(b.assessment.explicit_future_comparison_proposal.status,'undetermined');assert.ok(b.assessment.uncertainties.some(u=>u.dimension==='explicit_future_comparison_proposal'&&u.blocking===false));
 assert.equal(b.scoped_decisions.applied_decision_ids.length,3);assert.ok(r.rows.filter(x=>x.source_id.endsWith('-C')).every(x=>x.scoped_decisions===null));
 const report=read(r.report.record_ref);assert.equal(report.m07_user_final,'not_run');assert.equal(report.other_checks_status,'not_run');assert.equal(report.user_final,'not_run');assert.equal(report.whole_m07_verdict,null);assert.equal(report.semantic_accuracy,'not_evaluated_simulation_only');
 assert.equal(read(b.evidence.request.record_ref).source_kind,'local_transport');assert.ok(b.evidence.transport_record);
 const resumed=await run(f.options);assert.equal(f.calls.length,6);assert.equal(resumed.status,'finished');
});
for(const supplied of ['omitted','null'])test('controller known B cannot opt out via '+supplied+' approval binding',async()=>{
 const f=await setup({alter:(a,s)=>{if(s.source_id==='D11-R3-B'){a.explicit_future_comparison_proposal.status='explicit';a.uncertainties=a.uncertainties.filter(u=>u.dimension!=='explicit_future_comparison_proposal');a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(u=>u.dimension);}return a;}});
 const r=await run({...f.options,...(supplied==='null'?{approvalBinding:null}:{})});assert.equal(r.rows.find(x=>x.source_id==='D11-R3-B').validity,'failed');assert.equal(r.report,null);assert.equal(f.calls.length,6);
});
for(const change of ['raw','request','validation','wire','source','prompt','approval'])test('controller adoption rejects tampered '+change+' without retry',async()=>{
 const f=await setup(),r=await run(f.options);assert.equal(r.status,'finished');const row=r.rows.find(x=>x.source_id==='D11-R3-B'),{inspectControllerEvidence}=await api('evidence'),{loadControllerPlan}=await api('plan');
 const request=read(row.evidence.request.record_ref);let target={raw:row.evidence.raw_response,request:row.evidence.request,validation:row.evidence.validation,wire:row.evidence.transport_record,source:request.subjects.input,prompt:request.assets.meaning_prompt,approval:request.approval_binding.approval}[change];
 // Preserve originals: replace the chosen dependency with a different file/ref.
 const evidence=structuredClone(row.evidence),store=new ArtifactStore(directory());
 if(['source','prompt','approval'].includes(change)){
  const forged=store.writeBytes('changed',Buffer.concat([fs.readFileSync(target.record_ref),Buffer.from(' ')]),'json');
  if(change==='source')request.subjects.input=forged;if(change==='prompt')request.assets.meaning_prompt=forged;if(change==='approval')request.approval_binding.approval=forged;
  evidence.request=store.append('changed-request',request);
 }else {const bytes=Buffer.concat([fs.readFileSync(target.record_ref),Buffer.from('x')]);const replacement=store.writeBytes('changed',bytes,'bin');evidence[{raw:'raw_response',request:'request',validation:'validation',wire:'transport_record'}[change]]=replacement;}
 const checked=inspectControllerEvidence({evidence,source:loadControllerPlan(planDirectory).sources.find(s=>s.source_id===row.source_id),plan:loadControllerPlan(planDirectory),executionMode:'simulation',roots:[ROOT]});assert.notEqual(checked.status,'passed');assert.equal(f.calls.length,6);
});
test('cached raw mutation blocks adoption and preserves original terminal result without retry',async()=>{
 const f=await setup(),r=await run(f.options),row=r.rows[0],finish=join(f.directory,'execution/slots',row.slot_id,'finished.json'),old=fs.readFileSync(finish);fs.appendFileSync(row.evidence.raw_response.record_ref,' ');
 const next=await run(f.options);assert.equal(f.calls.length,6);assert.equal(next.report,null);assert.notEqual(next.rows[0].validity,'passed');assert.deepEqual(fs.readFileSync(finish),old);
});
test('started without finish retains unknown dispatch count and refuses automatic retry',async()=>{
 const f=await setup(),r=await run(f.options),p=join(f.directory,'execution/slots',r.rows[0].slot_id,'finished.json');fs.renameSync(p,p+'.preserved');const again=await run(f.options);assert.equal(f.calls.length,6);assert.equal(again.simulated_model_calls,null);assert.equal(again.actual_model_calls,0);assert.equal(again.report,null);
});
test('changed current control binding cannot reuse cache or dispatch new work',async()=>{
 const f=await setup(),file=await control(f),r=await run({...f.options,controlFile:file});assert.equal(r.status,'finished');fs.appendFileSync(file,' ');const again=await run({...f.options,controlFile:file});assert.equal(f.calls.length,6);assert.equal(again.report,null);assert.equal(again.simulated_model_calls,null);
});
for(const action of ['pause','cancel','change','revoke'])test('controller pending '+action+' stops transport adoption and remaining slots',async()=>{
 let file;const f=await setup({pending:true,after:()=>{const c=read(file);c.action=action==='revoke'?'none':action;c.authorized=action!=='revoke';fs.writeFileSync(file,jsonBytes(c));}});file=await control(f);
 const r=await run({...f.options,controlFile:file});assert.equal(f.calls.length,1);assert.equal(r.report,null);assert.equal(r.rows[0].status,action==='cancel'?'cancelled':'on_hold');assert.equal(r.rows.filter(x=>x.status==='not_run').length,5);assert.ok(r.rows[0].evidence.raw_response);
});
test('final control barrier blocks cached report adoption',async()=>{
 const f=await setup(),file=await control(f);await run({...f.options,controlFile:file});const r=await run({...f.options,controlFile:file,onEvent:({type})=>{if(type==='before_publication'){const c=read(file);c.action='cancel';fs.writeFileSync(file,jsonBytes(c));}}});assert.equal(f.calls.length,6);assert.equal(r.report,null);assert.equal(r.status,'cancelled');
});
for(const alteration of ['unknown_dispatch','unacknowledged','unterminated','wrong_mode','wrong_prompt','actual_source_in_simulation'])test('controller rejects '+alteration+' wire evidence',async()=>{
 const f=await setup({wireChange:t=>{if(alteration==='unknown_dispatch')t.turn_start_dispatch_count=null;if(alteration==='unacknowledged')t.turn_start_acknowledged_count=0;if(alteration==='unterminated')t.terminal_event_observed=false;if(alteration==='actual_source_in_simulation')t.kind='codex_app_server_transport';}});
 if(alteration==='wrong_mode'||alteration==='wrong_prompt'){const factory=f.options.transportFactory;f.options.transportFactory=args=>{const transport=factory(args),invoke=transport.invoke;return {...transport,async invoke(req){const response=await invoke(req),wire=read(response.transport_record.record_ref);wire[alteration==='wrong_mode'?'execution_mode':'instructions_sha256']=alteration==='wrong_mode'?'live':'0'.repeat(64);response.transport_record=new ArtifactStore(join(args.directory,'forged')).append('wire',wire);return response;}};};}
 const r=await run(f.options);assert.equal(r.report,null);assert.notEqual(r.rows[0].validity,'passed');
});
test('model results cannot be adopted as local authored workflow evidence or another execution mode',async()=>{
 const f=await setup(),r=await run(f.options),{inspectControllerEvidence}=await api('evidence'),{loadControllerPlan}=await api('plan'),plan=loadControllerPlan(planDirectory);assert.notEqual(inspectControllerEvidence({evidence:r.rows[0].evidence,source:plan.sources[0],plan,executionMode:'live',roots:[ROOT]}).status,'passed');
});
test('primary invalid raw and persistent storage failure remain distinct with no report',async()=>{
 const f=await setup({alter:()=>Buffer.from('{invalid raw')}),write=fs.writeFileSync;let enabled=false;
 f.options.onEvent=({type})=>{if(type==='raw_preserved')enabled=true;};
 fs.writeFileSync=function(path,...args){if(enabled&&String(path).startsWith(f.directory)&&/controller-failure|controller-result/.test(String(path)))throw new Error('synthetic persistent storage outage');return write.call(this,path,...args);};syncBuiltinESMExports();let r;
 try{r=await run(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(r.report,null);assert.match(r.rows[0].error,/Expected an object key at character 1/);assert.ok(r.rows[0].failure_persistence_error);assert.ok(r.persistence_error);
});
test('revised fixture actually traverses F01 receive and builds new N05 input with no old output rebinding',async()=>{
 const {materializeControllerInput}=await api('materialize'),r=await materializeControllerInput({directory:directory(),planDirectory});assert.equal(r.status,'passed',JSON.stringify(r));assert.equal(r.actual_model_calls,0);assert.equal(r.new_model_output,'not_run');assert.equal(r.not_authorized_for_live_use,true);assert.equal(r.outputRef,null);
 const inputBytes=fs.readFileSync(r.inputRef.record_ref),input=JSON.parse(inputBytes),outputBytes=fs.readFileSync(join(ROOT,'reference/d11/D11-R3-B/output.json'));
 assert.equal(input.accepted_request.unknowns[0].status,'open');assert.equal(input.accepted_request.unknowns[0].blocking,false);assert.match(input.accepted_request.unknowns[0].resolution.detail,/실물|동일성/);
 const check=validateReview({input,inputBytes,outputBytes,semanticCheck:{status:'passed',reason:'test',evidence_refs:[]}});assert.ok(check.rows.some(x=>x.required&&x.status!=='passed'));
});
test('probe requires full current local proof and explicit no-inference request before any runtime access',async()=>{
 const {probeControllerEnvironment}=await api('environment');const r=await probeControllerEnvironment({directory:directory(),planDirectory});assert.notEqual(r.status,'passed');assert.equal(r.actual_model_calls,0);assert.equal(r.spawn_count,0);assert.ok(r.artifact);assert.equal(r.live_evaluation_authorized,false);
});
for(const field of ['counts','assessment'])test('cached '+field+' cannot contradict independently rechecked raw/wire evidence',async()=>{
 const f=await setup(),r=await run(f.options),row=r.rows[0],finish=join(f.directory,'execution/slots',row.slot_id,'finished.json'),terminal=read(finish),saved=read(terminal.result.record_ref),store=new ArtifactStore(join(f.directory,'forged-cache'));
 if(field==='counts')saved.simulated_model_calls=99;else saved.assessment.first_action.acceptability='violation';
 fs.copyFileSync(finish,finish+'.preserved');terminal.result=store.append('contradictory-result',saved);fs.writeFileSync(finish,jsonBytes(terminal));
 const again=await run(f.options);assert.equal(f.calls.length,6);assert.equal(again.report,null);assert.notEqual(again.rows[0].validity,'passed');
});
test('transport primary error survives a later raw persistence failure',async()=>{
 const f=await setup({fail:true}),write=fs.writeFileSync;fs.writeFileSync=function(path,...args){if(String(path).startsWith(f.directory)&&String(path).includes('controller-raw-response'))throw new Error('synthetic raw persistence failure');return write.call(this,path,...args);};syncBuiltinESMExports();let r;
 try{r=await run(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(r.report,null);assert.match(r.rows[0].error,/Primary synthetic transport failure/);assert.ok(r.rows[0].persistence_errors?.some(e=>/raw/.test(e.message)));assert.ok(r.rows[0].evidence.transport_record);
});
test('valid controller plan still refuses current no-evaluation request as live authority',async()=>{
 const f=await setup(),{loadControllerPlan}=await api('plan'),{candidateSnapshot}=await import('../evaluation/preflight.mjs'),file=await control(f),plan=loadControllerPlan(planDirectory),store=new ArtifactStore(f.directory);
 const authorizationRef=store.append('false-live-authorization',{schema_version:'N05-M07-CONTROLLER-AUTHORIZATION-0.3',source_kind:'explicit_user_message',live_evaluation:true,scope:'fixed_output_m07_details_only',planned:6,generation_calls:0,plan_sha256:plan.plan_sha256,candidate_sha256:candidateSnapshot().sha256,directory:f.directory,control_file:file,user_message:ref(join(ROOT,'records/current-user-request.md'))});
 const r=await run({...f.options,executionMode:'live',authorizationRef,controlFile:file});assert.equal(f.calls.length,0);assert.equal(r.status,'on_hold');assert.notEqual(r.preflight.checks.find(c=>c.id==='LIVE_AUTHORIZATION').status,'passed');assert.equal(r.actual_model_calls,0);
});
for(const action of ['missing','malformed'])test('controller late '+action+' control interrupts pending transport',async()=>{
 let file;const f=await setup({pending:true,after:()=>action==='missing'?fs.renameSync(file,file+'.preserved'):fs.writeFileSync(file,'not json')});file=await control(f);const r=await run({...f.options,controlFile:file});assert.equal(f.calls.length,1);assert.equal(r.report,null);assert.ok(r.rows[0].evidence.raw_response);assert.equal(r.rows[0].status,'on_hold');
});
test('invalid controller request bytes cannot pass raw/wire validation after a valid dispatch',async()=>{
 const f=await setup();f.options.onEvent=({type,slot})=>{if(type==='raw_preserved'&&slot.source_id==='D11-R1-B'){const dir=join(f.directory,'execution/slots',slot.slot_id,'meaning'),file=fs.readdirSync(dir).find(n=>n.endsWith('controller-input.json'));fs.appendFileSync(join(dir,file),' ');}};
 const r=await run(f.options);assert.equal(r.report,null);assert.equal(r.rows[0].validity,'failed');
});
test('controller CLI runs explicit local sample schedule and refuses ambiguous or unknown modes',()=>{
 const d=directory(),config=join(d,'config.json'),script=join(ROOT,'candidate/scripts/m07-controller.mjs');fs.writeFileSync(config,jsonBytes({protocol:'m07-0.3',executionMode:'simulation',directory:join(d,'run'),planDirectory}));
 const executed=spawnSync(process.execPath,[script,'--run',config],{cwd:ROOT,encoding:'utf8',windowsHide:true,maxBuffer:8*1024*1024});assert.equal(executed.status,0,executed.stderr);const result=JSON.parse(executed.stdout);assert.equal(result.actual_model_calls,0);assert.equal(result.simulated_model_calls,6);
 for(const args of [['--probe','--run',config],['--unknown',config]]){const r=spawnSync(process.execPath,[script,...args],{cwd:ROOT,encoding:'utf8',windowsHide:true});assert.equal(r.status,2);}
});
test('unobserved transport rejection retains unknown count rather than false zero',async()=>{
 const f=await setup();f.options.transportFactory=()=>({kind:'local_simulation',async invoke(){f.calls.push('attempt');throw new Error('unobserved local failure');}});
 const r=await run(f.options);assert.equal(f.calls.length,1);assert.equal(r.simulated_model_calls,null);assert.equal(r.actual_model_calls,0);assert.equal(r.rows[0].status,'unknown');assert.equal(r.report,null);assert.match(r.rows[0].error,/unobserved local failure/);
});
test('cached start from different code cannot silently resume',async()=>{
 const f=await setup(),r=await run(f.options),p=join(f.directory,'execution/slots',r.rows[0].slot_id,'started.json'),started=read(p);fs.copyFileSync(p,p+'.preserved');started.binding.candidate_sha256='0'.repeat(64);fs.writeFileSync(p,jsonBytes(started));const again=await run(f.options);assert.equal(f.calls.length,6);assert.equal(again.report,null);assert.equal(again.simulated_model_calls,null);
});
test('publication storage failure retains unadopted report and never returns it as adopted',async()=>{
 const f=await setup(),write=fs.writeFileSync;fs.writeFileSync=function(path,...args){if(String(path).startsWith(f.directory)&&String(path).endsWith('controller-report.md'))throw new Error('synthetic report persistence failure');return write.call(this,path,...args);};syncBuiltinESMExports();let r;
 try{r=await run(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.ok(r.unadopted_report);assert.ok(fs.existsSync(r.unadopted_report.record_ref));assert.equal(r.status,'failed');
});
for(const scenario of ['transport_and_observer','observer_only','transport_observer_and_cancel'])test('controller preserves independent errors for '+scenario,async()=>{
 const hasPrimary=scenario!=='observer_only',cancel=scenario==='transport_observer_and_cancel',f=await setup({fail:hasPrimary}),abort=new AbortController();
 f.options.signal=abort.signal;f.options.onEvent=async({type})=>{if(type!=='raw_preserved')return;if(cancel)abort.abort('synthetic current cancellation');const error=new Error('Secondary synthetic observer storage failure');error.status='unavailable';error.code='SYNTHETIC_STORAGE_UNAVAILABLE';throw error;};
 const r=await run(f.options),ran=r.rows.filter(row=>row.status!=='not_run');assert.equal(f.calls.length,cancel?1:6);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,cancel?1:6);assert.equal(r.report,null);assert.equal(r.report_markdown,null);
 for(const row of ran){
  assert.match(row.error,hasPrimary?/Primary synthetic transport failure/:/Secondary synthetic observer storage failure/);assert.equal(row.observer_errors?.length,1);assert.equal(row.observer_errors[0].event,'raw_preserved');assert.equal(row.observer_errors[0].message,'Secondary synthetic observer storage failure');assert.equal(row.observer_errors[0].status,'unavailable');
  assert.ok(row.evidence.raw_response);assert.ok(row.evidence.transport_record);assert.deepEqual(ref(row.evidence.raw_response.record_ref),row.evidence.raw_response);assert.deepEqual(ref(row.evidence.transport_record.record_ref),row.evidence.transport_record);
  const failure=read(row.failure.record_ref);assert.equal(failure.error,row.error);assert.deepEqual(failure.observer_errors,row.observer_errors);assert.deepEqual(failure.evidence,row.evidence);assert.equal(row.evidence.validation,null);assert.equal(row.assessment,null);assert.equal(row.automatic_retry,false);
 }
 if(cancel){assert.equal(r.status,'cancelled');assert.equal(r.rows[0].status,'cancelled');assert.equal(r.rows.filter(row=>row.status==='not_run').length,5);}
 else {const cached=await run(f.options);assert.equal(f.calls.length,6);assert.equal(cached.report,null);assert.deepEqual(cached.rows.map(row=>row.observer_errors),r.rows.map(row=>row.observer_errors));}
});
test('second storage failure preserves the already unadopted JSON report descriptor and primary error',async()=>{
 const f=await setup(),write=fs.writeFileSync;fs.writeFileSync=function(path,...args){if(String(path).startsWith(f.directory)){if(String(path).endsWith('controller-report.md'))throw new Error('Primary synthetic Markdown storage failure');if(String(path).endsWith('controller-result.json'))throw new Error('Secondary synthetic result storage failure');}return write.call(this,path,...args);};syncBuiltinESMExports();let r;
 try{r=await run(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(r.status,'failed');assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.ok(r.unadopted_report);assert.deepEqual(ref(r.unadopted_report.record_ref),r.unadopted_report);assert.match(r.error,/Primary synthetic Markdown storage failure/);assert.match(r.persistence_error?.message??'',/Secondary synthetic result storage failure/);assert.equal(f.calls.length,6);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,6);
});
test('final result storage failure retains both saved report descriptors without adoption',async()=>{
 const f=await setup(),write=fs.writeFileSync;fs.writeFileSync=function(path,...args){if(String(path).startsWith(f.directory)&&String(path).endsWith('controller-result.json'))throw new Error('Synthetic final result storage failure');return write.call(this,path,...args);};syncBuiltinESMExports();let r;
 try{r=await run(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(r.status,'failed');assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.ok(r.unadopted_report);assert.ok(r.unadopted_report_markdown);assert.deepEqual(ref(r.unadopted_report.record_ref),r.unadopted_report);assert.deepEqual(ref(r.unadopted_report_markdown.record_ref),r.unadopted_report_markdown);assert.match(r.persistence_error?.message??'',/Synthetic final result storage failure/);assert.equal(f.calls.length,6);assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,6);
});
