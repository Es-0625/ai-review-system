import {resolve} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {observationScope} from '../acceptance-observer-v01/contract.mjs';
import {definitions,prefixArguments,artifactPath} from './definitions.mjs';

// This guard is only used by the derived, test-owned local adapter.
export function requireLocalFixtureScope(options){
 const scope=observationScope(),id=scope?.input?.p2_case?.case_id,d=definitions.find(d=>d.id===id);
 if(!scope||scope.input.execution_context.scope!=='diagnostic'||!['R03','R04'].includes(id)
   ||options.executable!==process.execPath||!same(options.prefixArgs,prefixArguments(scope.root,d))
   ||resolve(options.workingDirectory)!==scope.root||resolve(options.artifactDirectory)!==resolve(scope.root,artifactPath(id))
   ||!Buffer.isBuffer(options.inputBytes)||options.inputBytes.toString()!=='{"synthetic":"P2-local-only"}'
   ||options.instructions!=='Authored local P2 protocol fixture'||!options.auxiliaryObservation
   ||options.verifyEnvironment===true||options.probeOnly===true||Object.keys(options.provider??{}).length)
  throw Object.assign(new Error('P2_LOCAL_FIXTURE_SCOPE_REQUIRED'),{code:'P2_LOCAL_FIXTURE_SCOPE_REQUIRED'});
}
