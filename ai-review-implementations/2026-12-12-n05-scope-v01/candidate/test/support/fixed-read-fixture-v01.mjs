import fs from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
export const ROOT=resolve(import.meta.dirname,'../../..');
export async function isolatedBatch(){
 const base=join(ROOT,'records/scope-v01/fixtures');fs.mkdirSync(base,{recursive:true});const copy=fs.mkdtempSync(join(base,'case-'));
 for(const entry of fs.readdirSync(ROOT,{withFileTypes:true}))if(entry.isDirectory()&&entry.name!=='records')fs.cpSync(join(ROOT,entry.name),join(copy,entry.name),{recursive:true,errorOnExist:true,force:false});
 const baseline=JSON.parse(fs.readFileSync(join(ROOT,'records/scope-v01/copied-before.json')));
 for(const row of baseline.files.filter(r=>r.path.startsWith('records/'))){const dst=join(copy,row.path);fs.mkdirSync(dirname(dst),{recursive:true});fs.copyFileSync(join(ROOT,row.path),dst);}
 const mod=rel=>import(pathToFileURL(join(copy,'candidate',rel))),fixture=(await mod('test/m07-latency-fixtures.mjs')).fixture(),runner=await mod('controller-latency-v01/runner.mjs'),transport=await mod('transport-latency-v01/n05.mjs');let calls=0;
 fixture.options.transportFactory=({slot,directory})=>transport.createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:fixture.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();calls++;await args.onEvent({type:'turn_started',dispatch_count:1});const bytes=fs.readFileSync(join(copy,'plan-v05/samples',slot.source_id+'.meaning.json'));
  return {outputBytes:bytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:createHash('sha256').update(bytes).digest('hex'),automatic_retries:0}};
 }});
 const result=await runner.runLive18Batch(fixture.options);fixture.store.append('fixed-scope-authored-preparation',{status:result.status,validity:result.validity,simulated_calls:calls,actual_model_calls:0});
 if(result.status!=='finished'||result.validity!=='passed'||calls!==6)throw new Error('Authored batch fixture did not complete');
 const evidence=await mod('controller-latency-v01/evidence.mjs'),file=join(copy,'candidate/controller-latency-v01/evidence.mjs');let source=fs.readFileSync(file,'utf8');
 const needle='inspectScopedBatch(()=>readBatchPhaseBody(...args))';if(source.split(needle).length!==2)throw new Error('Missing test-only baseline seam');source=source.replace(needle,'readBatchPhaseBody(...args)');
 source=source.replace(/from '([^']+)'/g,(all,s)=>s.startsWith('.')?`from '${pathToFileURL(resolve(dirname(file),s)).href}'`:all);
 const baselineEvidence=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
 const args={directory:fixture.directory,batch:fixture.plan.batches[0],plan:fixture.plan,binding:result.binding,executionMode:'simulation'};
 return {...fixture,copy,result,evidence,baselineEvidence,args,calls};
}
