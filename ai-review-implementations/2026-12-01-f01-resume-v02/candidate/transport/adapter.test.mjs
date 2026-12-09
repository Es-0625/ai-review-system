import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp, readFile, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {buildArguments, runCodex, parseEvents} from './codex.mjs';

test('argument array separates instructions from data and fixes retries without arbitrary caps', () => {
  const args = buildArguments({workingDirectory:'C:/scratch', instructionsFile:'C:/fixed prompt.txt', outputFile:'C:/out.json'});
  for (const flag of ['--ignore-user-config','--ignore-rules','--strict-config','--ephemeral','--json','--skip-git-repo-check']) assert.ok(args.includes(flag));
  assert.equal(args.at(-1), '-');
  assert.ok(args.includes('model_providers.n02_openai.request_max_retries=0'));
  assert.ok(args.includes('model_providers.n02_openai.stream_max_retries=0'));
  assert.ok(args.includes('project_doc_max_bytes=0'));
  assert.ok(args.includes('skills.include_instructions=false'));
  assert.ok(!args.some(x=>/max_output_tokens|rollout_budget.limit|timeout_ms=/.test(x)));
});

test('missing usage remains unknown; protocol errors are not silently dropped', () => {
  assert.equal(parseEvents(Buffer.from('{"type":"turn.completed"}\n')).usage, null);
  assert.throws(()=>parseEvents(Buffer.from('{broken}\n')), /JSONL/);
  assert.equal(parseEvents(Buffer.from('{"type":"item.completed","item":{"type":"command_execution"}}\n')).toolEvents.length,1);
});

test('real child process preserves stdin, output and logs; one spawn, no repair', async()=>{
  const dir=await mkdtemp(path.join(tmpdir(),'n02-transport-test-'));
  const script=path.join(dir,'fake.mjs');
  await writeFile(script, `import fs from 'node:fs'; let b=[]; for await(const c of process.stdin)b.push(c); const a=process.argv; fs.writeFileSync(a[a.indexOf('-o')+1],Buffer.concat(b)); console.log(JSON.stringify({type:'turn.completed',usage:{input_tokens:11,cached_input_tokens:2,output_tokens:3}}));`);
  const bytes=Buffer.from(' {"한글":"원본"}\r\n');
  const r=await runCodex({inputBytes:bytes,artifactDirectory:path.join(dir,'capture'),workingDirectory:dir,instructionsFile:script,executable:process.execPath,prefixArgs:[script]});
  assert.deepEqual(r.outputBytes,bytes);
  assert.deepEqual(await readFile(path.join(dir,'capture','input.raw.json')),bytes);
  assert.equal(r.usage.input_tokens,11);
  assert.equal(r.transport.spawn_count,1);
  assert.equal(r.usage.cost,null);
});

test('nonzero exit is a preserved execution failure, no model output validation/automatic retry', async()=>{
  const dir=await mkdtemp(path.join(tmpdir(),'n02-transport-fail-'));
  const script=path.join(dir,'fake.mjs');
  await writeFile(script, `process.stdin.resume(); process.stdin.on('end',()=>{process.stderr.write('connection failed'); process.exitCode=7;});`);
  await assert.rejects(runCodex({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'capture'),workingDirectory:dir,instructionsFile:script,executable:process.execPath,prefixArgs:[script]}),e=>e.name==='TransportError'&&e.record.exit_code===7&&e.record.spawn_count===1);
  const stored=JSON.parse(await readFile(path.join(dir,'capture','transport.json'),'utf8'));
  assert.equal(stored.status,'failed');
  assert.equal(stored.output_present,false);
});

test('abort before spawn never calls child; abort during transport rejects late output', async()=>{
  const dir=await mkdtemp(path.join(tmpdir(),'n02-transport-abort-'));
  const ctl=new AbortController();ctl.abort();
  await assert.rejects(runCodex({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'pre'),workingDirectory:dir,instructionsFile:'unused',signal:ctl.signal}),e=>e.name==='TransportError'&&e.record.spawn_count===0);
  const script=path.join(dir,'late.mjs');await writeFile(script,'process.stdin.resume(); setInterval(()=>{},1000);');
  const inflight=new AbortController();
  const promise=runCodex({inputBytes:Buffer.from('{}'),artifactDirectory:path.join(dir,'during'),workingDirectory:dir,instructionsFile:script,executable:process.execPath,prefixArgs:[script],signal:inflight.signal});
  setTimeout(()=>inflight.abort(),120);
  await assert.rejects(promise,e=>e.name==='TransportError'&&e.record.status==='cancelled');
});
