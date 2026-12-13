import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
const sources=[
 ['internal/main/test_runner','fda47897da9f06cbe5bccaac7a623c2fd0b8e53a'],
 ['internal/process/pre_execution','e9ab2b2a8958e99a6cd9d4280641c05eedec18aa'],
 ['internal/test_runner/runner','58ab35bd606150849607fc5a2bede463dc136845'],
];
const native=process.binding('natives');
const records=sources.map(([key,official])=>{
 const text=native[key];if(typeof text!=='string')throw new Error('Runtime builtin source unavailable');
 const bytes=Buffer.from(text),gitBlob=createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
 return {module:key,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex'),runtime_git_blob:gitBlob,official_git_blob:official,matches_official_tag:gitBlob===official,official_url:'https://github.com/nodejs/node/blob/v24.18.0/lib/'+key+'.js'};
});
const result={node_version:process.version,platform:process.platform,arch:process.arch,executable:process.execPath,process_versions:process.versions,builtin_sources:records,source_reading_only:true,actual_model_calls:0,documentation_url:'https://nodejs.org/download/release/v24.18.0/docs/api/test.html#test-runner-execution-model'};
fs.writeFileSync(join(import.meta.dirname,'runtime.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({node_version:result.node_version,platform:result.platform,arch:result.arch,matches:records.map(r=>({module:r.module,matches:r.matches_official_tag}))}));
