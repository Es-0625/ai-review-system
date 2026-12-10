import fs from 'node:fs';
import path from 'node:path';
import {hashFile, inventoryTree} from './vendor/io.mjs';
import {ROOT} from './md-config.mjs';

export function capturePins(files) {
  return files.map(file => {
    const relative = path.relative(ROOT, file).split(path.sep).join('/');
    try {
      if (!fs.lstatSync(file).isFile()) throw new Error('Expected regular file');
      return {path: relative, ...hashFile(file)};
    } catch (error) {
      return {path: relative, error: error.message};
    }
  });
}

export function fixedProtectionPaths(baseline) {
  const sourcePaths = baseline.inputs.flatMap(input => input.files.filter(file => file.path.startsWith('candidate/') ||
    file.path === 'diagnostic-trace.mjs').map(file => path.join(ROOT, input.relative_root, file.path)));
  const observer = inventoryTree(path.join(ROOT, 'observer'));
  if (observer.issues.length) throw new Error('Cannot identify complete protected observer tree');
  const observerPaths = observer.files.map(file => path.join(ROOT, 'observer', file.path));
  const metadata = [
    'inputs/00-M/common-boundary.mjs', 'inputs/00-D/common-boundary.mjs',
    'input-baseline.json', 'scope.json', 'plan/md-contract.json', 'plan/previous-four-file-plan.json',
    'plan/output-schema.json', 'plan/implementation-addendum-v02.md',
    'records/source-pins-v01.json', 'records/implementation-input-build-v01/result.json',
  ];
  const revision = 'records/implementation-input-build-v02/result.json';
  if (fs.existsSync(path.join(ROOT, revision))) metadata.push(revision);
  return [...sourcePaths, ...observerPaths, ...metadata.map(file => path.join(ROOT, file))];
}

export function fixtureProtectionPaths(directory) {
  const root = path.join(directory, 'fixtures');
  const snapshot = inventoryTree(root);
  if (snapshot.issues.length) throw new Error('Cannot identify complete protected fixture tree');
  return snapshot.files.map(file => path.join(root, file.path));
}
