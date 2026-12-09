import {performance} from 'node:perf_hooks';
export const STAGES=Object.freeze(['runtime_read','runtime_hash','runtime_version','isolation_prepare','appserver_data_prepare','initialization','thread_prepare','actual_dispatch','raw_persistence']);
// No arbitrary metadata or error text is accepted. UTC/timeOrigin correlate
// records only; every duration is computed using monotonic performance.now().
export function createTiming(){
 const correlation_utc=new Date().toISOString(),time_origin_ms=performance.timeOrigin;
 const rows=new Map(STAGES.map(stage=>[stage,{stage,status:'not_run',start_ms:null,end_ms:null,elapsed_ms:null}]));
 function start(stage){if(!rows.has(stage))throw new Error('Timing stage is not allowlisted');const row=rows.get(stage);if(row.status!=='not_run')throw new Error('Timing stage already started');row.status='pending';row.start_ms=performance.now();let ended=false;return {end(status='passed'){if(ended)return;if(!['passed','failed','cancelled'].includes(status))throw new Error('Invalid timing status');ended=true;row.end_ms=performance.now();row.elapsed_ms=row.end_ms-row.start_ms;row.status=status;}};}
 async function measure(stage,fn){const token=start(stage);try{const value=await fn();token.end();return value;}catch(error){token.end(error.code==='CANCELLED'?'cancelled':'failed');throw error;}}
 function measureSync(stage,fn){const token=start(stage);try{const value=fn();token.end();return value;}catch(error){token.end(error.code==='CANCELLED'?'cancelled':'failed');throw error;}}
 return {start,measure,measureSync,snapshot(){return {schema_version:'N05-M07-LATENCY-TIMING-0.1',clock:'performance.now',units:'milliseconds',duration_formula:'end_ms - start_ms',time_origin_ms,correlation_utc,stages:structuredClone([...rows.values()])};}};
}
