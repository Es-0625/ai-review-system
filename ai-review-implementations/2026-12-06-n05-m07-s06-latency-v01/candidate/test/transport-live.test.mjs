import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,mkdir,mkdtemp} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {runAppServer} from '../transport/appserver.mjs';
import {buildArguments,redactDiagnosticText} from '../transport/codex.mjs';

const adapterModule=await import('../transport/n05.mjs').catch(error=>({loadError:error}));
const root=fileURLToPath(new URL('../../',import.meta.url));
const server=fileURLToPath(new URL('./support/fake-appserver.mjs',import.meta.url));
const expectedOutput=Buffer.from(' {"ok":true,"message":"원본 응답"}\n');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const inputBytes=Buffer.from('{ "schema_version": "N05-INPUT-0.1", "한글": [1, 2] }\r\n');
const outputSchema={type:'object',required:['ok'],properties:{ok:{type:'boolean'}},additionalProperties:true};
const system='Review only the supplied input. Preserve its exact hash.';
const factory=()=>{assert.equal(typeof adapterModule.createN05Transport,'function','N05 transport factory must be implemented');return adapterModule.createN05Transport;};
async function caseDirectory(){const parent=join(root,'records','transport-cases');await mkdir(parent,{recursive:true});return mkdtemp(join(parent,'case-'));}
async function failure(promise){try{await promise;}catch(error){return error;}assert.fail('Expected transport failure');}
async function pinned(descriptor){assert.equal(typeof descriptor.record_ref,'string');const bytes=await readFile(descriptor.record_ref);assert.equal(descriptor.sha256,hash(bytes));assert.equal(descriptor.bytes,bytes.length);return JSON.parse(bytes);}
function fakeRunner(scenario='success',extra={}){return options=>runAppServer({...options,executable:process.execPath,prefixArgs:[server,scenario],environment:{SystemRoot:process.env.SystemRoot??''},...extra});}
async function lowLevel(scenario='success',extra={}){const directory=await caseDirectory();return fakeRunner(scenario)({inputBytes,artifactDirectory:join(directory,'app-server'),workingDirectory:root,instructions:system,...extra});}
function invoke(transport,extra={}){return transport.invoke({inputBytes,input_sha256:hash(inputBytes),system,outputSchema,...extra});}

test('App Server records actual turn dispatch separately from process spawn',async()=>{
 const events=[];const response=await lowLevel('success',{onEvent:async event=>events.push(event)});
 assert.deepEqual(response.outputBytes,expectedOutput);
 assert.equal(response.transport.spawn_count,1);
 assert.equal(response.transport.turn_start_dispatch_count,1);
 assert.equal(response.transport.turn_start_acknowledged_count,1);
 assert.equal(response.transport.start_uncertain,false);
 assert.equal(response.transport.automatic_retries,0);
 assert.deepEqual(events.map(event=>event.type),['turn_started']);
 assert.equal(events[0].method,'turn/start');
 assert.equal(events[0].dispatch_count,1);
 assert.equal(events[0].acknowledged,false);
 assert.equal(response.usage.input_tokens,10);
});

test('async turn hook is a barrier outside the stream listener and is never replayed after completion',async()=>{
 const events=[];let hookFinished=false;
 const response=await lowLevel('success',{onEvent:async event=>{events.push(event);await delay(40);hookFinished=true;}});
 assert.equal(hookFinished,true);assert.deepEqual(response.outputBytes,expectedOutput);
 assert.equal(events.length,1);await delay(20);assert.equal(events.length,1);
});

test('effective configuration mismatch fails before any turn dispatch',async()=>{
 const error=await failure(lowLevel('bad-config'));
 assert.match(error.message,/Effective model/);
 assert.equal(error.record.spawn_count,1);
 assert.equal(error.record.turn_start_dispatch_count,0);
 assert.equal(error.response.outputBytes,null);
 assert.equal(error.response.transport.turn_start_acknowledged_count,0);
});

