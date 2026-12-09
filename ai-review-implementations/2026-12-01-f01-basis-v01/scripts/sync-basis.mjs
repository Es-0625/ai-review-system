import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {SUMMARY_BASIS_VERSION,renderSummaryBasisRules} from '../candidate/src/summary-basis.mjs';
const file=new URL('../candidate/basis/f01-contract-v03/prompts.md',import.meta.url);
const old=await readFile(file,'utf8'),block=renderSummaryBasisRules();
const previous='basis는 user_explicit/user_confirmed/provided_claim/assistant_proposal이다.';
const start=`[근거 분류 출력 규칙 — ${SUMMARY_BASIS_VERSION}]`,end=`[근거 분류 출력 규칙 끝 — ${SUMMARY_BASIS_VERSION}]`;
let current;
if(old.includes(start)){
 assert.equal(old.split(start).length,2);assert.equal(old.split(end).length,2);
 current=old.slice(0,old.indexOf(start))+block+old.slice(old.indexOf(end)+end.length);
}else{
 assert.equal(old.split(previous).length,2,'One original basis definition required');current=old.replace(previous,block);
 current=`> 추가 적용: ${SUMMARY_BASIS_VERSION} / 기존 F01-PROMPT-0.7·F01-RULES-0.7·CONTRACT-0.3 의미 유지. 허용값 공통 정의와 기존 항목 복사 지침 보완.\n\n`+current;
}
if(current!==old)await writeFile(file,current);
console.log(JSON.stringify({basis_version:SUMMARY_BASIS_VERSION,changed:current!==old,model_calls:0}));
