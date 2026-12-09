import {fs,ROOT,join,pathToFileURL} from './m07-latency-fixtures.mjs';
const asURL=s=>'data:text/javascript;base64,'+Buffer.from(s).toString('base64');
const absolute=(source,dir)=>source.replace(/from '([^']+)'/g,(a,s)=>s.startsWith('.')?`from '${pathToFileURL(join(ROOT,'candidate',dir,s)).href}'`:a);
export async function syntheticRuntime({isolationFail=false,inflight=false}={}){
 let operations=fs.readFileSync(join(ROOT,'candidate/transport-latency-v01/runtime-operations.mjs'),'utf8');
 operations=operations.replace("new URL('../transport/runtime-selection.json',import.meta.url)",`new URL(${JSON.stringify(pathToFileURL(join(ROOT,'candidate/transport/runtime-selection.json')).href)})`);
 // Only external version subprocess and credential-home boundaries are authored.
 // Product file reading, hash matching, stage transitions and AppServer flow run.
 operations=operations.replace("promisify(execFile)(selection.executable,['--version'],{windowsHide:true,encoding:'utf8',maxBuffer:1024*1024})","Promise.resolve({stdout:selection.version,stderr:''})");
 operations=operations.replace('export async function withIsolatedHome(', 'async function unusedOperationalHome(');
 operations=operations.replace('return {executable:resolve(selection.executable),version:selection.version,sha256:selection.sha256};',`return {executable:process.execPath,prefixArgs:[${JSON.stringify(join(ROOT,'candidate/test/support/latency-appserver.mjs'))},${JSON.stringify(inflight?'inflight':'success')}],version:selection.version,sha256:selection.sha256};`);
 operations+=`\nexport async function withIsolatedHome(args,callback){${isolationFail?"throw new Error('Synthetic isolation preparation failed');":"const context={workingDirectory:args.authSource,environment:{},secrets:[],isolation:{origin:'synthetic local home no authentication'}};return {value:await callback(context),isolation:context.isolation};"}}`;
 const operationURL=asURL(absolute(operations,'transport-latency-v01'));
 let app=fs.readFileSync(join(ROOT,'candidate/transport-latency-v01/appserver.mjs'),'utf8').replace("import {requireLiveScope} from './scope.mjs';","const requireLiveScope=()=>{}; // Test-only local fixture graph").replace('const disabledSkills=await localSkillPaths();','const disabledSkills=[];');
 const appURL=asURL(absolute(app,'transport-latency-v01'));
 let runtime=fs.readFileSync(join(ROOT,'candidate/transport-latency-v01/runtime.mjs'),'utf8').replace("import {requireLiveScope} from './scope.mjs';","const requireLiveScope=()=>{}; // Test-only local fixture graph").replace("from './runtime-operations.mjs'",`from '${operationURL}'`).replace("from './appserver.mjs'",`from '${appURL}'`);
 return import(asURL(absolute(runtime,'transport-latency-v01')));
}
