import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
const here=import.meta.dirname,records=resolve(here,'..');
const hash=b=>createHash('sha256').update(b).digest('hex');
const frozen=JSON.parse(readFileSync(join(here,'frozen-inputs.json'),'utf8'));
const readFrozen=path=>{const b=readFileSync(join(records,path)),ref=frozen.sources.find(r=>r.path===path);assert.ok(ref);assert.equal(hash(b),ref.sha256);return b;};
const baseHash=hash(readFrozen('wholeflow-baseline-proposal-v02/baseline-prompt.txt'));
const materialHash=hash(readFileSync(join(here,'baseline-contract.txt')));
const loader=`import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

// Version-bound instruction material; fail before generation if either source is absent or changed.
function readBound(relativePath,expectedHash){
 const bytes=readFileSync(new URL(relativePath,import.meta.url));
 assert.equal(createHash('sha256').update(bytes).digest('hex'),expectedHash,'Baseline instruction SHA-256 mismatch: '+relativePath);
 return new TextDecoder('utf-8',{fatal:true}).decode(bytes);
}
export const instructions=readBound('../wholeflow-baseline-proposal-v02/baseline-prompt.txt','${baseHash}')+'\\n\\n'
 +readBound('./baseline-contract.txt','${materialHash}');
`;
writeFileSync(join(here,'instructions.mjs'),loader,{flag:'wx'});
const target=join(records,'wholeflow-baseline-workflow-proposal-v11');mkdirSync(target);
const old="const prompt=readFileSync(new URL('../wholeflow-baseline-proposal-v02/baseline-prompt.txt',import.meta.url),'utf8');";
const replacement="import {instructions as prompt} from '../baseline-contract-alignment-v01/instructions.mjs';";
for(const name of ['turn.mjs','reply.mjs','monitored-turn.mjs']){
 const original=readFrozen('wholeflow-baseline-workflow-proposal-v10/'+name);
 if(name==='turn.mjs'){
  const text=original.toString('utf8');assert.equal(text.split(old).length,2);
  writeFileSync(join(target,name),text.replace(old,replacement),{flag:'wx'});
 }else writeFileSync(join(target,name),original,{flag:'wx'});
}
writeFileSync(join(here,'wiring-manifest.json'),JSON.stringify({schema_version:'M1-BASELINE-CONTRACT-WIRING-0.1',
 base_prompt_sha256:baseHash,material_sha256:materialHash,
 copied_unchanged:['reply.mjs','monitored-turn.mjs'],turn_change:{old,replacement},
 target:'wholeflow-baseline-workflow-proposal-v11',schema_changed:false,validator_changed:false,meaning_policy_changed:false,
 active_controller_changed:false,actual_model_calls:0},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'versioned_wiring_created',baseHash,materialHash,turn_changes:1,actual_model_calls:0}));
