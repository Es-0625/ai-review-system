import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {inspectAuthority} from './authority.mjs';
import {preflightActual} from './preflight.mjs';
import {runActual} from './run.mjs';
import {errorRecord} from './sequence.mjs';

export function parseCommand(args) {
  if (args.length !== 1 || !['inspect', 'preflight', 'run'].includes(args[0])) {
    throw new Error('Usage: node connection/cli.mjs <inspect|preflight|run>');
  }
  return args[0];
}

async function main() {
  switch (parseCommand(process.argv.slice(2))) {
    case 'inspect': return inspectAuthority();
    case 'preflight': return preflightActual();
    case 'run': return runActual();
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try {
    const result = await main();
    process.stdout.write(JSON.stringify(result, null, 2) + '\n');
    if (result.complete === false || result.status === 'blocked') process.exitCode = 1;
  } catch (error) {
    process.stderr.write(JSON.stringify(errorRecord(error), null, 2) + '\n');
    process.exitCode = 1;
  }
}
