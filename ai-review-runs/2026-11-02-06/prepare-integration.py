from pathlib import Path
root=Path(__file__).resolve().parent
s=(root/"format-checks.test.mjs").read_text(encoding="utf-8-sig").split("function fails(")[0]
extra=r"""
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {validateRun} from './stage-validator.mjs';
import {calculateTime} from './protocol-checks.mjs';
const root=fileURLToPath(new URL('.',import.meta.url)),base=path.join(root,'development-fixture');
const save=(name,value)=>{const p=path.join(base,name);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,JSON.stringify(value,null,2)+'\n');};
const input=(name,payload)=>{save('payloads/'+name+'.json',payload);const p=path.join(base,'inputs/'+name+'.md');fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,'~~~json\n'+JSON.stringify(payload)+'\n~~~\n');};
const f=fixture(),config=JSON.parse(fs.readFileSync(path.join(root,'round-1/case-a/run-config.json')));
f.packet=config.packet;
const rows=f.packet.evidence.find(x=>x.id==='E2-A').records.time_components;
const time=calculateTime(rows,rows.map(x=>x.user_id),{vs_current:0.8,vs_rule:0.8}).calculation;
for(const o of [f.plan,...f.reports,f.summary])Object.assign(o,{case_id:f.packet.case_id,context_version:4});
for(const r of f.reports)if(['C2','C6'].includes(r.criterion_id))r.time_calculation=time;
f.summary.time_calculation=time;
Object.assign(f.summary.readiness.implementation_prompt,{ready:false,missing_inputs:['implementation_spec','executable_assets','runtime_contract'],reason:'개발 fixture: 제공 상태 대조'});
f.summary.ready_for_implementation_prompt=false;
save('run-config.json',config);save('outputs/01-plan.json',f.plan);
input('01-plan',{phase:'plan',case_packet:f.packet});
for(const r of f.reports){save('outputs/02-'+r.criterion_id+'.json',r);input('02-'+r.criterion_id,{phase:'review',case_packet:f.packet,assignment:f.plan.assignments.find(x=>x.criterion_id===r.criterion_id)});}
const files=['outputs/01-plan.json',...f.reports.map(r=>'outputs/02-'+r.criterion_id+'.json')];
save('handoff-ledger.json',{files:files.map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(base,p))).digest('hex')}))});
input('03-synthesize',{phase:'synthesize',case_packet:f.packet,review_plan:f.plan,review_results:f.reports,execution_records:f.plan.assignments.map(a=>({assignment_id:a.assignment_id,context_version:4,state:'응답 수신'}))});
const records=[];
for(const [label,mutate,expected] of [
 ['valid_full_handoff',s=>{},true],
 ['reject_string_conflict_check',s=>{s.conflicts=[{issue:'개발용 충돌',criterion_ids:['C1'],positions:[position(),position()],resolution_status:'unresolved',resolution_reason:'개발 fixture',next_check:'문자열은 잘못됨'}];},false],
 ['reject_forged_implementation_ready',s=>{s.ready_for_implementation_prompt=true;s.readiness.implementation_prompt.ready=true;},false],
 ['reject_readiness_reason_alias',s=>{s.readiness.implementation_prompt.readiness_reason='별칭';delete s.readiness.implementation_prompt.reason;},false],
 ['reject_malformed_nested_value',s=>{s.coverage='잘못된 배열';},false]
]){
 const s=structuredClone(f.summary);mutate(s);save('outputs/03-synthesize.json',s);
 const result=validateRun(base,'all');records.push({label,expected,actual:result.pass,errors:result.summary?.errors??result.errors});
 assert.equal(result.pass,expected,label);process.exitCode=0;
}
save('outputs/03-synthesize.json',f.summary);
const result=validateRun(base,'all');assert.equal(result.pass,true);process.exitCode=0;
fs.writeFileSync(path.join(root,'integration-validation.json'),JSON.stringify({pass:true,development_only:true,checks:records},null,2)+'\n');
"""
extra=extra.replace("const time=calculateTime", "const realTime=calculateTime").replace("r.time_calculation=time;", "r.time_calculation=realTime;").replace("f.summary.time_calculation=time;","f.summary.time_calculation=realTime;")
(root/"integration-check.mjs").write_text(s+extra.replace("~~~",chr(96)*3),encoding="utf-8")

