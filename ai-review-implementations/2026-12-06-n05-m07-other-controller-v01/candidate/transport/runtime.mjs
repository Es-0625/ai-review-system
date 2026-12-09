import {readFile,mkdtemp,writeFile,mkdir,rm,realpath,lstat,chmod} from 'node:fs/promises';
import {homedir,tmpdir} from 'node:os';
import {join,resolve,dirname,basename,isAbsolute} from 'node:path';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {sha256} from './codex.mjs';
import {runAppServer} from './appserver.mjs';
import {readFileSync} from 'node:fs';

const selectionBytes=readFileSync(new URL('./runtime-selection.json',import.meta.url));
const selection=JSON.parse(selectionBytes);
if(sha256(selectionBytes)!=='c2b52cdebdbc7c2a2579b8a4a39d86ad751b97c62fec947f1f6073aa2896f461')throw new Error('Pinned runtime selection changed');
export const INSTALLED_RUNTIME=Object.freeze(selection);
export async function verifyRuntimeSelection(selection){
 if(!selection||!isAbsolute(selection.executable??'')||! /^[a-f0-9]{64}$/.test(selection.sha256??'')||typeof selection.version!=='string')throw new Error('Explicit runtime path, version and hash required');
 const bytes=await readFile(selection.executable);
 if(sha256(bytes)!==selection.sha256)throw new Error('Selected executable hash mismatch');
 const output=await promisify(execFile)(selection.executable,['--version'],{windowsHide:true,encoding:'utf8',maxBuffer:1024*1024});
 if(output.stdout.trim()!==selection.version||output.stderr.trim())throw new Error('Selected executable version mismatch or diagnostic warning');
 return {executable:resolve(selection.executable),version:selection.version,sha256:selection.sha256};
}

/** No user config, rules, skills, caches or refresh credential are copied.
 * The access snapshot is private temporary state, never an evaluation artifact.
 * An expired snapshot fails closed; this code never refreshes the source login.
 */
