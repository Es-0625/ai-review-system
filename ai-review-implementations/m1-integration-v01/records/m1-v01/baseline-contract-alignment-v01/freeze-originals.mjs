import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,readdirSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {dirname,resolve,relative,join} from 'node:path';

// Read-only inventory of explicit inputs and their local import closure. No evaluator is run.
const here=import.meta.dirname, records=resolve(here,'..');
const digest=b=>createHash('sha256').update(b).digest('hex');
const describe=path=>{const b=readFileSync(path);return {path:relative(records,path).replaceAll('\\','/'),bytes:b.length,sha256:digest(b)};};
const originalBase='wholeflow-policy05-actual-v01/execution/D09-R1-baseline';
const original={
 input:originalBase+'/conversation/turn-1/000001-input.json',
 raw:originalBase+'/transports/role-0001-baseline_generation/output.raw.json',
 check:originalBase+'/conversation/turn-1/000011-output-check.json',
 instructions:originalBase+'/transports/role-0001-baseline_generation/instructions.txt',
 wrapper:originalBase+'/transports/role-0001-baseline_generation/request-wrapper.raw.txt',
 transport:originalBase+'/transports/role-0001-baseline_generation/transport.json',
 driver:'wholeflow-policy05-actual-v01/driver-summary.json',
};
const seed=[
 'wholeflow-baseline-proposal-v02/baseline-prompt.txt','wholeflow-baseline-proposal-v02/contract.json',
 'wholeflow-baseline-proposal-v02/contracts.mjs','wholeflow-baseline-proposal-v02/baseline-validator.mjs',
 'wholeflow-baseline-proposal-v02/common-review-checks.mjs','wholeflow-baseline-proposal-v02/baseline.test.mjs',
 'wholeflow-baseline-workflow-proposal-v10/turn.mjs','wholeflow-baseline-workflow-proposal-v10/reply.mjs',
 'wholeflow-baseline-workflow-proposal-v10/monitored-turn.mjs',
 'wholeflow-baseline-workflow-proposal-v06/bound-transport.mjs','wholeflow-baseline-workflow-proposal-v06/render.mjs',
 'wholeflow-baseline-workflow-proposal-v06/control-continuation.mjs',
 'wholeflow-baseline-meaning-proposal-v07/provider.mjs',
];
const sources=new Map();
function visit(path){
 path=resolve(path);if(sources.has(path))return;
 assert.ok(!relative(records,path).startsWith('..'),'Dependency outside record tree');
 sources.set(path,describe(path));
 if(!path.endsWith('.mjs'))return;
 const text=readFileSync(path,'utf8');
 for(const m of text.matchAll(/(?:from\s*|import\s*)['"](\.[^'"]+)['"]/g))visit(resolve(dirname(path),m[1]));
 for(const m of text.matchAll(/new URL\(['"](\.[^'"]+\.(?:json|txt))['"],\s*import\.meta\.url\)/g))visit(resolve(dirname(path),m[1]));
}
seed.forEach(p=>visit(join(records,p)));
const boundaries=[];
function collectTurns(directory,provenance){
 if(!existsSync(directory))return;
 for(const entry of readdirSync(directory,{withFileTypes:true}).filter(e=>e.isDirectory()&&/^turn-\d+$/.test(e.name))){
  const turn=join(directory,entry.name),names=readdirSync(turn);
  for(const name of names.filter(n=>/-outcome\.json$/.test(n))){
   const path=join(turn,name),outcome=JSON.parse(readFileSync(path,'utf8'));
   if(!outcome.accepted||!outcome.raw_output_ref||!outcome.check_ref)continue;
   const output=JSON.parse(readFileSync(outcome.raw_output_ref.record_ref,'utf8'));
   if(boundaries.some(b=>b.branch===output.status))continue;
   const check=JSON.parse(readFileSync(outcome.check_ref.record_ref,'utf8'));
   if(check.status!=='passed')continue;
   boundaries.push({branch:output.status,provenance,input:describe(outcome.input_ref.record_ref),raw:describe(outcome.raw_output_ref.record_ref),check:describe(outcome.check_ref.record_ref),outcome:describe(path)});
  }
 }
}
// Prefer genuine saved live outputs; use saved historical simulation branches only where live has none.
for(let n=1;n<=8;n++)collectTurns(join(records,`wholeflow-policy05-actual-v01/execution/D${String(n).padStart(2,'0')}-R1-baseline/conversation`),'saved_live_generation');
const fixtures=join(records,'wholeflow-baseline-workflow-local-v02/fixtures');
for(const entry of readdirSync(fixtures,{withFileTypes:true}).filter(e=>e.isDirectory())){
 if(boundaries.length===4)break;
 collectTurns(join(fixtures,entry.name),'saved_historical_synthetic_workflow_output');
}
assert.deepEqual(boundaries.map(b=>b.branch).sort(),['clarifying','on_hold','out_of_scope','review']);
const frozen={schema_version:'M1-BASELINE-CONTRACT-FREEZE-0.1',created_at:new Date().toISOString(),
 records_root:records,original:Object.fromEntries(Object.entries(original).map(([k,p])=>[k,describe(join(records,p))])),
 sources:[...sources.values()].sort((a,b)=>a.path.localeCompare(b.path)),boundaries,
 note:'Original sources and artifacts are read-only. Boundary provenance distinguishes live generation from historical synthetic outputs.'};
assert.equal(frozen.original.raw.bytes,16970);
assert.equal(frozen.original.raw.sha256,'0f28e184c8ea0f931ef7ebcf5cf71d841e0b6e862f9371703746ecabb3da07e7');
writeFileSync(join(here,'frozen-inputs.json'),JSON.stringify(frozen,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'frozen',source_files:sources.size,original_files:Object.keys(original).length,boundaries:boundaries.map(b=>({branch:b.branch,provenance:b.provenance}))}));
