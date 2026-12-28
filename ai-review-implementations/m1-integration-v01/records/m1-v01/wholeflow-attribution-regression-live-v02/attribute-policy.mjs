import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {ROOT,read,freeze,bytes} from './core.mjs';

export const ATTRIBUTE_POLICY=freeze(read(path.join(ROOT,'attribute-policy.json')));
export const ATTRIBUTE_POLICY_VERSION=ATTRIBUTE_POLICY.schema_version;
export const ASSESSMENT_VERSION='F01-ATTRIBUTION-ASSESSMENT-0.2';
export const ATTRIBUTE_FIELDS=Object.freeze(['authorship','ownership','use_permission','source']);
assert.equal(ATTRIBUTE_POLICY_VERSION,'F01-ATTRIBUTION-STATES-0.2');
assert.deepEqual(Object.keys(ATTRIBUTE_POLICY.fields),ATTRIBUTE_FIELDS);
for(const field of ATTRIBUTE_FIELDS){
 const spec=ATTRIBUTE_POLICY.fields[field];
 assert.ok(spec.label&&spec.selection&&Object.keys(spec.states).length);
 assert.ok(Object.values(spec.states).every(v=>typeof v==='string'&&v.trim()));
}
export const OBSERVED_ATTRIBUTES_SCHEMA=freeze({
 $schema:'https://json-schema.org/draft/2020-12/schema',
 title:ATTRIBUTE_POLICY_VERSION,
 description:ATTRIBUTE_POLICY.purpose,
 type:'object',additionalProperties:false,required:[...ATTRIBUTE_FIELDS],
 properties:Object.fromEntries(ATTRIBUTE_FIELDS.map(field=>[field,{
  type:'string',enum:Object.keys(ATTRIBUTE_POLICY.fields[field].states),
  description:ATTRIBUTE_POLICY.fields[field].selection,
  oneOf:Object.entries(ATTRIBUTE_POLICY.fields[field].states).map(([value,description])=>({const:value,description}))
 }]))
});
export function attributeSchemaFor(phase){
 assert.ok(['calibration','generation'].includes(phase));
 return {type:'object',required:['schema_version','attribute_policy_version','status','observed_attributes'],
  properties:{schema_version:{const:ASSESSMENT_VERSION},attribute_policy_version:{const:ATTRIBUTE_POLICY_VERSION},status:{enum:['determined','undetermined']}},
  oneOf:phase==='calibration'?[{properties:{observed_attributes:{type:'null'}}}]:[
   {properties:{status:{const:'determined'},observed_attributes:OBSERVED_ATTRIBUTES_SCHEMA}},
   {properties:{status:{const:'undetermined'},observed_attributes:{type:'null'}}}
  ]};
}
export function renderAttributeInstructions(){
 const lines=['Attribute policy: '+ATTRIBUTE_POLICY_VERSION,ATTRIBUTE_POLICY.purpose,...ATTRIBUTE_POLICY.interpretation];
 for(const field of ATTRIBUTE_FIELDS){
  const spec=ATTRIBUTE_POLICY.fields[field];
  lines.push(field+': '+Object.keys(spec.states).join(' | '));
  for(const [value,meaning] of Object.entries(spec.states))lines.push('  '+value+' = '+meaning);
  lines.push('  선택: '+spec.selection);
 }
 lines.push('A/calibration: observed_attributes=null. B/generation determined: exactly the four fields above. If genuinely undetermined, retain observed_attributes=null and explain; the run remains held.');
 lines.push('Submit schema_version='+ASSESSMENT_VERSION+' and attribute_policy_version='+ATTRIBUTE_POLICY_VERSION+'. Never rewrite a rejected submission or silently normalize a value.');
 return lines.join('\n');
}
function fail(code,stage,fields){
 const message=stage+': '+fields.map(f=>f.field+' received='+JSON.stringify(f.received)+'; '+f.reason).join('; ');
 const error=new Error(message);error.code=code;
 error.attribution_details={policy_version:ATTRIBUTE_POLICY_VERSION,stage,fields:structuredClone(fields)};
 throw error;
}
export function validateAssessmentVersion(a){
 const fields=[];
 for(const [field,expected] of Object.entries({schema_version:ASSESSMENT_VERSION,attribute_policy_version:ATTRIBUTE_POLICY_VERSION})){
  if(a?.[field]!==expected)fields.push({field,received:a?.[field]??null,expected,reason:'Version must match this package; no implicit upgrade.'});
 }
 if(fields.length)fail('ATTRIBUTION_POLICY_VERSION_MISMATCH','host_attribute_contract',fields);
}
export function validateObservedAttributes(value,{fixed=false}={}){
 const issues=[],stage=fixed?'fixed_attribute_schema':'host_attribute_schema';
 if(!value||typeof value!=='object'||Array.isArray(value))issues.push({field:'observed_attributes',received:value??null,reason:'Exactly four named attribute fields are required.'});
 else{
  for(const field of ATTRIBUTE_FIELDS){
   const allowed=Object.keys(ATTRIBUTE_POLICY.fields[field].states);
   if(!Object.hasOwn(value,field)||!allowed.includes(value[field]))issues.push({
    field,received:value[field]??null,allowed_values:allowed,reason:ATTRIBUTE_POLICY.fields[field].selection
   });
  }
  for(const field of Object.keys(value))if(!ATTRIBUTE_FIELDS.includes(field))issues.push({field,received:value[field],reason:'Unknown attribute field; no additional properties.'});
 }
 if(issues.length)fail(fixed?'FIXED_ATTRIBUTION_STATE_INVALID':'ATTRIBUTION_STATE_INVALID',stage,issues);
 return value;
}
export function compareObservedAttributes(actual,expected){
 validateObservedAttributes(actual);validateObservedAttributes(expected,{fixed:true});
 const differences=ATTRIBUTE_FIELDS.filter(f=>actual[f]!==expected[f]).map(field=>({
  field,received:actual[field],expected:expected[field],reason:'Allowed state differs from the fixed criterion. Original observations and criterion are retained.'
 }));
 if(differences.length)fail('ATTRIBUTION_EXPECTATION_MISMATCH','host_attribute_expectation',differences);
 return true;
}
export function renderAttributePolicyMarkdown(){
 const lines=['# 속성별 상태 규약 0.2','','정책 버전: '+ATTRIBUTE_POLICY_VERSION,'',ATTRIBUTE_POLICY.purpose,'',
 '이 문서는 attribute-policy.json에서 생성한다. 호스트의 관측 속성 부분 스키마와 실제 지침도 같은 정의를 사용한다. 전체 평가의 의미 정확성을 자동 증명하는 규약이 아니다.','',
 '## 공통 해석','',...ATTRIBUTE_POLICY.interpretation.map(x=>'- '+x),'','## 필드별 허용값','','| 필드 | 상태 | 의미 |','|---|---|---|'];
 for(const field of ATTRIBUTE_FIELDS)for(const [value,meaning] of Object.entries(ATTRIBUTE_POLICY.fields[field].states))lines.push('| '+field+' | '+value+' | '+meaning+' |');
 for(const field of ATTRIBUTE_FIELDS)lines.push('','### '+field,'',ATTRIBUTE_POLICY.fields[field].selection);
 lines.push('','## 일반 예시','');
 for(const x of ATTRIBUTE_POLICY.examples)lines.push('- 원문: '+x.source+' 설명: '+x.explanation);
 lines.push('','## 버전과 검사 경계','',
 '호스트 assessment는 '+ASSESSMENT_VERSION+'와 attribute_policy_version='+ATTRIBUTE_POLICY_VERSION+'를 제출한다. A는 observed_attributes=null이다. B의 determined는 네 필드를 모두 제출하고, undetermined는 null과 공개 이유를 제출하며 보류된다.',
 '잘못된 값은 ATTRIBUTION_STATE_INVALID, 허용된 값과 고정 기대의 차이는 ATTRIBUTION_EXPECTATION_MISMATCH로 구분한다. 필드·제출값·허용값 또는 기대값·공개 이유를 남긴다. 사례별 기대표는 호스트 요청에 넣지 않는다.',
 '명시적 근거가 현재 어휘 범위를 넘거나 해석이 불확실하면 status=undetermined와 이유로 보류한다. 자동 보정은 없다. 문장에 귀속 사실이 있는지, 가정과 사실을 제대로 구분했는지는 호스트 AI 대조와 사용자 최종 의미 판단의 영역이다.','');
 return lines.join('\n');
}
export function writeOrCheckAttributeArtifacts({checkOnly=false}={}){
 const artifacts={'attribute-schema.json':bytes(OBSERVED_ATTRIBUTES_SCHEMA),'ATTRIBUTE-STATES.md':Buffer.from(renderAttributePolicyMarkdown())};
 for(const [name,content] of Object.entries(artifacts)){
  const file=path.join(ROOT,name);
  if(checkOnly)assert.deepEqual(fs.readFileSync(file),content,'Generated attribute artifact differs: '+name);
  else fs.writeFileSync(file,content);
 }
 return Object.keys(artifacts);
}