for(const scenario of ['forbidden','raw-forbidden','approval'])test(`${scenario} event is rejected while already received raw output remains available`,async()=>{
 const error=await failure(lowLevel(scenario));
 assert.ok(error.record.tool_events.length);
 assert.equal(error.record.status,'failed');
 assert.equal(error.record.turn_start_dispatch_count,1);
 assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.deepEqual(await readFile(join(error.record.record_ref,'..','output.raw.json')),expectedOutput);
 assert.equal(error.response.transport.output_sha256,hash(expectedOutput));
});

test('inflight abort preserves received bytes, usage and dispatch evidence without retry',async()=>{
 const controller=new AbortController();let hooks=0;
 const watchdog=setTimeout(()=>controller.abort(),1500);
 const error=await failure(lowLevel('inflight',{signal:controller.signal,onEvent:async event=>{if(event.type==='turn_started'){hooks++;await delay(100);controller.abort();}}}));
 clearTimeout(watchdog);
 assert.equal(hooks,1);assert.equal(error.record.status,'cancelled');
 assert.equal(error.record.turn_start_dispatch_count,1);assert.equal(error.record.automatic_retries,0);
 assert.deepEqual(error.response.outputBytes,expectedOutput);assert.equal(error.response.usage.output_tokens,4);
});

test('a rejected start retains later bytes from the same JSONL chunk',async()=>{
 const error=await failure(lowLevel('rejected-late'));
 assert.match(error.message,/Synthetic dispatch rejection/);
 assert.ok(error.response,'Transport failures must retain a response envelope');
 assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.equal(error.record.turn_start_dispatch_count,1);
 assert.equal(error.record.turn_start_acknowledged_count,0);
 assert.equal(error.record.start_uncertain,true);
});

test('process loss after dispatch is marked uncertain instead of reporting zero calls',async()=>{
 const error=await failure(lowLevel('no-ack'));
 assert.equal(error.record.spawn_count,1);
 assert.equal(error.record.turn_start_dispatch_count,1);
 assert.equal(error.record.turn_start_acknowledged_count,0);
 assert.equal(error.record.start_uncertain,true);
 assert.equal(error.response.outputBytes,null);
});

test('acknowledgement already received after a fatal event still remains in transport evidence',async()=>{
 const error=await failure(lowLevel('tool-before-ack'));
 assert.equal(error.record.status,'failed');assert.equal(error.record.turn_start_dispatch_count,1);
 assert.equal(error.record.turn_start_acknowledged_count,1);assert.equal(error.record.start_uncertain,false);
 assert.deepEqual(error.response.outputBytes,expectedOutput);
});

test('pre-aborted signal creates evidence but never spawns or emits turn_started',async()=>{
 const controller=new AbortController();controller.abort();const events=[];
 const error=await failure(lowLevel('success',{signal:controller.signal,onEvent:e=>events.push(e)}));
 assert.equal(error.record.spawn_count,0);assert.equal(error.record.turn_start_dispatch_count,0);
 assert.equal(error.record.status,'cancelled');assert.deepEqual(events,[]);
});

test('fixed model settings, disabled tools and zero retries survive reuse; credentials are redacted',async()=>{
 const directory=await caseDirectory();const provider={syntheticBearer:'SYNTHETIC_BEARER_SECRET'};
 const response=await fakeRunner('credential-stderr',{provider})({inputBytes,artifactDirectory:join(directory,'app-server'),workingDirectory:root,instructions:system});
 const args=buildArguments({workingDirectory:root,instructionsFile:'instructions.txt',outputFile:'unused'});
 assert.ok(args.includes('gpt-6.2-astra'));assert.ok(args.includes('model_reasoning_effort="xhigh"'));assert.ok(args.includes('service_tier="default"'));
 assert.ok(args.some(x=>x.endsWith('request_max_retries=0')));assert.ok(args.some(x=>x.endsWith('stream_max_retries=0')));
 assert.ok(args.includes('shell_tool'));assert.ok(args.includes('web_search="disabled"'));
 const params=JSON.parse(await readFile(join(directory,'app-server','thread-params.json')));
 assert.equal(params.approvalPolicy,'never');assert.equal(params.sandbox,'read-only');assert.deepEqual(params.dynamicTools,[]);
 assert.equal(params.config['mcp_servers.fixture.enabled'],false);
 for(const file of ['stdout.raw.jsonl','stderr.raw.txt','invocation.json','transport.json']){
  const text=await readFile(join(directory,'app-server',file),'utf8');
  assert.ok(!text.includes('SYNTHETIC_CONFIG_SECRET'),`${file} must redact config secrets`);
  assert.ok(!text.includes('SYNTHETIC_BEARER_SECRET'),`${file} must redact credentials`);
 }
 assert.equal(response.transport.status,'completed');
});

