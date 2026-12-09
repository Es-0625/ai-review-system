import fs from 'node:fs';
import path from 'node:path';
import {hash} from './io.mjs';

export function nativeReportArgs(directory){
 if(!path.isAbsolute(directory))throw new Error('An absolute cell-local native report directory is required');
 return ['--report-on-fatalerror',`--report-directory=${directory}`,'--report-exclude-env'];
}

// Raw reports are never rewritten or copied into the JSON inventory. In
// particular, no environment values are included in returned diagnostics.
export function collectNativeReports({directory,argv=[],filesystem=fs}){
 const files=[],issues=[];
 const expected=nativeReportArgs(directory);
 const configured=expected.every(flag=>argv.includes(flag))&&['--report-on-fatalerror','--report-directory','--report-exclude-env'].every(prefix=>argv.filter(arg=>arg===prefix||arg.startsWith(prefix+'=')).length===1);
 if(!configured)issues.push({code:'NATIVE_REPORT_CONFIGURATION_UNAVAILABLE'});
 let collection_status='complete',entries=[];
 try{const stat=filesystem.lstatSync(directory);if(!stat.isDirectory()||stat.isSymbolicLink())throw Object.assign(new Error('Regular directory required'),{code:'NOT_REGULAR_DIRECTORY'});entries=filesystem.readdirSync(directory).sort();}
 catch(error){collection_status='unavailable';issues.push({code:'NATIVE_REPORT_DIRECTORY_UNAVAILABLE',path:directory,error:{name:error.name,code:error.code??null}});}
 for(const name of entries){
  const file=path.join(directory,name),row={path:file,bytes:null,sha256:null,json_valid:false,error:null};
  try{
   const stat=filesystem.lstatSync(file);if(!stat.isFile()||stat.isSymbolicLink())throw Object.assign(new Error('Regular report file required'),{code:'NOT_REGULAR_FILE'});
   const bytes=filesystem.readFileSync(file);row.bytes=bytes.length;row.sha256=hash(bytes);
   let value;try{value=JSON.parse(bytes.toString('utf8'));}catch{throw Object.assign(new Error('Malformed report JSON'),{code:'MALFORMED_REPORT_JSON'});}
   row.json_valid=Boolean(value&&typeof value==='object'&&value.header&&typeof value.header==='object');
   if(!row.json_valid)throw Object.assign(new Error('Missing native report header'),{code:'REPORT_HEADER_UNAVAILABLE'});
   if(Object.hasOwn(value,'environmentVariables'))issues.push({code:'NATIVE_REPORT_ENVIRONMENT_SECTION_PRESENT',path:file});
  }catch(error){row.error={name:error.name,code:error.code??null};collection_status='unavailable';issues.push({code:'NATIVE_REPORT_FILE_UNAVAILABLE',path:file,error:row.error});}
  files.push(row);
 }
 if(files.length)issues.push({code:'UNEXPLAINED_NATIVE_REPORTS_OBSERVED',count:files.length});
 const report_observation=files.length?'reports_observed':collection_status==='complete'&&configured?'no_report_observed':'unavailable';
 return {complete:configured&&collection_status==='complete'&&issues.length===0,enabled:configured,exclude_environment:configured,collection_status,report_observation,directory,files,issues,interpretation:'Enabled readable empty inventory means only no_report_observed. Every observed report blocks continuation pending explanation; no conclusion that a fatal error did not occur is made.'};
}
