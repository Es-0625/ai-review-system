import {readdirSync,lstatSync} from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
import {readPath,readArtifact,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';

const archives=new WeakSet(),variants=new WeakMap();
const requireValue=(ok,message)=>{if(!ok)throw new EvidenceError(message);};
const safe=name=>typeof name==='string'&&name.length>0&&!name.includes('\\')&&!name.includes(':')&&!name.startsWith('/')&&name.split('/').every(p=>p&&p!=='.'&&p!=='..');

export function readHistoricalComparisonBundle(bundleDirectory){
 const root=resolve(bundleDirectory),binding=strictParse(readPath(join(root,'candidate/evaluation/comparison-bundle-lock.json'),{roots:[root]}).bytes);
 requireValue(binding.schema_version==='N05-HISTORICAL-COMPARISON-BINDING-0.1'&&binding.relative_bundle==='historical/comparison-v01'&&binding.manifest?.path==='archive-manifest.json','Historical comparison binding differs');
 const directory=join(root,binding.relative_bundle);
 const manifestRef={record_ref:join(directory,binding.manifest.path),bytes:binding.manifest.bytes,sha256:binding.manifest.sha256};
 const manifest=strictParse(readArtifact(manifestRef,{roots:[root]}));
 requireValue(manifest.schema_version==='N05-HISTORICAL-COMPARISON-ARCHIVE-0.1'&&Array.isArray(manifest.files)&&manifest.files.length>0,'Historical archive manifest invalid');
 const names=manifest.files.map(f=>f.path);
 requireValue(names.every(safe)&&new Set(names).size===names.length&&!names.includes('archive-manifest.json'),'Historical archive paths invalid');
 const actual=[];
 function walk(dir){
  requireValue(!lstatSync(dir).isSymbolicLink(),'Historical archive directory alias');
  for(const item of readdirSync(dir,{withFileTypes:true})){
   requireValue(!item.isSymbolicLink(),'Historical archive member alias');
   const path=join(dir,item.name);
   if(item.isDirectory())walk(path);
   else {requireValue(item.isFile(),'Historical archive member is not a file');actual.push(relative(directory,path).replaceAll('\\','/'));}
  }
 }
 walk(directory);
 requireValue(JSON.stringify(actual.sort())===JSON.stringify([...names,'archive-manifest.json'].sort()),'Historical archive inventory differs; missing or unlisted member');
 for(const file of manifest.files)readArtifact({record_ref:join(directory,file.path),bytes:file.bytes,sha256:file.sha256},{roots:[root]});
 const result={root,directory,sha256:manifestRef.sha256,manifestRef,files:manifest.files};archives.add(result);return result;
}

export function bindHistoricalVariant(variant,archive){
 requireValue(archives.has(archive),'Verified historical archive required');
 const code=variant.id==='OLD'?'legacy/candidate':variant.id==='NEW'?'candidate':null;
 requireValue(code&&variant.code_directory===code,'Historical evaluator identity differs');
 for(const member of ['evaluation/meaning.mjs','src/semantic.mjs'])requireValue(archive.files.some(f=>f.path===code+'/'+member),'Historical evaluator member not pinned');
 variants.set(variant,{bundleRoot:archive.root,archiveSha256:archive.sha256,code});return variant;
}

export async function loadHistoricalEvaluator(variant){
 const identity=variants.get(variant);requireValue(identity,'Evaluator must come from a verified historical plan');
 const archive=readHistoricalComparisonBundle(identity.bundleRoot);
 requireValue(archive.sha256===identity.archiveSha256,'Historical archive binding changed after plan validation');
 const base=join(archive.directory,identity.code);
 const [provider,inspector]=await Promise.all([
  import(pathToFileURL(join(base,'evaluation/meaning.mjs')).href),
  import(pathToFileURL(join(base,'src/semantic.mjs')).href),
 ]);
 requireValue(typeof provider.createMeaningProvider==='function'&&typeof inspector.inspectSemantic==='function','Historical evaluator exports missing');
 return {createMeaningProvider:provider.createMeaningProvider,inspectSemantic:inspector.inspectSemantic};
}
