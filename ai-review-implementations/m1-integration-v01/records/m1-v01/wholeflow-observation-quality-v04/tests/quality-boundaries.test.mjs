import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {resolve,join,dirname,sep} from 'node:path';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const R=resolve(import.meta.dirname,'../..'),W=resolve(R,'../../../..'),old=join(R,'wholeflow-observation-quality-v02');
const target=process.env.M1_OBSERVER_UNDER_TEST==='v02'?old:resolve(import.meta.dirname,'..');
const {observeFinalReview}=await import(pathToFileURL(join(target,'observer.mjs'))),reports=await import(pathToFileURL(join(target,'report.mjs')));
const evaluationPath=join(R,'wholeflow-observation-quality-v01/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json');
const savedPath=(arm,id='D11')=>join(R,'wholeflow-baseline-contract-actual-v03/execution/'+id+'-R1-'+arm+'/conversation/records/'+(id==='D11'?'000004':'000003')+'-conversation-result.json');
const diskRead=fs.readFileSync;
async function scenario(work){
 const overlay=new Map(),edits=new Map();let onRead=null;
 fs.readFileSync=function(path,options){const key=resolve(String(path));onRead?.(key);const b=overlay.get(key)??diskRead.call(fs,path);return typeof options==='string'?b.toString(options):options?.encoding?b.toString(options.encoding):Buffer.from(b);};syncBuiltinESMExports();
 const read=ref=>JSON.parse(fs.readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));
 const descriptor=path=>{const b=fs.readFileSync(path);return {record_ref:path,sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};};
 const put=(ref,value)=>{const path=typeof ref==='string'?ref:ref.record_ref;overlay.set(resolve(path),Buffer.from(JSON.stringify(value,null,2)+'\n'));return descriptor(path);};
 const edit=(ref,change)=>{const path=resolve(ref.record_ref),v=edits.get(path)??read(ref);change(v);edits.set(path,v);};
 // Test-only bounded descriptor graph rebinding. Follows exact referenced files
 // from a named conversation, never enumerates a record tree or writes originals.
 function rebind(root){const cache=new Map(),scope=resolve(dirname(dirname(dirname(root.record_ref))))+sep;function visit(ref){const key=resolve(ref.record_ref);if(!key.startsWith(scope)&&!edits.has(key))return ref;if(cache.has(key))return cache.get(key);let value;try{value=edits.has(key)?structuredClone(edits.get(key)):read(ref);}catch{return ref;}
  const before=JSON.stringify(value);function walk(v){if(!v||typeof v!=='object')return v;if(v.record_ref&&/^[a-f0-9]{64}$/.test(v.sha256??'')&&Number.isSafeInteger(v.bytes))return visit(v);if(Array.isArray(v))return v.map(walk);return Object.fromEntries(Object.entries(v).map(([k,x])=>[k,walk(x)]));}
  value=walk(value);if(value.run?.artifact&&value.run.result)value.run.result=read(value.run.artifact);
  const changed=edits.has(key)||JSON.stringify(value)!==before,next=changed?put(ref,value):ref;cache.set(key,next);return next;
 }return visit(root);}
 const e=read(evaluationPath),saved=arm=>e.rows.find(r=>r.arm===arm&&r.repeat===1);
 const historical=conversationRef=>observeFinalReview({conversationRef,roots:[W],purpose:'historical_diagnostic'});
 const future=(conversationRef,arm='candidate')=>observeFinalReview({executionMode:'simulation',conversationRef,roots:[W],purpose:'new_evaluation',policyRef:e.policy,planRef:e.plan,permissionRef:e.permission,sourceManifestRef:e.source_manifest,currentControlProvider:()=>structuredClone(saved(arm).observation.current_control.control)});
 function zeroWire(ref){edit(ref,v=>{v.turn_start_dispatch_count=0;v.actual_model_calls=0;v.simulated_model_calls=0;});}
 function zeroBridge(ref){const b=read(ref);zeroWire(b.transport_record);for(const event of b.events)edit(event,v=>{if(v.event?.type==='turn_started')v.event.dispatch_count=0;});edit(ref,v=>{v.observed_dispatches=0;v.actual_model_calls=0;v.simulated_model_calls=0;if(v.claimed_counts)v.claimed_counts={actual:0,simulated:0};});}
 try{return await work({read,descriptor,put,edit,rebind,zeroWire,zeroBridge,historical,future,saved,e,setOnRead:f=>onRead=f});}
 finally{fs.readFileSync=diskRead;syncBuiltinESMExports();}
}
const blocked=o=>{assert.notEqual(o.observation_status,'valid',JSON.stringify({status:o.observation_status,quality:o.quality_status,next:o.next_independent_case,audit:o.audit?.rows.map(r=>[r.role,r.status,r.actual_model_calls,r.simulated_model_calls])}));assert.equal(o.next_independent_case.allowed,false);};

