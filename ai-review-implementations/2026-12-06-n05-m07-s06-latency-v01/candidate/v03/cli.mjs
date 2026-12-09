import {runLocalV03,createScopedApprovalBinding} from './workflow.mjs';
import {pathDescriptor} from './contracts.mjs';

try{
 const args=process.argv.slice(2),values={},flags=new Set();
 const allowed=new Set(['--input','--output','--answer','--directory']);
 for(let i=0;i<args.length;i++){
  const flag=args[i];
  if(flag==='--apply-scoped-approval'){
   if(flags.has(flag))throw new Error('Duplicate option '+flag);flags.add(flag);continue;
  }
  if(!allowed.has(flag))throw new Error('unsupported local CLI option '+flag+'; this entry point cannot call a model or probe an environment');
  if(values[flag]!==undefined||!args[i+1]||args[i+1].startsWith('--'))throw new Error('Missing/duplicate value for '+flag);
  values[flag]=args[++i];
 }
 for(const key of allowed)if(!values[key])throw new Error('Required local argument '+key);
 const inputRef=pathDescriptor(values['--input']),outputRef=pathDescriptor(values['--output']);
 const approvalBinding=flags.has('--apply-scoped-approval')?createScopedApprovalBinding({inputRef,outputRef}):null;
 const result=runLocalV03({inputRef,outputRef,answerFile:values['--answer'],directory:values['--directory'],approvalBinding});
 console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='passed'?0:1;
}catch(error){console.log(JSON.stringify({status:'failed',errors:[error.message],actual_model_calls:0}));process.exitCode=1;}
