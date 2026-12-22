import assert from 'node:assert/strict';
import {activatePrepared} from '../activation.mjs';
const cli=process.argv.slice(2);assert.equal(cli.length,4,'Requires --execution-authorization <future-grant> --meaning-adoption <adoption>');
assert.equal(cli[0],'--execution-authorization');assert.equal(cli[2],'--meaning-adoption');
console.log(JSON.stringify(await activatePrepared({authorizationPath:cli[1],meaningAdoptionPath:cli[3]})));
