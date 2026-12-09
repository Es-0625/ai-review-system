import {readFileSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {homedir} from 'node:os';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'),path=join(homedir(),'.codex/models_cache.json'),bytes=readFileSync(path),v=JSON.parse(bytes);
const result={kind:'read_only_model_cache_shape_inspection',observed_at:new Date().toISOString(),path,sha256:createHash('sha256').update(bytes).digest('hex'),bytes:bytes.length,client_version:v.client_version??null,fetched_at:v.fetched_at??null,model_count:v.models?.length??null,models:(v.models??[]).map(x=>({slug:x.slug,base_instructions_present:Object.hasOwn(x,'base_instructions'),model_messages_present:Object.hasOwn(x,'model_messages')})),identity_not_read_out:true,cache_modified:false,evaluation_model_calls:0};
const file='cache-inspection-'+Date.now()+'.json';writeFileSync(join(root,'records',file),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({file,...result}));
