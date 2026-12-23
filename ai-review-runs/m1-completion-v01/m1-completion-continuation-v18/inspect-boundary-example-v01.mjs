// A hand-authored development example, not a new model output or replacement gold.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {readArtifact,jsonBytes,sha256} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {validateModelOutput} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
const H=import.meta.dirname,W=path.resolve(H,'../../..'),roots=[W],read=ref=>JSON.parse(readArtifact(ref,{roots}));
const old=JSON.parse(fs.readFileSync(path.join(H,'../m1-completion-continuation-v17/terminal-result-v01.json')));
const slot=old.actual_slots.find(s=>s.slot==='D13-R1-candidate'),v=read(slot.validation),c=read(v.conversation),o=read(c.turns[0].outcome_ref),m=read(c.turns[0].monitor_ref),meaning=read(m.meaning_artifact),request=read(meaning.request_ref);
const inputBytes=readArtifact(o.artifacts.input,{roots}),original=read(o.artifacts.output),example=structuredClone(original);
assert.equal(example.unknowns[1].id,'N002');assert.equal(example.completion[2].id,'F01-C03');
const patch=[
 {path:'/unknowns/1/affects',before:original.unknowns[1].affects,after:[]},
 {path:'/unknowns/1/impact',before:original.unknowns[1].impact,after:'대상 선정 뒤의 검토 준비에는 미확인으로 남는다. 현재 상태 판단의 산출물이나 완료 조건에 직접 연결하지 않는다.'},
 {path:'/completion/2/reason',before:original.completion[2].reason,after:'원문은 현재 상태 판단을 요청했지만 그 판단에 포함되어야 할 별도의 내용상 완료 조건은 제시하지 않았다. 후속 검토 기준의 미정과 구분한다.'},
 {path:'/completion/2/unknown_ids',before:original.completion[2].unknown_ids,after:[]},
];
for(const change of patch){const parts=change.path.slice(1).split('/');let target=example;for(const p of parts.slice(0,-1))target=target[p];target[parts.at(-1)]=change.after;}
for(const key of ['decision','questions','next_action'])assert.deepEqual(example[key],original[key]);
assert.equal(example.unknowns[1].blocking,true);assert.deepEqual(example.unknowns[1].depends_on,['N001']);
assert.equal(example.completion[2].result,'not_met');assert.equal(example.completion[3].result,'not_met');
const runtime=read(o.artifacts.runtimeBefore),checked=validateModelOutput({inputBytes,outputBytes:jsonBytes(example),runtimeSnapshot:runtime.observed,state:request.state});
const result={status:checked.automatic.status,scope:'hand_authored_development_example_schema_only',source_input:o.artifacts.input,source_output:o.artifacts.output,
 example_sha256:sha256(jsonBytes(example)),automatic:checked.automatic,semantic:checked.semantic,
 original_source_modified:false,frozen_expectations_modified:false,new_model_calls:0,user_approved_complete_example:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
for(const [name,value]of [['example-patch-v01.json',{source_output:o.artifacts.output,synthetic_development_variant:true,changes:patch,not_frozen_gold:true}],['example-output-v01.json',example],['example-check-v01.json',result]])fs.writeFileSync(path.join(H,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:result.status,semantic:result.semantic.status,new_model_calls:0}));
assert.equal(result.status,'passed');
