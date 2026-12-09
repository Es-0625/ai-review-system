// Local protocol fixture, no network or host credential reads.
import {createInterface} from 'node:readline';
const scenario=process.argv[2],send=x=>process.stdout.write(JSON.stringify(x)+'\n');
createInterface({input:process.stdin}).on('line',line=>{
 const q=JSON.parse(line);let result;
 if(scenario==='config-metadata-warning'&&q.method==='config/read'||scenario==='account-metadata-warning'&&q.method==='account/read')send({method:'warning',params:{message:'Unknown model gpt-6.2-astra is used. This will use fallback model metadata.',api_key:'SYNTHETIC_STAGE_SECRET'}});
 if(scenario==='benign-account-warning'&&q.method==='account/read')send({method:'warning',params:{message:'Fixture status notice.',api_key:'SYNTHETIC_STAGE_SECRET'}});
 if(q.method==='initialize')result={userAgent:'fixture'};
 else if(q.method==='config/read')result={config:{mcp_servers:{}}};
 else if(q.method==='account/read'&&scenario==='malformed-account')return process.stdout.write('{"id":'+q.id+',"account":{"email":"fixture-private@example.invalid"\n');
 else if(q.method==='account/read')result={requiresOpenaiAuth:true,account:{type:'chatgpt',email:'fixture-private@example.invalid'}};
 else if(q.method==='model/list')result={data:scenario==='catalog-missing'?[]:[{id:'gpt-6.2-astra',model:'gpt-6.2-astra',supportedReasoningEfforts:[{reasoningEffort:'xhigh'}]}],nextCursor:null};
 else if(q.method==='thread/start'){
  if(scenario==='unknown-model')process.stderr.write('Unknown model gpt-6.2-astra is used. This will use fallback model metadata.\n');
  result={thread:{id:'fixture'},model:'gpt-6.2-astra',modelProvider:'n02_openai',reasoningEffort:'xhigh',serviceTier:'default',instructionSources:scenario==='global-instructions'?['C:/fixture/AGENTS.md']:[]};
 }else if(q.method==='mcpServerStatus/list')result={data:scenario==='tool-present'?[{name:'bad',tools:{unsafe:{}},resources:[],resourceTemplates:[]}]:[],nextCursor:null};
 else if(q.method==='thread/unsubscribe')result={status:'unsubscribed'};
 else if(q.method==='turn/start'){
  send({id:q.id,result:{turn:{id:'turn'}}});send({method:'item/completed',params:{item:{type:'agentMessage',phase:'final_answer',text:'{}'}}});return send({method:'turn/completed',params:{turn:{status:'completed'}}});
 }
 if(result)send({id:q.id,result});
});