test('malformed newline-terminated config replies redact secrets while preserving byte evidence',async()=>{
 const error=await failure(lowLevel('malformed-config'));
 assert.match(error.message,/Invalid App Server JSONL/);assert.equal(error.record.turn_start_dispatch_count,0);
 const directory=join(error.record.record_ref,'..');
 const stdout=await readFile(join(directory,'stdout.raw.jsonl'),'utf8');
 assert.ok(!stdout.includes('SYNTHETIC_MALFORMED_CONFIG_SECRET'),'Malformed config must not leak to stdout artifacts');
 const sent=(await readFile(join(directory,'stdin.raw.jsonl'),'utf8')).trim().split('\n').map(JSON.parse);
 const id=sent.find(message=>message.method==='config/read').id;
 const malformed=`{"id":${id},"result":{"config":{"env":{"API_KEY":"SYNTHETIC_MALFORMED_CONFIG_SECRET"}\n`;
 const redacted=stdout.trim().split('\n').map(JSON.parse).filter(message=>message.unparsed_config_fragment_redacted);
 assert.equal(redacted.length,2,'Subsequent malformed lines remain redacted after pending RPCs are rejected');
 for(const fragment of redacted){assert.equal(fragment.sha256,hash(malformed));assert.equal(fragment.bytes,Buffer.byteLength(malformed));assert.equal(fragment.newline_terminated,true);}
});

for(const shape of ['array','scalar','method','error','warning','tool','message'])test(`untrusted config ${shape} envelope cannot persist config secrets through failure evidence`,async()=>{
 const error=await failure(lowLevel(`untrusted-config-${shape}`));
 assert.equal(error.record.status,'failed');assert.equal(error.record.turn_start_dispatch_count,0);
 const directory=join(error.record.record_ref,'..');
 for(const name of ['stdout.raw.jsonl','stderr.raw.txt','transport.json','invocation.json']){
  const text=await readFile(join(directory,name),'utf8');
  assert.ok(!text.includes('SYNTHETIC_UNTRUSTED_CONFIG_SECRET'),`${shape}: ${name} must not contain config secrets`);
 }
 assert.ok(!error.message.includes('SYNTHETIC_UNTRUSTED_CONFIG_SECRET'));
 assert.equal(error.response.outputBytes,null,'A config-stage message is not a model response');
 const stdout=(await readFile(join(directory,'stdout.raw.jsonl'),'utf8')).trim().split('\n').map(JSON.parse);
 const evidence=stdout.find(entry=>entry.config_response_redacted||entry.unparsed_config_fragment_redacted);
 assert.ok(evidence);assert.match(evidence.sha256,/^[a-f0-9]{64}$/);assert.ok(evidence.bytes>0);
});

test('simulation requires an explicit injected runner and rejects the live default runner',()=>{
 const create=factory();
 assert.throws(()=>create({executionMode:'simulation'}),/explicit.*runner|runner.*required/i);
 assert.throws(()=>create({executionMode:'simulation',runner:runAppServer}),/live|simulation/i);
 assert.throws(()=>create({executionMode:'other',runner:async()=>{}}),/executionMode/);
});

test('live authorization denial never invokes even an injected runner and binds a zero-dispatch receipt',async()=>{
 const directory=await caseDirectory();let calls=0;
 const transport=factory()({executionMode:'live',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner:async()=>{calls++;}});
 assert.equal(transport.kind,'live_model');
 const error=await failure(invoke(transport));assert.equal(calls,0);
 assert.equal(error.code,'LIVE_AUTHORIZATION_REQUIRED');assert.equal(error.response.actual_model_calls,0);
 assert.equal(error.response.outputBytes,null);
 const record=await pinned(error.response.transport_record);
 assert.equal(record.turn_start_dispatch_count,0);assert.equal(record.spawn_count,0);
});

