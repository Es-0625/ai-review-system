import {currentInputs,read} from './preparation.mjs';
export function integrationSources(){const i=currentInputs();return {sourceRef:i.sourceManifestRef,profileRef:i.profileRef,files:read(i.sourceManifestRef).files};}
