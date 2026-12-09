import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {RULES,renderSharedRules} from '../candidate/src/rules.mjs';
const root=new URL('../',import.meta.url);
const block=/\[공통 행동 규칙 — F01-RULES-0\.6\][\s\S]*?\[공통 행동 규칙 끝 — F01-RULES-0\.6\]/g;
for(const file of ['candidate/basis/f01-contract-v03/prompts.md','docs/semantic-review-rules.md']) {
  const old=await readFile(new URL(file,root),'utf8');assert.equal([...old.matchAll(block)].length,1);
  let current=old.replace(block,renderSharedRules()).replaceAll('N02-F01-0.5','N02-F01-0.6').replaceAll('F01-RULES-0.6','F01-RULES-0.7').replaceAll('F01-PROMPT-0.6','F01-PROMPT-0.7');
  if(file.startsWith('docs/')){
    current=current.replace('# 의미 대조 규칙 0.4','# 의미 대조 규칙 0.5').replace('2026-11-29 · Asia/Seoul.','2026-11-30 · Asia/Seoul.');
    const additions='\n[표시·인계 보완 대조]\nM03은 실제로 후속 확인할 비차단 과제와 단순 선택적 예시를 구분하고 unknowns 누락·차단 오분류를 대조한다. 등록된 과제가 없다는 자동 표시는 자연어에 남은 과제가 전혀 없다는 증명이 아니다.\nM05는 C05.unknown_ids와 현재 open 비차단 과제의 대응, impact의 비차단 이유, resolution.detail의 실제 처리 방법을 대조한다. C03·C04 판단과 혼합하지 않는다.\nM06은 과제 refs를 확인된 사실의 증거로 승격하지 않았는지, AI 잠정 판단을 사용자 최종 확인으로 기록하지 않았는지 대조한다. user_final_status=not_run을 유지한다.\n';
    current=current.replace(/(```text\r?\n)([\s\S]*?)(\r?\n```)/,(_,a,b,c)=>a+b+additions+c);
    await writeFile(new URL('basis/semantic-review-rules-v05.raw.txt',root),current,{flag:'wx'});
  } else {
    current='> 현행 적용: 표시·인계 보완 0.1 / '+RULES.prompt_version+' / 모델 wire CONTRACT-0.3 유지. 자동 검사·AI 잠정 대조·사용자 최종 확인과 인계 자료는 실행 계층이 기록한다.\n\n'+current;
  }
  await writeFile(new URL(file,root),current);
}
console.log(JSON.stringify({rules:RULES.rules_version,prompt:RULES.prompt_version,contract:RULES.contract_version,model_calls:0}));