test('simulation keeps exact ModelInput hashes distinct from wrapper bytes and pins source evidence',async()=>{
 const directory=await caseDirectory();let captured;
 const runner=async options=>{captured=options;return fakeRunner()(options);};
 const transport=factory()({executionMode:'simulation',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner});
 const response=await invoke(transport);
 assert.equal(transport.kind,'local_simulation');assert.equal(response.status,'completed');
 assert.equal(response.transport,'synthetic_app_server_transport');assert.equal(response.actual_model_calls,0);assert.equal(response.simulated_model_calls,1);
 assert.equal(response.received_input_sha256,hash(inputBytes));assert.deepEqual(response.outputBytes,expectedOutput);
 assert.deepEqual(captured.inputBytes,Buffer.concat([Buffer.from(`INPUT_SHA256=${hash(inputBytes)}\n\n`),inputBytes]));
 assert.ok(captured.instructions.includes(system));assert.ok(captured.instructions.includes(JSON.stringify(outputSchema,null,2)));
 const record=await pinned(response.transport_record);
 assert.equal(record.input_sha256,hash(inputBytes));assert.equal(record.received_input_sha256,hash(inputBytes));
 assert.equal(record.wrapper_input_sha256,hash(captured.inputBytes));assert.notEqual(record.wrapper_input_sha256,record.input_sha256);
 assert.equal(record.output_sha256,hash(expectedOutput));assert.equal(record.turn_start_dispatch_count,1);
 assert.equal(record.actual_model_calls,0);assert.equal(record.simulated_model_calls,1);
 const source=await pinned(record.source_transport_record);assert.equal(source.turn_start_dispatch_count,1);
 assert.deepEqual(await readFile(join(directory,'adapter','model-input.raw.json')),inputBytes);
});

test('injected local protocol runner exercises live dispatch accounting without a model request',async()=>{
 const directory=await caseDirectory();
 const transport=factory()({executionMode:'live',liveAuthorized:true,artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner:fakeRunner('no-ack')});
 const error=await failure(invoke(transport));const response=error.response;
 assert.equal(response.transport,'codex_app_server_transport');assert.equal(response.actual_model_calls,1);assert.equal(response.simulated_model_calls,0);
 const record=await pinned(response.transport_record);assert.equal(record.start_uncertain,true);assert.equal(record.turn_start_dispatch_count,1);
});

test('adapter error envelope preserves raw output and all source observations',async()=>{
 const directory=await caseDirectory();
 const transport=factory()({executionMode:'simulation',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner:fakeRunner('forbidden')});
 const error=await failure(invoke(transport));assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.equal(error.response.actual_model_calls,0);assert.equal(error.response.simulated_model_calls,1);
 const record=await pinned(error.response.transport_record);const source=await pinned(record.source_transport_record);
 assert.ok(source.tool_events.length);assert.equal(record.output_sha256,hash(expectedOutput));assert.equal(record.status,'failed');
});

test('adapter rejects an input hash mismatch without dispatching',async()=>{
 const directory=await caseDirectory();let calls=0;
 const transport=factory()({executionMode:'simulation',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner:async()=>{calls++;}});
 const error=await failure(invoke(transport,{input_sha256:'0'.repeat(64)}));
 assert.equal(calls,0);assert.equal(error.code,'INPUT_HASH_MISMATCH');assert.equal(error.response.simulated_model_calls,0);
 const record=await pinned(error.response.transport_record);assert.equal(record.received_input_sha256,hash(inputBytes));
});

test('adapter never forwards a synthetic turn hook emitted after its runner has completed',async()=>{
 const directory=await caseDirectory();let lateHook;const observed=[];
 const runner=async options=>{lateHook=options.onEvent;return {outputBytes:expectedOutput,transport:{status:'completed',spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,automatic_retries:0},usage:null};};
 const transport=factory()({executionMode:'simulation',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner});
 const response=await invoke(transport,{onEvent:event=>observed.push(event)});
 await lateHook({type:'turn_started',dispatch_count:1,method:'turn/start'});
 assert.deepEqual(observed,[]);assert.equal(response.simulated_model_calls,0);
});

