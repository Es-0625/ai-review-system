import fs from 'node:fs';
import {descriptor,read} from './core.mjs';
import {buildSourceManifest,writeLocalProof,prepareInactive,inspectPrepared,inspectLiveAuthority,produceEnvironmentProbe} from './authority.mjs';
import {submitAssessment} from './host-assessment.mjs';
import {runLive} from './index.mjs';
const [command,file,extra]=process.argv.slice(2),abort=new AbortController();
process.once('SIGINT',()=>abort.abort());process.once('SIGTERM',()=>abort.abort());
try{
 let result;
 if(command==='source-manifest')result=buildSourceManifest({outputFile:file});
 else if(command==='local-proof')result=writeLocalProof(read(file));
 else if(command==='prepare')result=prepareInactive(read(file));
 else if(command==='inspect-prepared')result=inspectPrepared(descriptor(file));
 else if(command==='inspect-live')result=inspectLiveAuthority(read(file));
 else if(command==='probe')result=await produceEnvironmentProbe({...read(file),signal:abort.signal});
 else if(command==='evaluate'){const r=await runLive({...read(file),signal:abort.signal});result={status:r.status,stop:r.stop,accounting:r.accounting,R3_B:r.R3_B,user_final:r.user_final,M1_complete:r.M1_complete};}
 else if(command==='submit')result=submitAssessment({requestRef:descriptor(file),...read(extra)});
 else throw new Error('Use source-manifest OUTPUT | local-proof OPTIONS | prepare OPTIONS | inspect-prepared COORDINATES | inspect-live OPTIONS | submit REQUEST DRAFT | probe OPTIONS | evaluate OPTIONS. Probe/evaluate require distinct fresh explicit grants.');
 process.stdout.write(JSON.stringify(result,null,2)+'\n');
}catch(error){process.stderr.write(JSON.stringify({status:'held',code:error.code??null,message:error.message})+'\n');process.exitCode=1;}
