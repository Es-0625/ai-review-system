import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,sha256,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {INSTALLED_RUNTIME} from '../transport/runtime.mjs';

export const REQUIRED_CONTROL_TESTS=Object.freeze([
 ...['review','meaning'].flatMap(role=>['pause','cancel','change'].map(control=>`late file ${control} aborts pending ${role} and preserves late bytes`)),
 ...['missing','malformed','invalid'].map(kind=>`late ${kind} control fails closed and interrupts pending transport`),
 'asynchronous current control polling is serialized and drained before later gates',
 'healthy external control keeps both transports running and polling ends on success',
 'factory errors clean up any linked signal before schedule records failure',
 ...['review','meaning'].flatMap(role=>['pause','cancel','change'].map(control=>`file ${control} finishes pending ${role} while asynchronous control never resolves`)),
 'source abort finishes and retains transport error bytes while asynchronous control never resolves',
 ...['resolution','rejection'].map(completion=>`late asynchronous control ${completion} is ignored after cancellation and cleanup`),
 'transport rejection detaches unresolved control while preserving raw bytes and original failure',
 'malformed file detaches unresolved asynchronous control and fails closed'
]);
const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
export function inspectEnvironmentBundle({environment:e,runDirectory,planHash,codeHash,roots}){
 const rows=[],cache=new Map();
 const bytes=name=>{
  if(!e?.observations?.[name])throw new EvidenceError('Missing environment observation: '+name,'unavailable');
  if(!cache.has(name))cache.set(name,readArtifact(e.observations[name],{roots}));return cache.get(name);
 };
 const get=name=>strictParse(bytes(name));
 const check=(id,fn)=>{try{fn();rows.push({id,status:'passed',reason:'실제 관측 파일과 조건 대조 통과'});}catch(error){rows.push({id,status:error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed',reason:error.message});}};
 const sameRuntime=r=>r&&resolve(r.executable??'')===resolve(INSTALLED_RUNTIME.executable)&&r.version===INSTALLED_RUNTIME.version&&r.sha256===INSTALLED_RUNTIME.sha256;
 check('ENV_BINDING',()=>{
  requireValue(e?.schema_version==='N05-ENVIRONMENT-0.2'&&e.source_kind==='actual_local_probe'&&e.readiness_scope==='pre_inference_only','Environment contract/scope mismatch');
  requireValue(resolve(e.directory??'')===resolve(runDirectory)&&e.plan_sha256===planHash&&e.candidate_sha256===codeHash,'Environment target/code/plan mismatch');
  const probe=get('probe');requireValue(probe.kind==='current_environment_probe'&&probe.candidate_sha256===codeHash&&probe.candidate_sha256_after===codeHash&&probe.source_unchanged===true,'Probe source/code binding mismatch');
 });
 check('ENV_EXECUTABLE',()=>{
  const runtime=get('runtime');requireValue(sameRuntime(e.runtime_selection)&&sameRuntime(runtime.runtime),'Selected executable path/version/hash mismatch');
  requireValue(sha256(readFileSync(INSTALLED_RUNTIME.executable))===INSTALLED_RUNTIME.sha256,'Installed executable changed since selection');
 });
 check('ENV_PROBE',()=>{
  const t=get('transport'),r=get('runtime'),p=get('probe');
  requireValue(t.kind==='codex_app_server_transport'&&t.status==='completed'&&t.probe_only===true&&t.turn_start_dispatch_count===0&&t.record_persisted===true,'Transport probe incomplete or made a model dispatch');
  requireValue(r.probe_only===true&&r.evaluation_model_calls===0&&p.status==='passed'&&p.evaluation_model_calls===0,'Probe/runtime results differ');
  requireValue(r.transport_record===e.observations.transport.record_ref&&p.transport_ref===e.observations.transport.record_ref,'Probe points at another transport');
  const sent=bytes('sent_messages').toString('utf8').trim().split(/\r?\n/).filter(Boolean).map(line=>strictParse(Buffer.from(line)));
  requireValue(!sent.some(x=>x.method==='turn/start'),'Unexpected inference in protocol requests');
  const starts=sent.filter(x=>x.method==='thread/start');requireValue(starts.length===1&&equal(starts[0].params,get('thread_params')),'Thread parameters differ from exact sent request');
 });
 check('ENV_AUTHENTICATION',()=>{
  const a=get('transport').environment?.authentication;requireValue(a?.account_present===true&&a.account_type==='chatgpt'&&a.refresh_requested===false,'Authentication unverified or source refresh requested');
 });
 check('ENV_MODEL_METADATA',()=>{
  const t=get('transport'),o=t.environment,c=o?.catalog;
  requireValue(c?.matching?.some(m=>(m.model==='gpt-6.2-astra'||m.id==='gpt-6.2-astra')&&m.supported_reasoning_efforts?.some(x=>x.reasoningEffort==='xhigh')),'Target model/effort not in observed catalog');
  requireValue(o.metadata_warning===false&&!/failed to load models cache|unknown model|fallback model metadata/i.test(bytes('diagnostics').toString('utf8')+JSON.stringify(t.warnings)),'Model metadata warning or missing diagnostic observation');
 });
 check('ENV_SETTINGS',()=>{
  const settings=get('transport').environment?.effective,params=get('thread_params');
  requireValue(settings?.model==='gpt-6.2-astra'&&settings.effort==='xhigh'&&settings.service_tier==='default'&&settings.provider==='n02_openai','Effective model/effort/tier/provider mismatch');
  requireValue(params.model===settings.model&&params.serviceTier===settings.service_tier&&params.modelProvider===settings.provider&&params.allowProviderModelFallback===false,'Requested settings/fallback policy mismatch');
 });
 check('ENV_INSTRUCTIONS',()=>{
  const sources=get('transport').environment?.instruction_sources,p=get('thread_params');
  requireValue(Array.isArray(sources)&&sources.length===0,'Additional instruction sources present or unavailable');
  requireValue(p.baseInstructions===bytes('instructions').toString('utf8')&&p.developerInstructions===''&&p.config?.project_doc_max_bytes===0,'Instruction bytes or project isolation mismatch');
 });
 check('ENV_TOOLS',()=>{
  const t=get('transport'),m=t.environment?.mcp_inventory,p=get('thread_params');
  requireValue(Array.isArray(m?.servers)&&m.next_cursor===null&&m.servers.every(s=>s.explicitly_disabled===true&&s.tool_count===0&&s.resource_count===0&&s.resource_template_count===0),'MCP tool/resource observation incomplete or nonempty');
  requireValue(['environments','dynamicTools','selectedCapabilityRoots'].every(k=>Array.isArray(p[k])&&p[k].length===0)&&p.ephemeral===true,'Environment/dynamic tool/capability roots not empty');
  requireValue(Array.isArray(t.tool_events)&&t.tool_events.length===0,'Unexpected tool event or missing observation');
 });
 check('ENV_ISOLATION',()=>{
  const i=get('runtime').isolation;requireValue(i?.kind==='isolated_access_snapshot'&&i.permissions?.status==='passed'&&i.cleanup_status==='passed'&&i.source_auth_unchanged===true&&i.refresh_credential_copied===false&&i.config_copied===false,'Isolated runtime/private permissions/source preservation/cleanup unverified');
 });
 check('ENV_CONTROL',()=>{
  const c=get('control');requireValue(c.schema_version==='N05-CONTROL-CHECK-0.1'&&c.candidate_sha256===codeHash,'Current control proof binding mismatch');
  const raw=strictParse(readArtifact(c.raw_test_record,{roots}));
  requireValue(raw.full_suite===true&&raw.candidate_sha256===codeHash&&raw.candidate_sha256_after===codeHash&&raw.exit_code===0&&raw.failed===0&&raw.actual_model_calls===0,'Control checks do not bind a passing full local suite');
  requireValue(REQUIRED_CONTROL_TESTS.every(name=>(raw.stdout??'').split(/\r?\n/).some(line=>line.startsWith('✔ '+name+' ('))),'Required pending-control/cleanup cases missing from actual passing output');
 });
 return rows;
}
