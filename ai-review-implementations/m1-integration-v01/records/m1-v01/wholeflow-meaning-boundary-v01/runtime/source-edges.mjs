/** Bounded declarations cover computed module selection and historical data anchors. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {W} from './paths.mjs';
export function inspectSourceEdges(edges,manifest){
 assert.equal(edges.schema_version,'M1-MEANING-SOURCE-EDGES-0.1');
 const by=new Map(manifest.files.map(ref=>[ref.record_ref,ref])),sites=[],urls=[],processSites=[],selected=[];
 for(const ref of manifest.files){
  if(!/\.(?:mjs|py)$/u.test(ref.record_ref))continue;
  fs.readFileSync(ref.record_ref,'utf8').split(/\r?\n/).forEach((text,index)=>{
   if(ref.record_ref.endsWith('.mjs')&&/\bimport\s*\(/u.test(text)&&!/\bimport\(\s*['"][^'"]+['"]\s*\)/u.test(text))sites.push({importer:ref,line:index+1,expression:text.trim()});
   for(const match of text.matchAll(/new URL\(([^,\n]+),\s*import\.meta\.url\s*\)/gu))urls.push({importer:ref,line:index+1,expression:match[0],argument:match[1].trim(),kind:/new Worker\(/u.test(text)?'worker':'resource'});
   if(/new Worker\(/u.test(text))assert.ok(urls.some(site=>site.importer===ref&&site.line===index+1),'Worker requires a declared URL source selection');
   if(/\b(?:spawn|spawnSync|execFile|execSync|execFileSync|fork|subprocess\.run)\s*\(/u.test(text))processSites.push({importer:ref,line:index+1,expression:text.trim()});
   if(ref.record_ref.endsWith('acceptance-v02\\owned-run.mjs'))for(const m of text.matchAll(/join\(base,'((?:reporter|observe)\.mjs|job-guard\.py)'\)/gu))selected.push({importer:ref,line:index+1,expression:m[0],target:path.join(path.dirname(ref.record_ref),m[1])});
   if(ref.record_ref.endsWith('acceptance-v02\\job-guard.py'))for(const m of text.matchAll(/Path\(__file__\)\.with_name\('([^']+\.py)'\)/gu))selected.push({importer:ref,line:index+1,expression:m[0],target:path.join(path.dirname(ref.record_ref),m[1])});
  });
 }
 assert.deepEqual(edges.computed_imports.map(({targets,selection,...site})=>site),sites,'Every computed import site requires an exact bounded declaration');
 for(const edge of edges.computed_imports){
  assert.ok(typeof edge.selection==='string'&&edge.selection.length>0);assert.ok(edge.targets.length>0);
  for(const target of edge.targets)assert.deepEqual(by.get(target.record_ref),target,'Computed target absent from final static closure');
 }
 assert.ok(edges.material_containers.length>0);assert.equal(edges.historical_record_trees_repacked,false);
 for(const container of edges.material_containers){assert.deepEqual(by.get(container.descriptor.record_ref),container.descriptor);assert.ok(typeof container.validation==='string'&&container.validation.length>0);}
 assert.deepEqual(edges.module_relative_urls.map(({targets,directory,anchor,selection,...site})=>site),urls,'Every module-relative URL selection requires its exact declaration');
 for(const edge of edges.module_relative_urls){
  const literal=edge.argument.match(/^['"]([^'"]+)['"]$/u),expected=literal?path.resolve(path.dirname(edge.importer.record_ref),literal[1]):null;
  if(edge.directory){assert.equal(edge.targets.length,0);assert.equal(edge.directory,expected);continue;}
  assert.ok(edge.targets.length>0);
  if(expected)assert.deepEqual(edge.targets.map(ref=>ref.record_ref),[expected],'Literal URL target substituted');
  for(const target of edge.targets){
   if(edge.anchor){
    assert.notEqual(edge.kind,'worker','Executable Worker code cannot be replaced by a historical data anchor');assert.deepEqual(by.get(edge.anchor.record_ref),edge.anchor);
    const container=JSON.parse(readArtifact(edge.anchor,{roots:[W]}));assert.deepEqual(container.files.find(ref=>ref.record_ref===target.record_ref),target);readArtifact(target,{roots:[W]});
   }else assert.deepEqual(by.get(target.record_ref),target,'URL target absent from final source closure');
  }
 }
 assert.deepEqual(edges.process_selected_code.map(({targets,selection,...site})=>site),selected.map(({target,...site})=>site),'Every fixed process helper selection requires its exact declaration');
 for(let index=0;index<selected.length;index++){const edge=edges.process_selected_code[index];assert.deepEqual(edge.targets,[by.get(selected[index].target)],'Process-selected helper absent or substituted');assert.ok(edge.targets[0]);}
 assert.deepEqual(edges.process_boundaries.map(({classification,...site})=>site),processSites,'Every preserved process boundary requires an explicit usage classification');
 for(const boundary of edges.process_boundaries)assert.ok(typeof boundary.classification==='string'&&boundary.classification.length>0);
 return {status:'passed',computed_import_sites:sites.length,module_relative_url_sites:urls.length,process_selected_helpers:selected.length,process_boundaries:processSites.length,material_containers:edges.material_containers.length,historical_record_trees_repacked:false};
}
