import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {runtimeDependencyPaths} from './dependency-bindings.mjs';
import {HOME, VERSION, descriptor, LIMITS} from './core.mjs';
const files = runtimeDependencyPaths().map(descriptor);
writeFileSync(join(HOME, 'source-pins.json'), JSON.stringify({schema_version: VERSION,
  inventory_basis: 'recursive_static_imports_literal_URLs_explicit_material_approval_proof_reads',
  broad_previous_run_sweep: false, files, ...LIMITS}, null, 2) + '\n', {flag: 'wx'});
console.log(JSON.stringify({files: files.length, actual_new_model_calls: 0}));
