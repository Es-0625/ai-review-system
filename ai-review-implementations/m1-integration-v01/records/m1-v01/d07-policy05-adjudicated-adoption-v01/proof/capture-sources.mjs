import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const home=path.resolve(import.meta.dirname,'..');
const names=['adjudication.mjs','adoption.mjs','cli.mjs','dependency-manifest.json','evidence.mjs','identities.json'];
const files=names.map(name=>{const b=fs.readFileSync(path.join(home,name));return {path:name,sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};});
fs.writeFileSync(path.join(home,'source-manifest.json'),JSON.stringify({schema_version:'D07-ADJUDICATION-SOURCE-MANIFEST-0.1',files},null,2)+'\n');
console.log(JSON.stringify({files:files.length}));
