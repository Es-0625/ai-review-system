import {pathToFileURL} from 'node:url';
import {buildInputs, inspectInputs} from './build-inputs.mjs';

export function parseCommand(args) {
  if (args.length !== 1 || !['inspect', 'build', 'local-authored-check'].includes(args[0])) {
    throw new Error('Usage: node observer/cli.mjs inspect | build | local-authored-check (local preparation only)');
  }
  return args[0];
}

async function main() {
  const command = parseCommand(process.argv.slice(2));
  const value = command === 'inspect' ? inspectInputs()
    : command === 'build' ? buildInputs()
      : await (await import('./local-harness.mjs')).runAuthoredChecks();
  console.log(JSON.stringify(value, null, 2));
  if (!value.complete) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    await main();
  } catch (error) {
    console.error(error.stack);
    process.exitCode = 1;
  }
}
