import path from 'node:path';
import {isMainThread} from 'node:worker_threads';
import {createRequire} from 'node:module';
import {writeJSON} from './io.mjs';
import {readObserverConfig} from './observer-config.mjs';
const config=readObserverConfig();
if(!isMainThread||process.env.NODE_TEST_CONTEXT===undefined||config.files.find(f=>f.entry===path.resolve(process.argv[1]??''))?.role!=='target')throw new Error('Detailed tracing is restricted to the exact synthetic target file child');
writeJSON(path.join(config.cell_directory,'target-identity.json'),{pid:process.pid,parent_pid:process.ppid,nonce:config.nonce,entry:path.resolve(process.argv[1]),trace_directory:config.trace_directory,kind:config.kind});
if(config.kind==='prepared_comparison'){process.env.M07_MONITOR_EXIT_TRACE_DIR=config.trace_directory;createRequire(import.meta.url)(config.target_tracer);}else createRequire(import.meta.url)('./synthetic-target-trace.mjs');
