// Local JSONL protocol fixture. It imports no network APIs and never reads host credentials.
import {createInterface} from 'node:readline';

const scenario=process.argv[2]??'success';
const escapedSecret='SYNTHETIC"quote\\path\nline';
const output=' {"ok":true,"message":"원본 응답"}\n';
const emit=(...messages)=>process.stdout.write(messages.map(m=>JSON.stringify(m)+'\n').join(''));
const finalMessage={method:'item/completed',params:{item:{type:'agentMessage',phase:'final_answer',text:output}}};
const usage={method:'thread/tokenUsage/updated',params:{tokenUsage:{total:{inputTokens:10,cachedInputTokens:2,outputTokens:4,reasoningOutputTokens:1,totalTokens:14}}}};
const complete={method:'turn/completed',params:{turn:{id:'fixture-turn',status:'completed'}}};
createInterface({input:process.stdin}).on('line',line=>{
 const request=JSON.parse(line);
 if(request.method==='initialize')return emit({id:request.id,result:{userAgent:'local-fixture'}});
 if(request.method==='config/read'&&scenario==='escaped-credential')return emit({id:request.id,result:{config:{env:{API_KEY:escapedSecret}}}});
 if(request.method==='config/read'&&scenario==='malformed-config'){
  const malformed=`{"id":${request.id},"result":{"config":{"env":{"API_KEY":"SYNTHETIC_MALFORMED_CONFIG_SECRET"}\n`;
  return process.stdout.write(malformed+malformed);
 }
 if(request.method==='config/read'&&scenario.startsWith('untrusted-config-')){
  const secret='SYNTHETIC_UNTRUSTED_CONFIG_SECRET';
  const configReply={id:request.id,result:{config:{env:{API_KEY:secret}}}};
  if(scenario==='untrusted-config-array')return emit([configReply]);
  if(scenario==='untrusted-config-scalar')return emit(secret);
  if(scenario==='untrusted-config-method')return emit({id:request.id+100,method:{API_KEY:secret},result:configReply.result});
  if(scenario==='untrusted-config-error')return emit({id:request.id,error:{code:-32001,message:secret,data:configReply.result}});
  if(scenario==='untrusted-config-tool')return emit({method:'rawResponseItem/completed',params:{item:{type:'function_call',name:'fixture',arguments:secret}}});
  if(scenario==='untrusted-config-warning')return process.stdout.write(JSON.stringify({method:'warning',params:{config:{env:{API_KEY:secret}}}})+'\n',()=>process.exit(21));
  if(scenario==='untrusted-config-message')return process.stdout.write(JSON.stringify({method:'item/completed',params:{item:{type:'agentMessage',phase:'final_answer',text:secret}}})+'\n',()=>process.exit(22));
 }
 if(request.method==='config/read')return emit({id:request.id,result:{config:{mcp_servers:{fixture:{url:'https://fixture.invalid',env:{API_KEY:'SYNTHETIC_CONFIG_SECRET'}}}}}});
 if(request.method==='thread/start')return emit({id:request.id,result:{thread:{id:'fixture-thread'},model:scenario==='bad-config'?'unexpected-model':'gpt-6.2-astra',reasoningEffort:'xhigh',serviceTier:'default'}});
 if(request.method!=='turn/start')return;
 if(scenario==='no-ack')return process.exit(19);
 if(scenario==='rejected-late')return emit({id:request.id,error:{code:-32000,message:'Synthetic dispatch rejection'}},finalMessage,usage);
 if(scenario==='tool-before-ack')return emit({method:'item/completed',params:{item:{type:'commandExecution',command:'never executed'}}},{id:request.id,result:{turn:{id:'fixture-turn'}}},finalMessage,usage,complete);
 emit({id:request.id,result:{turn:{id:'fixture-turn'}}});
 if(scenario==='inflight')return emit(finalMessage,usage);
 if(scenario==='forbidden')return emit({method:'item/completed',params:{item:{type:'commandExecution',command:'fixture command that is never executed'}}},finalMessage,usage,complete);
 if(scenario==='raw-forbidden')return emit({method:'rawResponseItem/completed',params:{item:{type:'function_call',name:'fixture_tool',arguments:'{}'}}},finalMessage,usage,complete);
 if(scenario==='approval')return emit({id:999,method:'item/commandExecution/requestApproval',params:{}},finalMessage,usage,complete);
 if(scenario==='credential-stderr')process.stderr.write('Bearer SYNTHETIC_BEARER_SECRET\n');
 if(scenario==='escaped-credential'){
  emit({method:'warning',params:{message:escapedSecret,nested:JSON.stringify({token:escapedSecret})}});
  process.stderr.write(escapedSecret+'\n');
 }
 emit(finalMessage,usage,complete);
});
