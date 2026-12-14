import {join,resolve} from 'node:path';
import {buildArguments} from '../transport/codex.mjs';
import {environmentShape,sanitizeArgs} from '../auxiliary-v01/common.mjs';

export const IDS=Object.freeze(['R01','R02','R03','R04','R05','R06','R07','R08']);
export const PLAN_VERSION='N05-AUX-P2-PLAN-0.1';
export const OUTPUT='records/p2-v01/process-run-01';
export const CONTEXT_KEYS=Object.freeze(['N05_ACCEPTANCE_EXECUTION_CONTEXT','NODE_OPTIONS','N05_COLLECT_ROOT','N05_COLLECT_DIR','N05_COLLECT_SHARD_ID','N05_COLLECT_BINDINGS_SHA','N05_ACCEPTANCE_RUN_ID','N05_ACCEPTANCE_BINDINGS','N05_ACCEPTANCE_RECORD_DIR','N05_COLLECT_T01_NAME','NODE_TEST_CONTEXT']);
export const definitions=Object.freeze([
 {id:'R01',mode:'exit-zero',profile:'empty',registered:true,kind:'direct'},
 {id:'R02',mode:'exit-19',profile:'systemroot_only',registered:true,kind:'direct'},
 {id:'R03',mode:'inflight',profile:'inherited_original',registered:true,kind:'local_latency_adapter'},
 {id:'R04',mode:'inflight',profile:'inherited_original',registered:true,kind:'local_latency_adapter'},
 {id:'R05',mode:'exit-zero',profile:'empty',registered:true,kind:'direct'},
 {id:'R06',mode:'exit-zero',profile:'empty',registered:true,kind:'direct'},
 {id:'R07',mode:'hold',profile:'empty',registered:true,kind:'direct'},
 {id:'R08',mode:'exit-zero',profile:'empty',registered:false,kind:'direct'},
]);
export const hostPath=id=>'candidate/auxiliary-p2-v01/cases/'+id+'.test.mjs';
export const fixturePath=d=>'candidate/auxiliary-p2-v01/fixtures/'+(d.kind==='direct'?'child.mjs':'appserver.mjs');
export const expectedPath=id=>'candidate/auxiliary-p2-v01/expected/'+id+'.json';
export const artifactPath=id=>OUTPUT+'/'+id+'/artifacts';
export function environmentFor(profile,env=process.env){
 if(profile==='empty')return {};
 if(profile==='inherited_original')return env;
 const matches=Object.keys(env).filter(k=>k.toUpperCase()==='SYSTEMROOT');
 if(matches.length!==1||!env[matches[0]])throw new Error('P2_SYSTEMROOT_REQUIRED');
 return {SystemRoot:env[matches[0]]};
}
export function predictedHostEnvironment(env=process.env){
 const keys=Object.keys(env).map(k=>k.toUpperCase());
 if(new Set(keys).size!==keys.length)throw new Error('P2_ENV_DUPLICATE_KEY');
 const kept=keys.filter(k=>k!=='NODE_TEST_CONTEXT'&&!['N05_PHASE_','N05_DETAIL_','N05_COLLECT_','N05_ACCEPTANCE_'].some(p=>k.startsWith(p)));
 return Object.fromEntries([...new Set([...kept,...CONTEXT_KEYS])].sort().map(k=>[k,'shape-only']));
}
export function expectedEnvironment(d,env=process.env){
 return environmentShape(d.profile==='inherited_original'?predictedHostEnvironment(env):environmentFor(d.profile,env),d.profile);
}
export function prefixArguments(root,d){return [resolve(root,fixturePath(d)),d.mode,resolve(root,artifactPath(d.id))];}
export function actualArguments(root,d){
 const prefix=prefixArguments(root,d);
 if(d.kind==='direct')return prefix;
 const settings=buildArguments({workingDirectory:root,instructionsFile:join(root,artifactPath(d.id),'instructions.txt'),outputFile:'unused',provider:{}}),overrides=[];
 for(let i=0;i<settings.length;i++)if(['-c','--disable'].includes(settings[i]))overrides.push(settings[i],settings[++i]);
 return [...prefix,'app-server','--stdio','--strict-config',...overrides];
}
export function argumentTemplate(root,d){return sanitizeArgs(actualArguments(root,d),root,join(root,artifactPath(d.id)));}