test('runner failure with unknown dispatch evidence is not silently called zero live calls',async()=>{
 const directory=await caseDirectory();
 const transport=factory()({executionMode:'live',liveAuthorized:true,artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner:async()=>{throw new Error('Injected failure before observations');}});
 const error=await failure(invoke(transport));assert.equal(error.response.actual_model_calls,null);
 const record=await pinned(error.response.transport_record);assert.equal(record.start_uncertain,true);assert.equal(record.turn_start_dispatch_count,null);
});

test('adapter cancellation retains usage carried directly on a runner error',async()=>{
 const directory=await caseDirectory();const controller=new AbortController();
 const runner=async()=>{
  const error=new Error('Synthetic cancelled runner');error.outputBytes=expectedOutput;
  error.record={status:'cancelled',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:0};
  error.usage={input_tokens:3,output_tokens:2};controller.abort();throw error;
 };
 const transport=factory()({executionMode:'simulation',artifactDirectory:join(directory,'adapter'),workingDirectory:root,runner});
 const error=await failure(invoke(transport,{signal:controller.signal}));
 assert.equal(error.response.status,'cancelled');assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.deepEqual(error.response.usage,{input_tokens:3,output_tokens:2});
});

test('diagnostic redaction removes JSON-escaped secrets and nested representations without damaging JSON',()=>{
 const secret='SYNTHETIC"quote\\path\nline';
 const input=JSON.stringify({message:secret,nested:JSON.stringify({token:secret}),arg:`token=${JSON.stringify(secret)}`,unchanged:'ordinary "quote"'});
 const clean=JSON.parse(redactDiagnosticText(input,[secret]));
 assert.equal(clean.message,'[REDACTED]');assert.deepEqual(JSON.parse(clean.nested),{token:'[REDACTED]'});
 assert.equal(JSON.parse(clean.arg.slice('token='.length)),'[REDACTED]');assert.equal(clean.unchanged,'ordinary "quote"');
 const lines=redactDiagnosticText(input+'\n'+input+'\n',[secret]).trim().split('\n');
 assert.equal(lines.length,2);for(const line of lines)assert.equal(JSON.parse(line).message,'[REDACTED]');
 assert.equal(redactDiagnosticText('prefix '+secret+' suffix',[secret]),'prefix [REDACTED] suffix');
});

test('diagnostic redaction treats secret matches as values rather than JSON escape syntax or numeric literals',()=>{
 const input=JSON.stringify({path:'left\\right',unchanged:'ordinary "quote"',numeric:0,text:'0'});
 const redacted=redactDiagnosticText(input,['\\','0']);
 assert.doesNotThrow(()=>JSON.parse(redacted),'Redaction must leave valid JSON');
 assert.deepEqual(JSON.parse(redacted),{path:'left[REDACTED]right',unchanged:'ordinary "quote"',numeric:0,text:'[REDACTED]'});
});

test('escaped config and provider secrets are absent from decoded diagnostic JSONL and records',async()=>{
 const directory=await caseDirectory(),secret='SYNTHETIC"quote\\path\nline';
 const response=await fakeRunner('escaped-credential',{provider:{syntheticBearer:secret}})({inputBytes,artifactDirectory:join(directory,'app-server'),workingDirectory:root,instructions:system});
 assert.deepEqual(response.outputBytes,expectedOutput);
 const stdout=(await readFile(join(directory,'app-server','stdout.raw.jsonl'),'utf8')).trim().split('\n').map(JSON.parse);
 const warning=stdout.find(entry=>entry.method==='warning').params;
 assert.equal(warning.message,'[REDACTED]');assert.deepEqual(JSON.parse(warning.nested),{token:'[REDACTED]'});
 const record=JSON.parse(await readFile(response.transport.record_ref,'utf8'));
 assert.equal(record.warnings[0].message,'[REDACTED]');assert.deepEqual(JSON.parse(record.warnings[0].nested),{token:'[REDACTED]'});
 const invocation=JSON.parse(await readFile(join(directory,'app-server','invocation.json'),'utf8'));
 const arg=invocation.args.find(value=>value.includes('experimental_bearer_token='));
 assert.equal(JSON.parse(arg.slice(arg.indexOf('=')+1)),'[REDACTED]');
 assert.ok(!(await readFile(join(directory,'app-server','stderr.raw.txt'),'utf8')).includes(secret));
});