export async function withIsolatedHome({authSource=join(homedir(),'.codex','auth.json')}={},callback){
 const original=await readFile(authSource);let auth;
 try{auth=JSON.parse(original);}catch{throw new Error('Managed authentication snapshot is malformed');}
 const t=auth.tokens;
 if(auth.auth_mode!=='chatgpt'||!t||['access_token','id_token','account_id'].some(k=>typeof t[k]!=='string'||!t[k]))throw new Error('Managed ChatGPT access token snapshot unavailable');
 let exp;try{exp=JSON.parse(Buffer.from(t.access_token.split('.')[1],'base64url')).exp;}catch{throw new Error('Managed access token expiry unavailable');}
 if(!Number.isFinite(exp)||exp*1000<=Date.now())throw new Error('Managed access token expired; refresh it through the original signed-in app');
 const tempBase=await realpath(tmpdir()),home=await mkdtemp(join(tempBase,'n05-isolated-'));
 const isolation={kind:'isolated_access_snapshot',home,source_auth_unchanged:null,refresh_credential_copied:false,config_copied:false,cleanup_status:'pending',access_expiry_checked:true};
 let value,error;
 try{
  if(process.platform==='win32'){
   const system32=join(process.env.SystemRoot??'C:/Windows','System32'),execute=promisify(execFile),opts={windowsHide:true,encoding:'utf8',maxBuffer:1024*1024};
   const identity=await execute(join(system32,'whoami.exe'),['/user','/fo','csv','/nh'],opts),sid=identity.stdout.match(/S-1-5-[0-9-]+/)?.[0];
   if(!sid)throw new Error('Private temporary home owner unavailable');
   // Native ACL operation on this newly-created directory only. No execution policy change.
   await execute(join(system32,'icacls.exe'),[home,'/inheritance:r','/grant:r',`*${sid}:(OI)(CI)F`,'*S-1-5-18:(OI)(CI)F'],opts);
   const verify='$a = [IO.Directory]::GetAccessControl($env:N05_PRIVATE_HOME); $r = $a.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]); $ok = $a.AreAccessRulesProtected -and $r.Count -eq 2; foreach($x in $r) { if($x.IsInherited -or $x.IdentityReference.Value -notin @($env:N05_PRIVATE_OWNER,"S-1-5-18") -or $x.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow -or $x.FileSystemRights -ne [Security.AccessControl.FileSystemRights]::FullControl) { $ok=$false } }; [Console]::WriteLine($ok)';
   const output=await execute(join(system32,'WindowsPowerShell/v1.0/powershell.exe'),['-NoProfile','-NonInteractive','-Command',verify],{...opts,env:{...process.env,N05_PRIVATE_HOME:home,N05_PRIVATE_OWNER:sid}});
   if(output.stderr.trim()||output.stdout.trim()!=='True')throw new Error('Private temporary home permissions unavailable');
   isolation.permissions={status:'passed',mode:'windows_current_user_and_system'};
  }else{await chmod(home,0o700);if(((await lstat(home)).mode&0o777)!==0o700)throw new Error('Private temporary home permissions unavailable');isolation.permissions={status:'passed',mode:'posix_0700'};}
  const snapshot={auth_mode:'chatgpt',OPENAI_API_KEY:null,tokens:{id_token:t.id_token,access_token:t.access_token,refresh_token:'',account_id:t.account_id},last_refresh:new Date().toISOString()};
  await writeFile(join(home,'auth.json'),JSON.stringify(snapshot),{flag:'wx',mode:0o600});
  const workingDirectory=join(home,'work');await mkdir(workingDirectory);
  // Assign CODEX_HOME only in the child environment. Parent state stays unchanged.
  value=await callback({home,workingDirectory,environment:{...process.env,CODEX_HOME:home},secrets:[t.access_token,t.id_token,t.account_id],isolation});
 }catch(e){error=e;}
 finally{
  try{
   // Check the resolved absolute deletion target before recursive cleanup.
   const actual=await realpath(home),stat=await lstat(home);
   if(actual!==home||dirname(actual)!==tempBase||!basename(actual).startsWith('n05-isolated-')||stat.isSymbolicLink())throw new Error('Temporary home cleanup boundary mismatch');
   await rm(actual,{recursive:true,force:false});isolation.cleanup_status='passed';
  }catch(e){isolation.cleanup_status='failed';error??=e;}
  try{isolation.source_auth_unchanged=(await readFile(authSource)).equals(original);if(!isolation.source_auth_unchanged)throw new Error('Source authentication changed during isolated run; recheck required');}catch(e){error??=e;}
 }
 if(error){error.isolation=isolation;throw error;}
 return {value,isolation};
}

export async function runIsolatedAppServer(options){
 let response,runtime,isolation,invoked=false;
 try{
  runtime=await verifyRuntimeSelection(options.runtimeSelection);
  const run=await withIsolatedHome({authSource:options.authSource},async context=>{
   invoked=true;
   response=await runAppServer({...options,executable:runtime.executable,prefixArgs:[],provider:{},workingDirectory:context.workingDirectory,environment:context.environment,secrets:context.secrets,verifyEnvironment:true});
   return response;
  });
  isolation=run.isolation;
  const record={kind:'isolated_runtime_observation',runtime,isolation,probe_only:options.probeOnly===true,transport_record:response.transport.record_ref,evaluation_model_calls:response.transport.turn_start_dispatch_count};
  const file=join(options.artifactDirectory,'runtime-observation.json');await writeFile(file,JSON.stringify(record,null,2)+'\n',{flag:'wx'});
  response.runtimeObservation={...record,record_ref:file};return response;
 }catch(error){
  isolation=error.isolation??isolation??null;
  // Keep low-level bytes/accounting if cleanup or authentication verification failed.
  if(response&&!error.response){error.response=response;error.record=response.transport;error.outputBytes=response.outputBytes;}
  if(!invoked&&!error.record){error.record={kind:'codex_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:0,turn_start_acknowledged_count:0,start_uncertain:false,preparation_failed:true};error.response={outputBytes:null,transport:error.record,usage:null};}
  error.runtimeObservation={runtime:runtime??null,isolation};throw error;
 }
}
