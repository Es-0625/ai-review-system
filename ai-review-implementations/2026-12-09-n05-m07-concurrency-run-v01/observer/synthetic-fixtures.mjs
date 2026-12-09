import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {readJSON,safeResolve,hashFile,stable} from './io.mjs';
export const TASK_ROOT=path.resolve(import.meta.dirname,'..');
const runtimeURL=pathToFileURL(path.join(import.meta.dirname,'synthetic-fixture-runtime.mjs')).href;
export const fixtureSource=id=>`// Authored local synthetic fixture. No product module imports or provider calls.\nimport { runSyntheticFile } from ${JSON.stringify(runtimeURL)};\nawait runSyntheticFile(${JSON.stringify(id)});\n`;
export function fixtureDescriptors(directory,plan){return plan.files.map(file=>({...file,entry:path.join(directory,file.role==='target'?'00-target':'10-peers',path.basename(file.relative_path))})).sort((a,b)=>a.entry<b.entry?-1:a.entry>b.entry?1:0);}
export function validateLaunchConfig(config){
 if(!config||config.kind!=='internally_authored_local_synthetic'||config.task_root!==TASK_ROOT||!/^local-synthetic-[0-9a-f-]{36}$/.test(path.basename(config.run_directory??''))||!/^[0-9a-f-]{36}$/.test(config.nonce??'')||!['normal','target_exit7'].includes(config.scenario))throw new Error('Fixed internal synthetic config and nonce required; actual execution disabled');
 const records=path.join(TASK_ROOT,'records'),relative=path.relative(records,config.run_directory).split(path.sep).join('/');
 if(relative.includes('/'))throw new Error('Synthetic run must be an immediate new records root');safeResolve(records,relative);
 const expectedFixtureRoot=path.join(config.run_directory,'fixtures');if(config.fixture_directory!==expectedFixtureRoot)throw new Error('Fixed synthetic fixture directory required');safeResolve(config.run_directory,'fixtures');
 const plan=readJSON(path.join(TASK_ROOT,'plan/comparison-plan-v01.json')),cell=plan.schedule.find(c=>c.cell_id===config.cell?.cell_id);
 if(!cell||stable(config.cell)!==stable(cell))throw new Error('Frozen synthetic cell config required');
 const expected=fixtureDescriptors(expectedFixtureRoot,plan);
 if(stable(config.files)!==stable(expected))throw new Error('Fixed authored synthetic file identities required');
 if(config.cell_directory!==path.join(config.run_directory,'cells',cell.cell_id)||config.trace_directory!==path.join(config.cell_directory,'target-trace')||config.barrier_directory!==path.join(config.cell_directory,'synthetic-barriers'))throw new Error('Synthetic evidence paths cannot be overridden');
 for(const file of expected){safeResolve(config.run_directory,path.relative(config.run_directory,file.entry).split(path.sep).join('/'));const actual=fs.readFileSync(file.entry,'utf8');if(actual!==fixtureSource(file.id))throw new Error('Synthetic fixture bytes changed; cannot authorize arbitrary files');}
 for(const directory of ['cell_directory','trace_directory','barrier_directory'])safeResolve(config.run_directory,path.relative(config.run_directory,config[directory]).split(path.sep).join('/'));
 return config;
}
export function readLaunchConfig(){const file=process.env.M07_COMPARISON_OBSERVER_CONFIG;if(!file)throw new Error('Missing fixed synthetic launch config');return validateLaunchConfig(readJSON(file));}
export function verifyFixtureInventory(files){return files.map(file=>({entry:file.entry,...hashFile(file.entry)}));}