for(const name of ['output.raw.json','stdout.raw.jsonl','stdin.raw.jsonl','stderr.raw.txt','transport.json'])test(`App Server ${name} persistence failure retains received bytes and accounting in a failed envelope`,async()=>{
 const directory=await caseDirectory(),artifactDirectory=join(directory,'app-server');
 const error=await failure(fakeRunner()({inputBytes,artifactDirectory,workingDirectory:root,instructions:system,onEvent:async event=>{if(event.type==='turn_started')await mkdir(join(artifactDirectory,name));}}));
 assert.ok(error.response,'Persistence failure must have a transport response envelope');
 assert.equal(error.name,'TransportError');assert.equal(error.record.status,'failed');
 assert.deepEqual(error.response.outputBytes,expectedOutput);assert.equal(error.response.usage.output_tokens,4);
 assert.equal(error.record.output_present,true);assert.equal(error.record.output_sha256,hash(expectedOutput));
 assert.equal(error.record.turn_start_dispatch_count,1);assert.equal(error.record.turn_start_acknowledged_count,1);assert.equal(error.record.automatic_retries,0);
 assert.ok(error.record.persistence_errors.some(item=>item.artifact===name));
 assert.equal(error.record.output_persisted,name!=='output.raw.json');
 if(name==='transport.json')assert.equal(error.record.record_ref,null,'An unavailable record must not be advertised as persisted');
 else assert.equal(JSON.parse(await readFile(error.record.record_ref,'utf8')).status,'failed');
});

for(const name of ['output.raw.json','transport.json'])test(`adapter retains App Server ${name} save failure and pins source observations`,async()=>{
 const directory=await caseDirectory(),adapterDirectory=join(directory,'adapter');
 const runner=options=>fakeRunner()({...options,onEvent:async event=>{if(event.type==='turn_started')await mkdir(join(options.artifactDirectory,name));await options.onEvent?.(event);}});
 const transport=factory()({executionMode:'simulation',artifactDirectory:adapterDirectory,workingDirectory:root,runner});
 const error=await failure(invoke(transport));
 assert.ok(error.response);assert.equal(error.response.status,'failed');assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.equal(error.response.actual_model_calls,0);assert.equal(error.response.simulated_model_calls,1);assert.equal(error.response.usage.output_tokens,4);
 const record=await pinned(error.response.transport_record),source=await pinned(record.source_transport_record);
 assert.equal(record.output_present,true);assert.equal(source.turn_start_dispatch_count,1);
 assert.ok(source.persistence_errors.some(item=>item.artifact===name));
});

for(const name of ['output.raw.json','transport.json'])test(`adapter's own ${name} save failure keeps raw response and counts in a failed envelope`,async()=>{
 const directory=await caseDirectory(),adapterDirectory=join(directory,'adapter');
 const runner=options=>fakeRunner()({...options,onEvent:async event=>{if(event.type==='turn_started')await mkdir(join(adapterDirectory,name));await options.onEvent?.(event);}});
 const transport=factory()({executionMode:'simulation',artifactDirectory:adapterDirectory,workingDirectory:root,runner});
 const error=await failure(invoke(transport));
 assert.ok(error.response,'Adapter persistence failure must preserve the response envelope');
 assert.equal(error.response.status,'failed');assert.deepEqual(error.response.outputBytes,expectedOutput);
 assert.equal(error.response.simulated_model_calls,1);assert.equal(error.response.usage.output_tokens,4);
 assert.ok(error.record.persistence_errors.some(item=>item.artifact===name));
 assert.equal((await pinned(error.record.source_transport_record)).turn_start_dispatch_count,1);
 if(name==='transport.json')assert.equal(error.response.transport_record,null);
 else assert.equal((await pinned(error.response.transport_record)).status,'failed');
});
