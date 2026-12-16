import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';

// Version-bound instruction material; fail before generation if either source is absent or changed.
function readBound(relativePath,expectedHash){
 const bytes=readFileSync(new URL(relativePath,import.meta.url));
 assert.equal(createHash('sha256').update(bytes).digest('hex'),expectedHash,'Baseline instruction SHA-256 mismatch: '+relativePath);
 return new TextDecoder('utf-8',{fatal:true}).decode(bytes);
}
export const instructions=readBound('../wholeflow-baseline-proposal-v02/baseline-prompt.txt','b88c976b2f3c1b905250a584dc0f2b6dca3b27ba2c03e8b27f0920acb07cf024')+'\n\n'
 +readBound('./baseline-contract.txt','4be12337edab569a79fd4e44d87ce523d556ac31a7daaa226f0ff664f48acbe8');
