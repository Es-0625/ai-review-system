import {resolve,dirname,join} from 'node:path';
import {preflightEvaluation} from '../evaluation/preflight.mjs';
import {runEvaluation} from '../evaluation/runner.mjs';
import {saveEvaluationReport} from '../evaluation/report.mjs';
import {readPath} from '../src/artifacts.mjs';
const root=resolve(import.meta.dirname,'../..');
const help='N05 평가 실행기\n--preflight [--simulation | --live] --directory PATH\n--run --live --directory PATH --authorization FILE --environment FILE --local-check FILE [--control FILE]\n기본 실행은 도움말이다. 실제 실행은 별도 권한·현재 환경 관측·현재 코드 전체 검사 증거가 모두 필요하다. 시뮬레이션 실행은 로컬 테스트 API에서만 제공한다.\n';
try{
 const args=process.argv.slice(2),flags=new Set(),values={};
 const booleans=new Set(['--help','--preflight','--run','--live','--simulation']),keys=new Set(['--directory','--plan','--authorization','--environment','--local-check','--control']);
 for(let i=0;i<args.length;i++){
  const key=args[i];if(flags.has(key)||Object.hasOwn(values,key))throw new Error('Duplicate option: '+key);
  if(booleans.has(key))flags.add(key);else if(keys.has(key)&&args[i+1]&&!args[i+1].startsWith('--'))values[key]=resolve(args[++i]);else throw new Error('Unknown or incomplete option: '+key);
 }
 if(!args.length||flags.has('--help'))process.stdout.write(help);
 else{
  if(flags.has('--live')&&flags.has('--simulation')||flags.has('--run')===flags.has('--preflight')||!values['--directory']||flags.has('--run')&&!flags.has('--live'))throw new Error('Choose one operation and an explicit live run; directory required');
  const executionMode=flags.has('--live')?'live':'simulation',directory=values['--directory'],planDirectory=values['--plan']??join(root,'plan');
  const roots=[root,directory,...Object.values(values).map(dirname)],ref=key=>values[key]?readPath(values[key],{roots}).descriptor:null;
  const controller=new AbortController();process.on('SIGINT',()=>controller.abort('user_interrupt'));process.on('SIGTERM',()=>controller.abort('user_interrupt'));
  const options={directory,planDirectory,executionMode,roots,authorizationRef:ref('--authorization'),environmentEvidenceRef:ref('--environment'),localCheckRef:ref('--local-check'),controlFile:values['--control'],signal:controller.signal};
  if(flags.has('--preflight')){const r=await preflightEvaluation(options);console.log(JSON.stringify({status:r.status,actual_model_calls:0,artifact:r.artifact}));process.exitCode=r.status==='passed'?0:2;}
  else{const r=await runEvaluation(options);const report=saveEvaluationReport({evaluation:r,planDirectory,directory:join(directory,'reports'),roots});console.log(JSON.stringify({status:r.status,actual_model_calls:r.actual_model_calls,artifact:r.artifact,report:report.markdown}));process.exitCode=r.status==='finished'?0:2;}
 }
}catch(e){console.error(e.message);process.exitCode=1;}
