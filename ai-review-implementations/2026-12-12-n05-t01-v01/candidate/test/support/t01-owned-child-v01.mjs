// Intentional failing LOCAL children. No product evaluation or external calls.
import {spawn} from 'node:child_process';
import test from 'node:test';
const child=spawn(process.execPath,['-e','setInterval(()=>{},1000)'],{stdio:'ignore',windowsHide:true});
process.send?.({type:'owned_child',owner_pid:process.pid,pid:child.pid});
if(process.argv[2]==='sync-stall')setImmediate(()=>{for(;;){}});
else test('authored native timeout leaves owned process for outer containment',{timeout:30},async()=>{await new Promise(()=>{});});
