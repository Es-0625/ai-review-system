import {validateRun} from '../../stage-validator.mjs';
import {fileURLToPath} from 'node:url';
validateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');
