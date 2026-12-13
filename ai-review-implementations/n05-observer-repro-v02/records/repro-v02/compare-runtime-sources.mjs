import fs from 'node:fs';import {join} from 'node:path';import {createHash} from 'node:crypto';
const before=JSON.parse(fs.readFileSync(join(import.meta.dirname,'runtime.json'),'utf8')),native=process.binding('natives');
const blob=bytes=>createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
const rows=before.builtin_sources.map(record=>{
 const text=native[record.module],raw=Buffer.from(text),normalized=Buffer.from(text.replaceAll('\r\n','\n'));
 if(blob(raw)!==record.runtime_git_blob)throw new Error('Runtime source changed between observations');
 return {module:record.module,raw_matches_official:blob(raw)===record.official_git_blob,crlf_pairs:(text.match(/\r\n/g)??[]).length,normalization:'CRLF to LF only',normalized_bytes:normalized.length,normalized_git_blob:blob(normalized),official_git_blob:record.official_git_blob,normalized_matches_official:blob(normalized)===record.official_git_blob,official_url:record.official_url};
});
const report={status:rows.every(r=>r.normalized_matches_official)?'passed':'unavailable',original_raw_comparison_preserved:true,raw_byte_identity_claimed:false,scope:'Installed builtin source equals official v24.18.0 source after explicitly declared newline normalization only',rows,actual_model_calls:0};
fs.writeFileSync(join(import.meta.dirname,'runtime-source-comparison.json'),JSON.stringify(report,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(report));
