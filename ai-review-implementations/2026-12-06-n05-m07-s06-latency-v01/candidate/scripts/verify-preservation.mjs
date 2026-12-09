import {readFileSync,readdirSync,statSync} from 'node:fs';
import {join,resolve,relative,basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {randomUUID} from 'node:crypto';
import {ArtifactStore,sha256} from '../src/artifacts.mjs';
const root=fileURLToPath(new URL('../../',import.meta.url)),workspace=resolve(root,'../..');
const baseline=JSON.parse(readFileSync(join(root,'records','source-baseline-v02.json'),'utf8'));
const originals=baseline.map(d=>{try{const b=readFileSync(join(workspace,d.path));return {...d,unchanged:sha256(b)===d.sha256&&b.length===d.bytes};}catch(e){return {...d,unchanged:false,error:e.message};}});
const originalVendor=JSON.parse(readFileSync(join(root,'records','vendor-files.json'),'utf8'));
const vendor=originalVendor.map(d=>{const b=readFileSync(join(root,'candidate/vendor/f01',basename(d.path)));return {path:'candidate/vendor/f01/'+basename(d.path),matches_original:sha256(b)===d.sha256&&b.length===d.bytes};});
const rules=readFileSync(join(root,'candidate/vendor/basis/f01-rules-v07.json'));
const rulesOriginal=readFileSync(join(workspace,'ai-review-implementations/2026-12-01-f01-basis-v01/candidate/basis/f01-rules-v07.json'));
vendor.push({path:'candidate/vendor/basis/f01-rules-v07.json',matches_original:sha256(rules)===sha256(rulesOriginal)});
function files(dir){return readdirSync(dir,{withFileTypes:true}).flatMap(d=>d.isDirectory()?files(join(dir,d.name)):[join(dir,d.name)]);}
const current=files(join(root,'candidate')).map(p=>{const bytes=readFileSync(p);return {path:relative(root,p).replaceAll('\\','/'),bytes:bytes.length,sha256:sha256(bytes)};});
const store=new ArtifactStore(join(root,'records','preservation',randomUUID()));
const record=store.append('preservation-result',{checked_at:new Date().toISOString(),originals,vendor,current_candidate_manifest:current,originals_unchanged:originals.every(x=>x.unchanged),vendor_unchanged:vendor.every(x=>x.matches_original)});
console.log(JSON.stringify({record,original_count:originals.length,originals_unchanged:originals.every(x=>x.unchanged),vendor_count:vendor.length,vendor_unchanged:vendor.every(x=>x.matches_original),candidate_file_count:current.length},null,2));
process.exitCode=originals.every(x=>x.unchanged)&&vendor.every(x=>x.matches_original)?0:1;
