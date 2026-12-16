import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const home=path.resolve(import.meta.dirname,'..'),workspace=path.resolve(home,'../../../../..');
export const digest = b=>createHash('sha256').update(b).digest('hex');
export function descriptor(file) {
  const b=fs.readFileSync(file);return {record_ref:path.relative(workspace,file).replaceAll('\\','/'),sha256:digest(b),bytes:b.length};
}
export function inspectProtection() {
  const baseline=JSON.parse(fs.readFileSync(path.join(home,'preservation-before.json'))),changed=[];
  for(const ref of baseline.files) {
    try {const bytes=fs.readFileSync(path.join(workspace,ref.record_ref));if(bytes.length!==ref.bytes||digest(bytes)!==ref.sha256)changed.push(ref.record_ref);}
    catch {changed.push(ref.record_ref);}
  }
  return {status:changed.length?'failed':'passed',files_checked:baseline.files.length,actual18_files:baseline.actual18_files,
    changed_files:changed,baseline:descriptor(path.join(home,'preservation-before.json')),
    new_root_files_outside_baseline_are_not_mutations:true,actual_model_calls:0};
}
