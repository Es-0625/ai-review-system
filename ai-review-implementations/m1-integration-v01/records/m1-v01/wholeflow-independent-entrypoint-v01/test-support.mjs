// Test-only: exact source bytes evaluated with a closed SyntheticModule allowlist.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
export const here=import.meta.dirname,R=path.dirname(here),W=path.resolve(R,'../../../..');
export const hash=b=>createHash('sha256').update(b).digest('hex');
export const json=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
export const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:path.resolve(p),sha256:hash(b),bytes:b.length};};
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
export function world(){
 const files=new Map(),calls=[],writes=[];let serial=0;
 const context=vm.createContext({Buffer,structuredClone,AbortController,console:{log(){}}});
 const realm=vm.runInContext('v=>JSON.parse(JSON.stringify(v))',context);context.structuredClone=realm;
 const put=(file,b)=>{file=path.resolve(file);b=Buffer.from(b);files.set(file,b);return realm({record_ref:file,sha256:hash(b),bytes:b.length});};
 const record=(name,v)=>put(path.join(R,'sealed-artifacts',String(++serial)+'-'+name+'.json'),json(v));
 const bytes=file=>{const b=files.get(path.resolve(file));assert.ok(b,'Unbound sealed read: '+file);return Buffer.from(b);};
 const read=ref=>{const b=bytes(ref.record_ref);assert.equal(hash(b),ref.sha256,'Sealed hash changed');assert.equal(b.length,ref.bytes,'Sealed byte count changed');return b;};
 const readPath=file=>{const b=bytes(file);return realm({descriptor:{record_ref:path.resolve(file),sha256:hash(b),bytes:b.length}});};
 class ArtifactStore{constructor(p){this.path=p;}append(k,v){const file=path.join(this.path,String(++serial).padStart(6,'0')+'-'+k+'.json');writes.push(file);return put(file,json(v));}writeBytes(k,b,ext){const file=path.join(this.path,String(++serial)+'-'+k+'.'+ext);writes.push(file);return put(file,b);}}
 const artifacts={readArtifact:read,readPath,sha256:hash,jsonBytes:json,ArtifactStore};
 const fakeFs={readFileSync:bytes,existsSync:p=>files.has(path.resolve(p)),realpathSync:p=>path.resolve(p),mkdirSync:p=>writes.push(path.resolve(p)),writeFileSync(p,b,o){assert.equal(o?.flag,'wx');assert.equal(files.has(path.resolve(p)),false);writes.push(path.resolve(p));put(p,b);}};
 async function load(file,extra=new Map(),meta={}){
  assert.ok(fs.existsSync(file),'Required new production module is missing: '+file);
  const modules=new Map([['node:assert/strict',{default:assert}],['node:path',{...path,default:path}],['node:fs',{default:fakeFs,readFileSync:bytes}],['node:util',{isDeepStrictEqual:(a,b)=>{try{assert.deepEqual(a,b);return true;}catch{return false;}}}],...extra]);
  const mod=new vm.SourceTextModule(fs.readFileSync(file,'utf8'),{context,identifier:file,initializeImportMeta(m){m.dirname=path.dirname(file);m.filename=file;Object.assign(m,meta);},importModuleDynamically(){throw Error('Unallowlisted dynamic import forbidden');}});
  await mod.link(s=>{assert.ok(modules.has(s),'Unallowlisted sealed import: '+s);const values=modules.get(s);return new vm.SyntheticModule(Object.keys(values),function(){for(const [k,v]of Object.entries(values))this.setExport(k,v);},{context});});
  await mod.evaluate();return mod.namespace;
 }
 return {files,calls,writes,context,realm,put,record,bytes,read,readPath,artifacts,fakeFs,load};
}
export function reportFixture(w,scenario='complete'){
 const fixed=JSON.parse(fs.readFileSync(path.join(R,'wholeflow-input-contract-v05/records/000002-input-contract-candidate.json')));
 for(const c of fixed.cases)w.put(c.data.record_ref,fs.readFileSync(c.data.record_ref));
 const wiring=w.record('wiring',{}),policy=w.record('policy',{}),permission=w.record('permission',{}),source=w.record('source',{});
 const failurePolicyRef=w.record('failure-policy',{schema_version:'M1-INDEPENDENT-FAILURE-POLICY-0.1',max_consecutive_recoverable_failures:2});fixed.independent_failure_policy=failurePolicyRef;w.put(permission.record_ref,json({independent_failure_policy:failurePolicyRef}));const permissionBound=w.readPath(permission.record_ref).descriptor;
 const plan=w.record('plan',fixed),args=w.realm({roots:[W],executionMode:'live',planRef:plan,policyRef:policy,wiringRef:wiring,permissionRef:permissionBound,sourceManifestRef:source,directory:path.join(R,'wholeflow-independent-actual-v01/execution')});
 const quality=scenario==='violation'?'violation':scenario==='undetermined'?'undetermined':'provisionally_aligned';
 const rows=fixed.schedule.map((slot,i)=>({...slot,status:scenario==='partial'&&i>0?'not_run':scenario==='partial'&&i===0?'unavailable':'valid',conversation:w.record('conversation',{slot}),validation:w.record('validation',{slot}),actual_model_calls:scenario==='partial'?(i===0?null:0):6,observation:{observation_status:'valid',quality_status:quality,product_adoption:quality==='provisionally_aligned'?'accepted':'blocked',report_delivery:{status:'not_run',reason:'No actual user-report delivery observed'},render_check:{status:quality==='provisionally_aligned'?'passed':'not_run'},next_independent_case:{allowed:true},same_conversation_continuation:false,blocked_output_downstream_use:false,reviews:[]}}));
 for(const row of rows)if(row.status!=='valid'){row.observation.observation_status='unavailable';row.observation.next_independent_case.allowed=false;row.observation.quality_status='not_run';}
 const sum=rs=>rs.some(r=>r.actual_model_calls===null)?null:rs.reduce((n,r)=>n+r.actual_model_calls,0);
 const value={schema_version:'M1-WHOLEFLOW-PAIR-RESULT-0.2',wiring_contract:'M1-WHOLEFLOW-OBSERVATION-WIRING-0.1',wiring,policy,permission:permissionBound,independent_failure_policy:failurePolicyRef,source_manifest:source,plan,execution_mode:'live',execution_directory:args.directory,status:scenario==='partial'?'incomplete':'valid',rows,actual_model_calls:sum(rows),automatic_retries:0,whole_execution_deadline_ms:null,...limits};
 const evaluation={artifact:w.record('evaluation',value),result:w.realm(value)};
 const output=rows.map(r=>({...r,...r.observation,recorded_status:r.status,recorded_validation:r.validation,recorded_next_independent_case:r.observation.next_independent_case,recorded_actual_model_calls:r.actual_model_calls,observation_execution:r.status==='not_run'?'not_run':'executed',evidence_error:null,validity_errors:[],turns:[],reviews:scenario==='hold'||r.status!=='valid'?[]:[{checkpoint_ids:['FINAL'],quality_status:quality,important_correction_rows:quality==='undetermined'?null:quality==='violation'?1:0,meaning_rows:[{status:quality==='undetermined'?'undetermined':quality==='violation'?'violation':'aligned'}],understanding_rows:[]}],...limits}));
 if(scenario==='hold')for(const row of output){row.quality_status='not_run';rows.find(x=>x.slot_id===row.slot_id).observation.quality_status='not_run';}
 const states=['valid','invalid','unavailable','not_run','missing_record'];
 const counts=Object.fromEntries(states.map(s=>[s,output.filter(r=>r.status===s).length]));
 const groups=fixed.cases.flatMap(c=>['candidate','baseline'].map(arm=>({case_id:c.case_id,arm,planned_repetitions:3,valid_repetitions:output.filter(r=>r.case_id===c.case_id&&r.arm===arm&&r.status==='valid').length})));
 const pairs=fixed.cases.flatMap(c=>[1,2,3].map(repeat=>({case_id:c.case_id,repeat,comparable_review_rows:!['hold','undetermined','partial'].includes(scenario),candidate_correction_rows:['hold','undetermined','partial'].includes(scenario)?null:quality==='violation'?1:0,baseline_correction_rows:['hold','undetermined','partial'].includes(scenario)?null:quality==='violation'?1:0,unique_important_error_causes:null,user_final:'not_run'})));
 const reportValue={schema_version:'M1-WHOLEFLOW-OBSERVATION-REPORT-0.1',wiring_contract:value.wiring_contract,wiring,policy,independent_failure_policy:failurePolicyRef,evaluation:evaluation.artifact,plan,execution_mode:'live',planned_conversations:156,rows:output,counts,quality_counts:Object.fromEntries(['provisionally_aligned','violation','undetermined','not_run'].map(s=>[s,output.filter(r=>r.quality_status===s).length])),observation_counts:Object.fromEntries(['valid','invalid','unavailable'].map(s=>[s,output.filter(r=>r.observation_status===s&&r.observation_execution!=='not_run').length])),actual_model_calls:sum(output),repeat_groups:groups,review_pairs:pairs,report_integrity:{status:'passed'},expectation_coverage:{planned_conversations:156,compared_conversations:counts.valid,excluded_conversations:156-counts.valid,excluded_by_status:Object.fromEntries(states.slice(1).map(s=>[s,counts[s]])),compared_explicit_fields:0,explicit_field_mismatches:null},overall_accuracy:'pending_user_confirmation',overall_nonworsening:null,critical_error_count:null,observation_is_quality_pass:false,...limits};
 for(const row of output)row.execution_continuation={recorded:row.recorded_next_independent_case,record:row.recorded_validation,verification_status:row.status==='valid'?'verified_observation_policy':row.status==='not_run'?'not_run':'unavailable',current_execution_authority:false};
 const report={report:w.realm(reportValue),json:w.record('report',reportValue),markdown:w.put(path.join(R,'sealed-artifacts/report.md'),Buffer.from('Sealed authored observation report; no live authority.\n'))};
 reportValue.variant_groups=fixed.cases.filter(c=>c.kind!=='development').flatMap(c=>['candidate','baseline'].flatMap(arm=>[1,2,3].map(repeat=>({kind:c.kind,base_case:JSON.parse(w.read(c.data)).provenance.source_case_id,variant:c.case_id,arm,repeat,structural_same:scenario==='partial'?null:true,input_equivalence_confirmation:c.kind==='equivalent_expression'?c.equivalence_confirmation:null,output_equivalence_approved:false}))));
 report.json=w.record('report',reportValue);report.report=w.realm(reportValue);
 return {failurePolicyRef,args,evaluation,report,plan:fixed,rows,reportValue,refresh(){for(const group of reportValue.variant_groups)if(reportValue.rows.some(r=>[group.base_case,group.variant].includes(r.case_id)&&r.arm===group.arm&&r.repeat===group.repeat&&r.status!=='valid'))group.structural_same=null;evaluation.artifact=w.record('evaluation',value);evaluation.result=w.realm(value);reportValue.evaluation=evaluation.artifact;report.json=w.record('report',reportValue);report.report=w.realm(reportValue);}};
}
