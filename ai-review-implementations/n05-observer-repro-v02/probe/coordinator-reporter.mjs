export default async function* reporter(source){
 let seq=0;
 const identity={schema_version:'N05-REPRO-REPORTER-0.1',case_id:process.env.N05_REPRO_CASE,run_id:process.env.N05_ACCEPTANCE_RUN_ID,shard_id:process.env.N05_COLLECT_SHARD_ID,bindings_sha256:process.env.N05_COLLECT_BINDINGS_SHA,pid:process.pid,parent_pid:process.ppid,argv:process.argv,execArgv:process.execArgv,node_options:process.env.NODE_OPTIONS??null};
 yield JSON.stringify({...identity,seq:++seq,event:'reporter_start'})+'\n';
 for await(const event of source)if(event.type==='test:summary')yield JSON.stringify({...identity,seq:++seq,event:'reporter_summary',file:event.data.file??null,counts:event.data.counts,success:event.data.success})+'\n';
 yield JSON.stringify({...identity,seq:++seq,event:'reporter_end'})+'\n';
}