for(const arm of ['baseline','candidate'])for(const id of ['D11','D05','D06'])test('QUALITY roles: normal saved '+arm+' '+id+' requires only produced roles',()=>scenario(async s=>{
 const o=await s.historical(s.descriptor(savedPath(arm,id)));assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.next_independent_case.allowed,false);
 assert.ok(o.audit.rows.every(r=>r.status==='verified'&&r.actual_model_calls===1&&r.simulated_model_calls===0));
 if(id!=='D11'){assert.equal(o.audit.rows.length,2);assert.equal(o.quality_status,'not_run');assert.equal(o.reviews.length,0);}
}));
for(const arm of ['baseline','candidate'])test('QUALITY roles: normal synthetic '+arm+' has zero live and one simulated call per role',()=>scenario(async s=>{
 const o=await s.future(s.saved(arm).conversation,arm);assert.equal(o.observation_status,'valid',JSON.stringify(o.errors));assert.equal(o.next_independent_case.allowed,true);assert.ok(o.audit.rows.every(r=>r.actual_model_calls===0&&r.simulated_model_calls===1));
}));

const roles=[['baseline','generation'],['baseline','meaning'],['baseline','routing'],['candidate','generation'],['candidate','meaning'],['candidate','routing'],['candidate','n05_generation'],['candidate','n05_meaning']];
for(const [arm,role] of roles)for(const variant of ['absent','zero'])test('QUALITY roles: '+arm+' '+role+' '+variant+' cannot authorize observation',()=>scenario(async s=>{
 const historical=arm==='baseline',root=historical?s.descriptor(savedPath(arm)):s.saved(arm).conversation,c=s.read(root);
 const entry=role==='generation'&&arm==='candidate'?c.turns[0]:c.turns.at(-1),out=s.read(entry.outcome_ref),monitor=s.read(entry.monitor_ref);
 if(role==='generation'){
  if(arm==='baseline'){
   if(variant==='absent')s.edit(entry.outcome_ref,v=>{v.adapter_invocations=0;v.transport_ref=null;});
   else{s.zeroBridge(out.transport_ref);s.edit(entry.outcome_ref,v=>{v.actual_model_calls=0;v.simulated_model_calls=0;});s.edit(entry.monitor_ref,v=>v.actual_model_calls=0);}
  }else if(variant==='absent')s.edit(entry.outcome_ref,v=>v.artifacts.call=null);
  else{s.zeroBridge(out.artifacts.transport);s.edit(entry.outcome_ref,v=>v.usage.actual_model_calls=0);s.edit(entry.monitor_ref,v=>v.generation_calls=0);}
 }
 if(role==='meaning'){
  const ref=arm==='baseline'?out.semantic_review.artifact:monitor.meaning_artifact,m=s.read(ref);
  if(variant==='absent')arm==='baseline'?s.edit(entry.outcome_ref,v=>v.semantic_review.artifact=null):s.edit(entry.monitor_ref,v=>v.meaning_artifact=null);
  else{s.zeroBridge(arm==='baseline'?m.transport_ref:m.wire_bridge_ref);s.edit(ref,v=>{v.actual_model_calls=0;v.simulated_model_calls=0;});
   if(arm==='baseline')s.edit(entry.outcome_ref,v=>{v.semantic_review.actual_model_calls=0;v.semantic_review.simulated_model_calls=0;});else s.edit(entry.monitor_ref,v=>v.semantic_calls=0);}
 }
 if(role==='routing'){
  const ref=c.routes[0],r=s.read(ref);if(variant==='absent')s.edit(ref,v=>{v.request_ref=null;v.actual_model_calls=0;v.simulated_model_calls=0;});
  else{s.zeroBridge(r.transport_ref);s.edit(ref,v=>{v.actual_model_calls=0;v.simulated_model_calls=0;});}
 }
 if(role.startsWith('n05_')){
  const linkRef=c.reviews.at(-1).artifact,link=s.read(linkRef),run=s.read(link.run.artifact);
  if(role==='n05_generation'){
   const dir=dirname(link.run.artifact.record_ref),names=fs.readdirSync(dir),receipt=s.descriptor(join(dir,names.find(n=>n.endsWith('-transport-receipt.json')))),r=s.read(receipt);
   if(variant==='absent')s.edit(receipt,v=>v.transport_record=null);
   else{s.zeroWire(r.transport_record);s.edit(receipt,v=>{v.observed_dispatches=0;v.actual_model_calls=0;v.simulated_model_calls=0;});for(const n of names.filter(n=>n.endsWith('-transport-event.json')))s.edit(s.descriptor(join(dir,n)),v=>{if(v.event?.type==='turn_started')v.event.dispatch_count=0;});s.edit(linkRef,v=>{v.run.generation_model_calls=0;v.run.actual_model_calls=0;v.run.simulated_model_calls=1;});}
   // Original audit discovers only this exact run directory's event/receipt refs.
   for(const n of names.filter(n=>/-transport-(receipt|event)\.json$/.test(n)))s.rebind(s.descriptor(join(dir,n)));
  }else{
   const response=s.read(run.semantic_review.ai.response_record),actorRef=response.actor_record,actor=s.read(actorRef);
   if(variant==='absent')s.edit(actorRef,v=>v.transport_record=null);
   else{s.zeroWire(actor.transport_record);s.edit(actorRef,v=>{v.actual_model_calls=0;v.simulated_model_calls=0;});s.edit(linkRef,v=>{v.run.semantic_model_calls=0;v.run.actual_model_calls=0;v.run.simulated_model_calls=1;v.meaning_stats.actual_model_calls=0;v.meaning_stats.simulated_model_calls=0;});}
  }
 }
 const changed=s.rebind(root),o=await(historical?s.historical(changed):s.future(changed,arm));blocked(o);
}));

