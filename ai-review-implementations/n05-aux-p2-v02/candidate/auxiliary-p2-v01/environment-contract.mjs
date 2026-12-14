import {isDeepStrictEqual as same} from 'node:util';
import {hash} from '../auxiliary-v01/common.mjs';

export const ROOT_KEYS=Object.freeze(['N05_ACCEPTANCE_EXECUTION_CONTEXT','NODE_OPTIONS','N05_COLLECT_ROOT','N05_COLLECT_DIR','N05_COLLECT_SHARD_ID','N05_COLLECT_BINDINGS_SHA','N05_ACCEPTANCE_RUN_ID','N05_ACCEPTANCE_BINDINGS','N05_ACCEPTANCE_RECORD_DIR','N05_COLLECT_T01_NAME']);
export const HOST_KEYS=Object.freeze(['NODE_TEST_CONTEXT','NODE_TEST_WORKER_ID']);
export const isObserverKey=k=>['N05_PHASE_','N05_DETAIL_','N05_COLLECT_','N05_ACCEPTANCE_'].some(p=>k.startsWith(p));
export function keySnapshot(environment){
 const keys=Object.keys(environment).map(k=>k.toUpperCase()).sort();
 if(new Set(keys).size!==keys.length)throw Object.assign(new Error('P2_ENV_DUPLICATE_KEY'),{code:'P2_ENV_DUPLICATE_KEY'});
 return {keys,key_names_sha256:hash(JSON.stringify(keys)),values_recorded:false};
}
const fromKeys=keys=>Object.fromEntries(keys.map(k=>[k,'shape-only']));
export function createEnvironmentContract(environment){
 const controller=keySnapshot(environment),helperKeys=controller.keys.filter(k=>!['NODE_OPTIONS',...HOST_KEYS].includes(k));
 const helper=keySnapshot(fromKeys(helperKeys)),root=keySnapshot(fromKeys([...new Set([...helperKeys.filter(k=>!isObserverKey(k)),...ROOT_KEYS])]));
 const host=keySnapshot(fromKeys([...new Set([...root.keys,...HOST_KEYS])]));
 return {schema_version:'N05-P2-ENVIRONMENT-0.2',normalization:'uppercase_sorted_key_names_only',
  stages:{controller,helper_received:helper,root,host},allowed_host_additions:[...HOST_KEYS],
  value_validation_scope:'shape_only; existing argument/scope rules remain separate'};
}
export function inspectEnvironment(stage,environment,contract,identity){
 const actual=keySnapshot(environment),expected=contract?.stages?.[stage];
 const expectedKeys=expected?.keys??[];
 const added=actual.keys.filter(k=>!expectedKeys.includes(k)),removed=expectedKeys.filter(k=>!actual.keys.includes(k));
 const valid=contract?.schema_version==='N05-P2-ENVIRONMENT-0.2'&&expected&&same(actual,expected);
 return {schema_version:'N05-P2-ENVIRONMENT-TRACE-0.2',...identity,stage,status:valid?'passed':'failed',
  code:valid?null:'P2_ENVIRONMENT_BINDING',expected_key_names_sha256:expected?.key_names_sha256??null,
  actual,added_keys:added,removed_keys:removed,values_recorded:false};
}
export function verifyEnvironmentTrace(trace,stage,contract,identity){
 try{
  if(!trace||trace.stage!==stage||!same(Object.fromEntries(Object.keys(identity).map(k=>[k,trace[k]])),identity))return false;
  const recomputed=inspectEnvironment(stage,fromKeys(trace.actual.keys),contract,identity);
  return same(trace,recomputed)&&trace.status==='passed';
 }catch{return false;}
}
