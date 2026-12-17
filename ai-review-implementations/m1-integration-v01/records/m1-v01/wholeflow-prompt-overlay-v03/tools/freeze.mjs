// Build-time only. No runtime factory invokes this file or accepts alternate pins.
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {createHash} from 'node:crypto';
import {directory,originalRoot,originals,targetRoles,unchangedRoles,materialPaths,fullInstructions} from '../materials.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex'),json=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
const descriptor=p=>{const b=readFileSync(p);return {record_ref:p,sha256:hash(b),bytes:b.length};};
const files=new Set();
function visit(p){p=resolve(p);if(files.has(p))return;files.add(p);if(!p.endsWith('.mjs'))return;const t=readFileSync(p,'utf8');for(const m of t.matchAll(/(?:from\s*|import\s*\(\s*|new URL\(\s*|\bread\(\s*|\breadBound\(\s*)['"](\.[^'"]+)['"]/g)){const q=resolve(dirname(p),m[1]);if(!q.startsWith(directory)&&existsSync(q))visit(q);}}
visit(join(originalRoot,'wholeflow-dispatch-connection-proposal-v01/factory.mjs'));visit(join(directory,'materials.mjs'));files.delete(join(directory,'materials.mjs'));
// Caller files identify construction sites, without copying their provider graph.
for(const names of Object.values(materialPaths))for(const p of names)files.add(join(originalRoot,p));
const sources=[...files].sort().map(descriptor),originalPath=join(directory,'original-sources.json');
if(existsSync(originalPath)){if(JSON.stringify(JSON.parse(readFileSync(originalPath)).sources)!==JSON.stringify(sources))throw new Error('Original dependency baseline changed');}
else writeFileSync(originalPath,json({schema_version:'M1-PROMPT-OVERLAY-ORIGINAL-SOURCES-0.1',scope:'Static factory/material import closure and explicit caller/material files only',sources}),{flag:'wx'});
const block=readFileSync(join(directory,'evidence-direction.txt'),'utf8'),values=originals(),bindings={schema_version:'M1-PROMPT-OVERLAY-BINDINGS-0.1',overlay:descriptor(join(directory,'evidence-direction.txt')),unchanged_roles:unchangedRoles,roles:{}};
for(const role of targetRoles){const value=values[role],effective=value.system+'\n\n'+block;bindings.roles[role]={arm:role.startsWith('baseline_')?'baseline':'candidate',original_system_sha256:hash(value.system),schema_sha256:hash(JSON.stringify(value.outputSchema,null,2)),overlay_sha256:hash(block),effective_system_sha256:hash(effective),full_instructions_sha256:hash(fullInstructions(effective,value.outputSchema)),materials:materialPaths[role].map(p=>descriptor(join(originalRoot,p)))};}
writeFileSync(join(directory,'bindings.json'),json(bindings));
const production=['index.mjs','materials.mjs','contract.mjs','trace.mjs','factory.mjs','evidence-direction.txt'];
const sourceLock={schema_version:'M1-PROMPT-OVERLAY-SOURCES-0.1',sources:[...sources,...production.map(n=>descriptor(join(directory,n)))],excluded:'pins.mjs is read against its import-time bytes; later integration must pin the entire component including pins, bindings, and source-lock. No external source manifest is changed.'};
writeFileSync(join(directory,'source-lock.json'),json(sourceLock));
writeFileSync(join(directory,'pins.mjs'),'// Fixed build outputs; never accept caller replacements.\nexport const BINDINGS=Object.freeze('+JSON.stringify(descriptor(join(directory,'bindings.json')))+');\nexport const SOURCE_LOCK=Object.freeze('+JSON.stringify(descriptor(join(directory,'source-lock.json')))+');\n');
console.log(JSON.stringify({original_sources:sources.length,frozen_sources:sourceLock.sources.length,bindings:descriptor(join(directory,'bindings.json')),source_lock:descriptor(join(directory,'source-lock.json'))}));
