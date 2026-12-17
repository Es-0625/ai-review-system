import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,basename} from 'node:path';
import {sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {here,desc,read,save} from './dependencies.mjs';

const failure=read(join(here,'build-failure-001.json')),directory=join(here,'proof/build-001');
fs.mkdirSync(directory);
const snapshots=[];
for(const ref of failure.original_sources) {
  let text=fs.readFileSync(ref.record_ref,'utf8');
  if(basename(ref.record_ref)==='alignment-boundary.mjs') {
    text=text.replace("const metadataHash = '242af315f5085f44dc43fe60f60785c954db35e032e339c459e362e1795ab2fe';","const metadataHash = 'PIN_AFTER_ONE_SHOT_DERIVATION';")
      .replace("  // v04 has no M1_complete field; exact derivation preserves its absence rather than adding fields.\n  for(const [k,v] of Object.entries(limits).filter(([k])=>k!=='M1_complete')) assert.equal(nextPlan[k],v);\n  assert.notEqual(nextPlan.M1_complete,true);",
        "  for(const [k,v] of Object.entries(limits)) assert.equal(nextPlan[k],v);");
  } else {
    const start=text.indexOf("const continueLocal=process.argv[2]"),end=text.indexOf("for(const ref of read(join(here,'preservation-before.json'))",start);
    assert.ok(start>0&&end>start);
    text=text.slice(0,start)+"for(const name of ['cases','comparison-fixtures','alignment-metadata.json','P03-confirmation-continuity.json']) assert.equal(fs.existsSync(join(here,name)),false);\n"+text.slice(end);
    text=text.replace("if(!continueLocal) {fs.mkdirSync(join(here,'cases'));fs.mkdirSync(join(here,'comparison-fixtures'));}","fs.mkdirSync(join(here,'cases'));fs.mkdirSync(join(here,'comparison-fixtures'));")
      .replace("writeDerived(caseFile,revised);","fs.writeFileSync(caseFile,revised,{flag:'wx'});")
      .replace("writeDerived(scheduleFile,JSON.stringify(next.schedule,null,2)+'\\n');","save(scheduleFile,next.schedule);")
      .replace("writeDerived(join(here,'P03-confirmation-continuity.json'),JSON.stringify(continuity,null,2)+'\\n');","save(join(here,'P03-confirmation-continuity.json'),continuity);");
  }
  assert.equal(sha256(Buffer.from(text)),ref.sha256,'Recovered snapshot must match the captured pre-fix hash');
  assert.equal(Buffer.byteLength(text),ref.bytes);
  const file=join(directory,basename(ref.record_ref));fs.writeFileSync(file,text,{flag:'wx'});snapshots.push({original:ref,snapshot:desc(file)});
}
save(join(directory,'source-snapshots.json'),{status:'preserved',method:'Exact reverse of the recorded local patches, byte-verified against source hashes captured before the fix',failure:desc(join(here,'build-failure-001.json')),snapshots});
const metadata=read(join(here,'alignment-metadata.json'));
for(const ref of failure.partial_artifacts) assert.deepEqual(desc(ref.record_ref),ref);
save(join(here,'build-continuation-001.json'),{status:'passed',exit_code:0,source:'exec_command tool response, chunk ca9b3a',
  command:'node wholeflow-scope-expectation-alignment-v01/build-materials.mjs --continue-after-build-001',
  failure:desc(join(here,'build-failure-001.json')),failure_source_snapshots:desc(join(directory,'source-snapshots.json')),
  continuation_builder:desc(join(here,'build-materials.mjs')),boundary:desc(join(here,'alignment-boundary.mjs')),
  partial_artifacts:failure.partial_artifacts,partial_artifacts_verified_unchanged:true,partial_artifacts_overwritten:false,
  created:[metadata.next_plan,metadata.plan_validation,metadata.input_summary,desc(join(here,'alignment-metadata.json'))],
  inspector:read(metadata.plan_validation.record_ref).inspector,actual_model_calls:0,actual_probe_calls:0,real_prepare:false,
  execution_authority:false,user_final:'not_run',R3_B:'undetermined',approval_expanded:false,M1_complete:false});
