// Guards only this execution layer's output subtree. Existing descendant aliases
// are rejected before component handoff; adversarial OS path replacement is out of scope.
import {existsSync,readdirSync,mkdirSync,writeFileSync,unlinkSync} from 'node:fs';
import {join} from 'node:path';
import {ArtifactStore as BaseArtifactStore} from '../src/artifacts.mjs';
import {runDirectory} from './plan.mjs';
export function guardOutputTree(value){
 const directory=runDirectory(value),pending=[directory];
 while(pending.length){const current=pending.pop();runDirectory(current);if(!existsSync(current))continue;for(const entry of readdirSync(current,{withFileTypes:true})){const target=join(current,entry.name);runDirectory(target);if(entry.isDirectory())pending.push(target);}}
 return directory;
}
export class ArtifactStore extends BaseArtifactStore{
 constructor(directory){super(guardOutputTree(directory));}
 writeBytes(...args){runDirectory(this.directory);return super.writeBytes(...args);}
}
export function writeOutput(file,bytes,options={flag:'wx'}){return writeFileSync(runDirectory(file),bytes,options);}
export function mkdirOutput(directory){return mkdirSync(runDirectory(directory),{recursive:true});}
export function unlinkOutput(file){return unlinkSync(runDirectory(file));}
