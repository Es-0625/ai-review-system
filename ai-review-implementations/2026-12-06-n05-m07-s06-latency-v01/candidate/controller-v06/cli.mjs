import {requireValue} from './plan.mjs';
export function parseArguments(args){const [command,file,...extra]=args;requireValue(extra.length===0&&typeof file==='string'&&file.trim()&&['--inspect','--probe-environment','--run-batch'].includes(command),'Usage: --inspect|--probe-environment|--run-batch <config.json>; one explicit batch only');return {command,file};}
export function validateConfig(command,config){
 const allowed=['directory','batchId','requestRef','controlFile','authorizationRef','localCheckRef','environmentEvidenceRef'];
 requireValue(config&&typeof config==='object'&&!Array.isArray(config)&&Object.keys(config).every(k=>allowed.includes(k))&&typeof config.directory==='string'&&config.directory.trim()&&['EP01','EP02','EP03'].includes(config.batchId),'Closed live18 configuration requires directory and batchId; injection/policy/mode overrides forbidden');
 for(const key of ['requestRef','authorizationRef','localCheckRef','environmentEvidenceRef'])if(config[key]!==undefined&&config[key]!==null){const r=config[key];requireValue(r&&Object.keys(r).sort().join(',')==='bytes,record_ref,sha256'&&typeof r.record_ref==='string'&&/^[a-f0-9]{64}$/.test(r.sha256??'')&&Number.isSafeInteger(r.bytes)&&r.bytes>=0,'Malformed closed artifact '+key);}
 requireValue(config.controlFile===undefined||typeof config.controlFile==='string','Invalid control file');return {...config,executionMode:'live'};
}
