import fs from 'node:fs';import {join,resolve,relative,isAbsolute} from 'node:path';import {randomUUID} from 'node:crypto';
export function stageSink(root,runId){
 const recordRoot=process.env.N05_ACCEPTANCE_RECORD_DIR?resolve(process.env.N05_ACCEPTANCE_RECORD_DIR):join(root,'records/acceptance-v01');
 const rel=relative(join(root,'records'),recordRoot);if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('T01 record root must stay inside owned records');
 let part=join(root,'records');fs.mkdirSync(part,{recursive:true});if(fs.lstatSync(part).isSymbolicLink())throw new Error('Record root alias');
 for(const item of rel.split(/[\\/]/)){part=join(part,item);fs.mkdirSync(part,{recursive:true});if(fs.lstatSync(part).isSymbolicLink())throw new Error('Stage record alias');}
 const dir=join(recordRoot,'T01-'+process.pid+'-'+randomUUID());fs.mkdirSync(dir);
 return {directory:dir,record:row=>fs.appendFileSync(join(dir,'events.jsonl'),JSON.stringify(row)+'\n'),finish(report){
  fs.writeFileSync(join(dir,'summary.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});
  if(process.env.N05_COLLECT_DIR){if(resolve(process.env.N05_COLLECT_DIR)!==resolve(recordRoot,'..'))throw new Error('Stage/control roots differ');fs.appendFileSync(join(process.env.N05_COLLECT_DIR,'control.jsonl'),JSON.stringify({event:report.phases.cleanup.status==='passed'?'t01_end':'cleanup_unavailable',run_id:runId,shard_id:process.env.N05_COLLECT_SHARD_ID,pid:process.pid})+'\n');}
 }};
}
