import test from 'node:test';
import assert from 'node:assert/strict';
import {api,dir,fs,join,jsonBytes} from './m07-live18-fixtures.mjs';
test('live18 rejects dangling static junction ancestors before output creation',async()=>{
 const f=dir(),target=join(dir(),'uncreated-target'),alias=join(f,'dangling');fs.symlinkSync(target,alias,'junction');
 try{assert.equal(fs.existsSync(alias),false);assert.equal(fs.lstatSync(alias).isSymbolicLink(),true);const {runDirectory}=await api('plan');assert.throws(()=>runDirectory(join(alias,'records')),/alias|junction|symlink/i);assert.equal(fs.existsSync(target),false);}finally{fs.writeFileSync(join(f,'dangling-alias-evidence.json'),jsonBytes({origin:'synthetic_dangling_alias',alias,target,target_created:fs.existsSync(target),removed_link_only:true}));fs.unlinkSync(alias);}
});
