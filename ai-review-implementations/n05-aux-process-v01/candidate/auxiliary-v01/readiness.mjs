import fs from 'node:fs';
import {hash,safePath} from './common.mjs';
export function inspectAuxReadiness(root,request){
 const blocked=(code,status='failed')=>({status,errors:[code],ready:false,spawns_started:0,actual_model_calls:0});
 if(!Array.isArray(request?.required_files)||!request.required_files.length)return blocked('AUX_REQUIRED_FILES_EMPTY');
 // Exact file selection first: never replace missing files with discovery.
 for(const row of request.required_files){try{const p=safePath(root,row.path);if(hash(fs.readFileSync(p))!==row.sha256)return blocked('AUX_REQUIRED_FILE_HASH');}catch(e){return blocked(e.code==='ENOENT'?'AUX_REQUIRED_FILE_MISSING':e.code??'AUX_REQUIRED_FILE_INVALID');}}
 if(!['P1_static','P2_local_process'].includes(request.phase))return blocked('AUX_PHASE_NOT_ALLOWED');
 if(request.phase==='P2_local_process'&&(request.authorized!==true||request.prior_static_status!=='passed'||request.execution_ready!==true||!Array.isArray(request.execution_argv)||!request.execution_argv.length))return blocked('AUX_PROCESS_PHASE_NOT_READY','unavailable');
 if(request.actual_model_execution_allowed!==false||request.automatic_retry!==false)return blocked('AUX_EXECUTION_SCOPE');
 if(request.R3_B!=='undetermined'||JSON.stringify(request.approval_ids_only)!==JSON.stringify(['DEC01','DEC02','DEC03'])||request.approval_expanded!==false||request.user_final_semantic_review!=='not_run')return blocked('AUX_APPROVAL_SCOPE');
 return {status:'passed',errors:[],ready:true,spawns_started:0,actual_model_calls:0};
}
export function withAuxReadiness(root,request,action){const r=inspectAuxReadiness(root,request);if(!r.ready)return r;return action(r);}
