// Local protocol inspection only. No external model or credentials are requested.
import http from 'node:http';
import {mkdir,mkdtemp,writeFile,readFile} from 'node:fs/promises';
import path from 'node:path';
import {tmpdir} from 'node:os';
import {runCodex} from '../basis/candidate/transport/codex.mjs';
import {runAppServer} from '../basis/candidate/transport/appserver.mjs';
const outputDirectory=path.resolve(process.argv[2]??'records/transport-preflight-01');
const useAppServer=process.argv.includes('--app-server');
await mkdir(outputDirectory);
const work=await mkdtemp(path.join(tmpdir(),'n02-empty-work-'));
const prompt=path.resolve('basis/candidate/basis/f01-contract-v03/prompts.md');
const fixed=(await readFile(prompt,'utf8')).match(/```text\n([\s\S]*?)\n```/)[1];
const instructionFile=path.join(outputDirectory,'fixed-instructions.txt');
await writeFile(instructionFile,fixed+'\n',{flag:'wx'});
const outcomes=[];
for(const mode of ['success','failure','tool']){
  const requests=[];let hadAuth=false,unknownAuth=false;
  const syntheticBearer='n02-synthetic-preflight-not-a-secret';
  const server=http.createServer(async(req,res)=>{
    const chunks=[];for await(const c of req)chunks.push(c);
    const body=Buffer.concat(chunks).toString('utf8');
    hadAuth ||= !!req.headers.authorization;
    unknownAuth ||= !!req.headers.authorization&&req.headers.authorization!==`Bearer ${syntheticBearer}`;
    // Headers are never persisted; the synthetic provider must carry no auth.
    let parsed;try{parsed=JSON.parse(body);}catch{parsed=body;}
    requests.push({method:req.method,url:req.url,body:parsed});
    if(req.method==='GET'){res.writeHead(200,{'Content-Type':'application/json'});res.end('{"models":[]}');return;}
    if(mode==='failure'){res.writeHead(500,{'Content-Type':'application/json'});res.end(JSON.stringify({error:{message:'synthetic no-retry fixture'}}));return;}
    const toolTurn=mode==='tool'&&requests.filter(r=>r.method==='POST').length===1;
    const msg=toolTurn?{id:'fc_local_fixture',type:'function_call',call_id:'call_local_fixture',name:'skills.list',arguments:'{"authority":{"kind":"orchestrator"}}',status:'completed'}:{id:'msg_local_fixture',type:'message',role:'assistant',status:'completed',content:[{type:'output_text',text:'{"probe":"local_synthetic"}',annotations:[]}]};
    const response={id:'resp_local_fixture',object:'response',created_at:1,status:'completed',model:'gpt-6.2-astra',output:[msg],usage:{input_tokens:8,output_tokens:4,total_tokens:12,input_tokens_details:{cached_tokens:0},output_tokens_details:{reasoning_tokens:0}}};
    res.writeHead(200,{'Content-Type':'text/event-stream'});
    const event=(type,data)=>res.write(`event: ${type}\ndata: ${JSON.stringify({type,...data})}\n\n`);
    event('response.created',{response:{...response,status:'in_progress',output:[]}});
    event('response.output_item.added',{output_index:0,item:{...msg,status:'in_progress',content:[]}});
    if(!toolTurn)event('response.output_text.delta',{item_id:msg.id,output_index:0,content_index:0,delta:msg.content[0].text});
    event('response.output_item.done',{output_index:0,item:msg});
    event('response.completed',{response});res.end();
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const baseUrl=`http://127.0.0.1:${server.address().port}/v1`;
  let status,detail;
  try{const run=useAppServer?runAppServer:runCodex;const r=await run({inputBytes:Buffer.from('{"synthetic_preflight":true}'),artifactDirectory:path.join(outputDirectory,mode),workingDirectory:work,instructionsFile:instructionFile,instructions:fixed,provider:{id:'n02_local_mock',displayName:'N02 local protocol fixture',auth:false,baseUrl,syntheticBearer}});status=r.transport.status;detail=r.transport;}
  catch(e){status='failed';detail=e.record??{error:e.message};}
  finally{server.closeAllConnections();await new Promise(resolve=>server.close(resolve));}
  await writeFile(path.join(outputDirectory,`${mode}-requests.json`),JSON.stringify(requests,null,2)+'\n',{flag:'wx'});
  outcomes.push({mode,status,request_count:requests.length,response_request_count:requests.filter(r=>r.url.endsWith('/responses')).length,authorization_header_seen:hadAuth,unexpected_authorization_header_seen:unknownAuth,tool_names:requests.flatMap(r=>(r.body?.tools??[]).map(t=>t.name??t.type)),detail});
}
await writeFile(path.join(outputDirectory,'summary.json'),JSON.stringify({kind:'local_synthetic_preflight',real_model_calls:0,working_directory:work,outcomes},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify(outcomes.map(({detail,...x})=>({...x,error:detail.error})),null,2));
if(outcomes.some(o=>o.unexpected_authorization_header_seen)||outcomes[0].status!=='completed'||outcomes[1].response_request_count!==1||outcomes[2].status!=='failed'||outcomes[2].response_request_count!==1)process.exitCode=1;
