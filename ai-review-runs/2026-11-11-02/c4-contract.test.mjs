import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('.',import.meta.url));
test('every generated phase shares the C4 policy and explicit direct/dependency rule',()=>{
 const code=`import importlib.util,json; s=importlib.util.spec_from_file_location('b','build-run.py');b=importlib.util.module_from_spec(s);s.loader.exec_module(b);c=b.read(b.ROOT/'case-a/run-config.json');print(json.dumps({p:{'contract':b.contract(p),'text':b.input_text(c,p,{},c['roles'][3] if p=='review' else None)} for p in ['plan','review','synthesize']},ensure_ascii=False))`;
 const p=spawnSync('python',['-X','utf8','-c',code],{cwd:root,encoding:'utf8'});assert.equal(p.status,0,p.stderr);
 const data=JSON.parse(p.stdout),policy=JSON.parse(fs.readFileSync(new URL('./protocol-v09.json',import.meta.url),'utf8')).c4_policy;
 for(const row of Object.values(data)){assert.deepEqual(row.contract.c4_policy,policy);assert.ok(row.text.includes('criterion_status=direct_status'));assert.ok(row.text.includes('현재 프롬프트 개정은 0.9,'));}
});
