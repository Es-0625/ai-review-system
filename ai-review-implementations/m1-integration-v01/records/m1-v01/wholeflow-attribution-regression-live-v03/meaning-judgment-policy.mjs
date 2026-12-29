import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {ROOT,freeze,hash} from './core.mjs';
const raw=fs.readFileSync(path.join(ROOT,'meaning-judgment-policy.json'));
const policy=freeze(JSON.parse(raw));
export const MEANING_POLICY_VERSION=policy.policy_id;
export function renderMeaningPolicy(){
 return ['[의미 판정 상태 구분 — '+MEANING_POLICY_VERSION+']',policy.scope,...policy.rules,'[의미 판정 상태 구분 끝 — '+MEANING_POLICY_VERSION+']'].join('\n');
}
export function meaningPolicyEnvelope(){return {version:MEANING_POLICY_VERSION,sha256:hash(raw),text:renderMeaningPolicy()};}
export function validateMeaningPolicyRequest(request){
 try{assert.equal(request?.kind,'model_semantic_review_request');assert.equal(request.phase,'semantic');assert.deepEqual(request.meaning_judgment_policy,meaningPolicyEnvelope());}
 catch(cause){const error=new Error('Missing, changed or incompatible meaning judgment policy binding',{cause});error.code='MEANING_POLICY_BINDING_INVALID';throw error;}
 return true;
}
export function attachMeaningPolicy(request){
 assert.ok(request&&typeof request==='object');assert.equal(Object.hasOwn(request,'meaning_judgment_policy'),false,'Meaning judgment policy already attached');
 const next={...structuredClone(request),meaning_judgment_policy:meaningPolicyEnvelope()};validateMeaningPolicyRequest(next);return next;
}
export function stripMeaningPolicy(request){validateMeaningPolicyRequest(request);const base=structuredClone(request);delete base.meaning_judgment_policy;return base;}
export function meaningPolicyDocument(){return '# 사실 상태와 의미 판정 상태 구분 0.1\n\n'+renderMeaningPolicy()+'\n\n이 문서는 meaning-judgment-policy.json에서 생성한다. 모델과 호스트는 동일한 버전·정책 지문·본문을 받는다. 이 규칙은 자연어 판정을 자동 분류하는 코드가 아니다.\n';}
export function checkMeaningPolicyDocument(){assert.equal(fs.readFileSync(path.join(ROOT,'MEANING-JUDGMENT.md'),'utf8'),meaningPolicyDocument());return true;}
