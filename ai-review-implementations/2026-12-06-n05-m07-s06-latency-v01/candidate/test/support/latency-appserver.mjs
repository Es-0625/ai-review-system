// Synthetic local JSONL child process. No auth, network or host discovery.
import {createInterface} from 'node:readline';
const emit=(...m)=>process.stdout.write(m.map(x=>JSON.stringify(x)+'\n').join(''));
createInterface({input:process.stdin}).on('line',line=>{
 const r=JSON.parse(line),ok=result=>emit({id:r.id,result});
 if(r.method==='initialize')return ok({userAgent:'synthetic-latency-fixture'});
 if(r.method==='config/read')return ok({config:{}});
 if(r.method==='account/read')return ok({account:{type:'chatgpt'}});
 if(r.method==='model/list')return ok({data:[{model:'gpt-6.2-astra',supportedReasoningEfforts:[{reasoningEffort:'xhigh'}]}],nextCursor:null});
 if(r.method==='mcpServerStatus/list')return ok({data:[],nextCursor:null});
 if(r.method==='thread/start')return ok({thread:{id:'synthetic-thread'},model:'gpt-6.2-astra',reasoningEffort:'xhigh',serviceTier:'default',modelProvider:'n02_openai',instructionSources:[]});
 if(r.method==='turn/start')return emit({id:r.id,result:{turn:{id:'synthetic-turn'}}},{method:'item/completed',params:{item:{type:'agentMessage',phase:'final_answer',text:'{"synthetic":true}'}}},...(process.argv[2]==='inflight'?[]:[{method:'turn/completed',params:{turn:{id:'synthetic-turn',status:'completed'}}}]));
 if(r.method==='thread/unsubscribe')return ok({});
});
