import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
export const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
export const hashFile=file=>{const bytes=fs.readFileSync(file);return {bytes:bytes.length,sha256:hash(bytes)};};
export const writeJSON=(file,value)=>fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
export const readJSON=file=>JSON.parse(fs.readFileSync(file,'utf8'));
export const stable=value=>JSON.stringify(value&&typeof value==='object'&&!Array.isArray(value)?Object.fromEntries(Object.keys(value).sort().map(k=>[k,JSON.parse(stable(value[k]))])):Array.isArray(value)?value.map(v=>JSON.parse(stable(v))):value);
export function safeResolve(root,relative){
 if(typeof relative!=='string'||!relative||relative.includes('\\')||relative.includes('\0')||path.isAbsolute(relative)||/^[A-Za-z]:/.test(relative)||relative.split('/').some(p=>!p||p==='.'||p==='..'))throw new Error('UNSAFE_RELATIVE_PATH: '+relative);
 const absolute=path.resolve(root,...relative.split('/')),base=path.resolve(root),rel=path.relative(base,absolute);
 if(!rel||rel.startsWith('..')||path.isAbsolute(rel))throw new Error('UNSAFE_RELATIVE_PATH: '+relative);
 let current=base;for(const part of ['',...relative.split('/')]){if(part)current=path.join(current,part);if(fs.existsSync(current)&&fs.lstatSync(current).isSymbolicLink())throw new Error('SYMLINK_NOT_ALLOWED: '+current);}
 return absolute;
}
export function inventoryTree(root){
 const files=[],directories=[],issues=[];
 const walk=(directory,prefix='')=>{for(const item of fs.readdirSync(directory,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const relative=prefix+item.name,absolute=path.join(directory,item.name);try{const stat=fs.lstatSync(absolute);if(stat.isSymbolicLink()){issues.push({code:'SYMLINK_NOT_ALLOWED',path:relative});continue;}if(stat.isDirectory()){directories.push(relative);walk(absolute,relative+'/');}else if(stat.isFile())files.push({path:relative,...hashFile(absolute)});else issues.push({code:'NON_REGULAR_FILE',path:relative});}catch(error){issues.push({code:'INVENTORY_READ_ERROR',path:relative,message:error.message});}}};
 try{if(fs.lstatSync(root).isSymbolicLink())issues.push({code:'SYMLINK_NOT_ALLOWED',path:root});else walk(root);}catch(error){issues.push({code:'INVENTORY_READ_ERROR',path:root,message:error.message});}
 return {files,directories,issues};
}
