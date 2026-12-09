// Reproductions of independent SPEC-01..04. All external runtimes remain substituted.
import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,api,run,fs,join,ROOT,dir,read,readPath,jsonBytes,syncBuiltinESMExports} from './m07-live18-fixtures.mjs';
import {liveFixture} from './m07-live18-live-fixtures.mjs';
for(const marker of ['batch-completed.json','batch-halted.json','attempt-start.json'])test('live18 orphan '+marker+' blocks redispatch with unknown accounting',async()=>{
 const f=await fixture({unknown:true}),base=join(f.directory,'batches/EP01');fs.mkdirSync(base,{recursive:true});fs.writeFileSync(join(base,marker),jsonBytes({origin:'synthetic_orphan_lifecycle',status:'passed'}));
 const r=await run(f);assert.equal(f.calls.length,0);assert.notEqual(r.status,'finished');assert.equal(r.simulated_model_calls,null);
 fs.renameSync(f.controlFile,f.controlFile+'.preserved');assert.equal((await run(f)).simulated_model_calls,null);assert.equal(f.calls.length,0);
});
test('live18 probe-only history does not become a model attempt',async()=>{
 const f=await fixture({unknown:true}),p=join(f.directory,'batches/EP01/probe');fs.mkdirSync(p,{recursive:true});fs.writeFileSync(join(p,'probe-started.json'),jsonBytes({origin:'synthetic_probe_history'}));
 await run(f);assert.equal(f.calls.length,1,'Exactly one explicit first model slot remains reachable after probe-only history');
});
for(const marker of ['synthetic-origin.json','synthetic-origin-marker.json'])test('live18 provenance includes execution directory '+marker,async()=>{
 const {inspectOperationalProvenance}=await api('provenance'),base=join(ROOT,'records/live-connection-v01/review-marker-cases');fs.mkdirSync(base,{recursive:true});const directory=fs.mkdtempSync(join(base,'case-'));fs.writeFileSync(join(directory,marker),jsonBytes({origin:'synthetic_provenance_reproduction'}));
 assert.throws(()=>inspectOperationalProvenance({directory}),/synthetic.origin|provenance/i);
});
for(const relative of ['records','batches/EP01/slots/EP01-D11-R1-B-M07-V05/meaning','batches/EP01/slots/EP01-D11-R1-B-M07-V05/transport/app-server'])test('live18 rejects existing descendant write alias '+relative,async()=>{
 const f=await fixture({unknown:true}),target=dir(),alias=join(f.directory,relative);fs.mkdirSync(join(alias,'..'),{recursive:true});fs.symlinkSync(target,alias,'junction');
 try{try{await run(f);}catch(error){assert.match(error.message,/alias|junction|symlink/i);}assert.deepEqual(fs.readdirSync(target),[],'No write reaches aliased target');assert.equal(f.calls.length,0);}finally{fs.writeFileSync(join(f.directory,'alias-reproduction.json'),jsonBytes({origin:'synthetic_static_alias',alias,target,removed_link_only:true}));fs.unlinkSync(alias);}
});
for(const relative of ['environment-records','environment-transport'])test('live18 rejects existing probe descendant write alias '+relative,async()=>{
 const f=await liveFixture(),target=dir(),alias=join(f.directory,'batches/EP01/probe',relative);fs.mkdirSync(join(alias,'..'),{recursive:true});fs.symlinkSync(target,alias,'junction');
 try{try{await f.probe.probeLive18Environment(f.options);}catch(error){assert.match(error.message,/alias|junction|symlink/i);}assert.deepEqual(fs.readdirSync(target),[]);assert.equal(f.probeCalls.length,0);}finally{fs.writeFileSync(join(f.directory,'probe-alias-reproduction.json'),jsonBytes({origin:'synthetic_static_alias',alias,target,removed_link_only:true}));fs.unlinkSync(alias);}
});
for(const checkpoint of ['live18-environment.json','live18-environment-result.json','probe-completed.json'])test('live18 probe final receipt latches stop at '+checkpoint,async()=>{
 const f=await liveFixture(),write=fs.writeFileSync;let changed=false,oldEnvelope=null,lockHeld=false;
 fs.writeFileSync=function(path,...args){const value=write.call(this,path,...args);if(String(path).endsWith('-live18-environment.json'))oldEnvelope=readPath(path,{roots:[ROOT]}).descriptor;if(!changed&&String(path).endsWith(checkpoint)){changed=true;lockHeld=fs.existsSync(join(f.directory,'.live18.lock'));write(f.controlFile,jsonBytes({...f.control,action:'cancel'}));}return value;};syncBuiltinESMExports();
 let result;try{result=await f.probe.probeLive18Environment(f.options);}finally{fs.writeFileSync=write;syncBuiltinESMExports();}
 assert.equal(changed,true);assert.equal(lockHeld,true);assert.notEqual(result.status,'passed');assert.equal(f.probeCalls.length,1);assert.ok(oldEnvelope);
 fs.writeFileSync(f.controlFile,jsonBytes(f.control));assert.notEqual(f.conditions.inspectLive18({...f.options,environmentEvidenceRef:oldEnvelope}).record.status,'passed');
 const replay=await f.probe.probeLive18Environment(f.options);assert.notEqual(replay.status,'passed');assert.equal(f.probeCalls.length,1,'Rejected probe cannot retry');assert.ok(fs.existsSync(join(f.directory,'batches/EP01/probe/probe-halted.json')));
});
test('live18 final probe receipt is required and binds exact successful envelope',async()=>{
 const f=await liveFixture(),probe=await f.probe.probeLive18Environment(f.options);assert.equal(probe.status,'passed',JSON.stringify(probe.errors));const completed=join(f.directory,'batches/EP01/probe/probe-completed.json');assert.ok(fs.existsSync(completed));
 const checked=f.conditions.inspectLive18({...f.options,environmentEvidenceRef:probe.environmentEvidenceRef});assert.equal(checked.record.status,'passed',JSON.stringify(checked.record.errors));
 const alternate=join(f.directory,'same-envelope-copy.json');fs.writeFileSync(alternate,jsonBytes(read(probe.environmentEvidenceRef)));assert.notEqual(f.conditions.inspectLive18({...f.options,environmentEvidenceRef:readPath(alternate,{roots:[ROOT]}).descriptor}).record.status,'passed','Only exact receipt-linked envelope is accepted');
 fs.renameSync(completed,completed+'.preserved');assert.notEqual(f.conditions.inspectLive18({...f.options,environmentEvidenceRef:probe.environmentEvidenceRef}).record.status,'passed');
});

test('live18 orphan model result with lost batch identity cannot reset call history',async()=>{
 const f=await fixture({unknown:true}),records=join(f.directory,'records');fs.mkdirSync(records,{recursive:true});fs.writeFileSync(join(records,'000001-live18-batch-result.json'),jsonBytes({origin:'synthetic_damaged_model_result',status:'finished'}));
 const result=await run(f);assert.equal(f.calls.length,0);assert.equal(result.simulated_model_calls,null);assert.notEqual(result.status,'finished');
});