for(const mode of ['build','save'])test('QUALITY report: '+mode+' rechecks the first row after a later asynchronous observation',()=>scenario(async s=>{
 const first=s.e.rows[0],second=s.e.rows[1],c=s.read(first.conversation),target=s.read(c.routes[0]).validation_ref;
 let fired=0;s.setOnRead(key=>{if(key===resolve(second.conversation.record_ref)&&fired===0){fired++;s.put(target,{changed_after_first_observation:true});}});
 const args={evaluationRef:s.descriptor(evaluationPath),roots:[W],directory:join(process.env.M1_OBSERVATION_PROOF,'report-'+mode)};
 const saved=mode==='save'?await reports.saveWholeflowReport(args):null,report=saved?.report??await reports.buildWholeflowReport(args);
 assert.equal(fired,1);const fresh=await s.historical(first.conversation);blocked(fresh);
 const row=report.rows[0];assert.notEqual(row.status,'valid');assert.notEqual(row.observation_status,'valid');assert.equal(row.next_independent_case.allowed,false);assert.ok(row.evidence_error);
 assert.equal(row.recorded_next_independent_case.allowed,true);assert.deepEqual(row.recorded_validation,first.validation);
 assert.equal(report.rows.length,6);assert.equal(report.rows[1].status,'valid','Actually executed later rows remain');assert.equal(report.counts.valid,5);assert.equal(report.expectation_coverage.compared_conversations,5);
 assert.equal(report.review_pairs[0].comparable_review_rows,false);assert.equal(report.review_pairs[0].candidate_correction_rows,null);assert.equal(report.review_pairs[0].baseline_correction_rows,null);
 assert.equal(report.R3_B,'undetermined');assert.equal(report.user_final,'not_run');
 if(saved){const json=JSON.parse(readArtifact(saved.json,{roots:[W]})),md=readArtifact(saved.markdown,{roots:[W]}).toString('utf8');assert.equal(json.rows[0].next_independent_case.allowed,false);assert.ok(md.includes('integrity'));assert.ok(md.includes(row.evidence_error.replaceAll('|','\\|').replaceAll('\n',' ')));}
}));

for(const kind of ['routing_validation','slot_validation','current_authorization','raw_projection','pair','plan','case','source','policy','permission'])test('QUALITY save boundary: '+kind+' changes after build completes and before saving',()=>scenario(async s=>{
 const evaluationRef=s.descriptor(evaluationPath),first=s.e.rows[0],c=s.read(first.conversation),run=s.read(s.read(c.reviews[0].artifact).run.artifact),plan=s.read(s.e.plan);
 const target={routing_validation:s.read(c.routes[0]).validation_ref,slot_validation:first.validation,current_authorization:first.observation.current_control.control.authorization_ref,raw_projection:run.provenance.raw_model_output,
  pair:evaluationRef,plan:s.e.plan,case:plan.cases[0].data,source:s.read(s.e.source_manifest).files[0],policy:s.e.policy,permission:s.e.permission}[kind];
 let reads=0,fired=0;
 s.setOnRead(key=>{if(key===resolve(evaluationRef.record_ref)&&++reads===2)queueMicrotask(()=>{fired++;s.put(target,{changed_in_save_await_gap:true});});});
 const saved=await reports.saveWholeflowReport({evaluationRef,roots:[W],directory:join(process.env.M1_OBSERVATION_PROOF,'save-gap-'+kind)});
 assert.equal(fired,1,'Mutation must run in the save await gap');assert.throws(()=>readArtifact(target,{roots:[W]}));
 const report=saved.report,row=report.rows[0];assert.notEqual(row.status,'valid');assert.notEqual(row.observation_status,'valid');assert.equal(row.next_independent_case.allowed,false);assert.ok(row.evidence_error);
 assert.equal(row.recorded_next_independent_case.allowed,true);assert.deepEqual(row.recorded_validation,first.validation);assert.equal(report.rows.length,6);
 const global=['pair','plan','case','source','policy','permission'].includes(kind);assert.equal(report.counts.valid,global?0:5);assert.equal(report.expectation_coverage.compared_conversations,global?0:5);
 assert.equal(report.review_pairs[0].comparable_review_rows,false);assert.equal(report.review_pairs[0].candidate_correction_rows,null);assert.equal(report.review_pairs[0].baseline_correction_rows,null);
 if(!global)assert.equal(report.rows[1].status,'valid');assert.equal(report.report_integrity.status,'unavailable');
 const json=JSON.parse(readArtifact(saved.json,{roots:[W]})),md=readArtifact(saved.markdown,{roots:[W]}).toString('utf8');assert.equal(json.rows[0].next_independent_case.allowed,false);assert.ok(md.includes('Report integrity:'));
}));
