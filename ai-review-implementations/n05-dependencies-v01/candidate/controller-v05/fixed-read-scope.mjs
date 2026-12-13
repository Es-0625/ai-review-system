import {isDeepStrictEqual as equal} from 'node:util';
import {EvidenceError} from '../src/artifacts.mjs';
import {phaseEvent} from '../observability/phase-observer.mjs';
// Private, synchronous extent. Entries never outlive one independent read.
// A loader's function identity, not caller-supplied names, keys authority.
let current=null;
function freeze(value){
 if(value&&typeof value==='object'&&!Object.isFrozen(value)){for(const child of Object.values(value))freeze(child);Object.freeze(value);}return value;
}
const statusOf=e=>e?.status==='unavailable'||e?.code==='ENOENT'?'unavailable':'failed';
export function memoFixedValue(loader,key,args,kind){
 if(!current)return loader(...args);
 const scope=current;let bucket=scope.loaders.get(loader);if(!bucket){bucket=new Map();scope.loaders.set(loader,bucket);}
 const cached=bucket.get(key);
 if(cached){
  if(!equal(cached.args,args))throw new EvidenceError('Fixed read key/argument mismatch');
  cached.hits++;scope.hits++;return structuredClone(cached.snapshot);
 }
 const value=loader(...args);
 if(value instanceof Promise)throw new EvidenceError('Fixed read loaders must be synchronous','unavailable');
 const entry={loader,key,args:freeze(structuredClone(args)),snapshot:freeze(structuredClone(value)),kind,hits:0};
 bucket.set(key,entry);scope.entries.push(entry);return structuredClone(entry.snapshot);
}
export function withFixedReadScope(fn){
 const previous=current,scope={loaders:new Map(),entries:[],hits:0};let value,error=null;const issues=[];
 current=scope;
 try{value=fn();if(value instanceof Promise)throw new EvidenceError('Independent evidence read must be synchronous','unavailable');}
 catch(cause){error=cause;}
 finally{current=null;}
 try{
  // Revalidation deliberately disables this scope AND any enclosing scope.
  // Every retained dependency is recomputed with the original fresh loader.
  for(const entry of scope.entries){
   try{const fresh=entry.loader(...entry.args);if(fresh instanceof Promise||!equal(fresh,entry.snapshot))throw new EvidenceError('Fixed source snapshot changed before independent read ended');}
   catch(cause){issues.push({status:statusOf(cause),code:'FIXED_READ_REVALIDATION',kind:entry.kind,error:cause.message});}
  }
 }finally{current=previous;}
 const metrics={hits:scope.hits,entries:scope.entries.length,revalidations:scope.entries.length,kinds:scope.entries.map(e=>({kind:e.kind,hits:e.hits}))};
 phaseEvent('fixed_read_scope.finish',{count:metrics.hits,items:metrics.entries,status:issues.some(i=>i.status==='failed')?'failed':issues.length?'unavailable':'passed'});
 return {value,error,issues,metrics};
}
export function inspectScopedBatch(fn){
 const {value,error,issues}=withFixedReadScope(fn);
 if(error){
  if(issues.some(i=>i.status==='failed')&&statusOf(error)!=='failed')throw Object.assign(new EvidenceError(error.message+'; fixed source revalidation failed','failed'),{cause:error,read_scope_issues:issues});
  throw error;
 }
 if(!issues.length)return value;
 const failed=issues.some(i=>i.status==='failed'),status=failed?'failed':'unavailable';
 const priorFailed=value.errors.some(i=>i.status==='failed')||value.rows.some(r=>r.validity==='failed')||value.finalization?.status==='failed';
 value.complete=false;value.errors.push(...issues);
 for(const row of value.rows)if(row.status==='completed'){
  row.original_status??=row.status;row.status='failed';row.validity=status;row.assessment=null;row.scoped_decisions=null;row.halt_remaining=true;row.error='Fixed source snapshot revalidation did not pass';
 }
 if(value.finalization)value.finalization.status=failed||priorFailed?'failed':'unavailable';
 return value;
}
