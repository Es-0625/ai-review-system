import fs from 'node:fs';
import {join,resolve,relative,isAbsolute} from 'node:path';
const ROOT=resolve(import.meta.dirname,'..');
export function recordBody(label){
 const directory=resolve(process.env.N05_REPRO_RECORD_DIR??''),rel=relative(join(ROOT,'records'),directory);
 if(!rel||rel.startsWith('..')||isAbsolute(rel))throw new Error('Diagnostic record directory must be owned');
 const result={kind:'diagnostic_body',label,case_id:process.env.N05_REPRO_CASE,pid:process.pid,parent_pid:process.ppid,argv:process.argv,execArgv:process.execArgv,node_options:process.env.NODE_OPTIONS??null,node_test_context:process.env.NODE_TEST_CONTEXT??null,value:2+2};
 fs.writeFileSync(join(directory,'body-'+label+'-'+process.pid+'.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
 return result;
}
