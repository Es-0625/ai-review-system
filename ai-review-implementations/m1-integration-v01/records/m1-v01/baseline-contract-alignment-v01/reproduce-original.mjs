import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
import {validateBaseline} from '../wholeflow-baseline-proposal-v02/baseline-validator.mjs';

const here=import.meta.dirname, records=resolve(here,'..');
const frozen=JSON.parse(readFileSync(join(here,'frozen-inputs.json'),'utf8'));
const read=ref=>{const b=readFileSync(join(records,ref.path));assert.equal(b.length,ref.bytes);assert.equal(createHash('sha256').update(b).digest('hex'),ref.sha256);return b;};
const check=validateBaseline({inputBytes:read(frozen.original.input),outputBytes:read(frozen.original.raw)});
assert.deepEqual(check,JSON.parse(read(frozen.original.check)));
assert.deepEqual(check.rows.map(r=>r.errors),[[],[],[],['SUM-0004: inference/proposal needs reasoning'],['request_coverage: must cover exactly the required SUM set once each.'],['next_actions: first kind does not match disposition.']]);
const record={schema_version:'M1-BASELINE-ORIGINAL-REPRODUCTION-0.1',validator_calls:1,actual_model_calls:0,
 unchanged_validator:'wholeflow-baseline-proposal-v02/baseline-validator.mjs',check,
 original_trial_status:'failed',original_meaning:'not_run',user_final:'not_run',approval_expanded:false,M1_complete:false};
writeFileSync(join(here,'original-reproduction.json'),JSON.stringify(record,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'original_three_errors_reproduced',validator_calls:1,actual_model_calls:0,rows:check.rows}));
