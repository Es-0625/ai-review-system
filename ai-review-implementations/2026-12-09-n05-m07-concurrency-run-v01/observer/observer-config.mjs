import {readJSON} from './io.mjs';
import {validateLaunchConfig} from './synthetic-fixtures.mjs';
import {validatePreparedConfig} from './prepared-invocations.mjs';
export function readObserverConfig(){const file=process.env.M07_COMPARISON_OBSERVER_CONFIG;if(!file)throw new Error('Observer config path is required');const config=readJSON(file);return config.kind==='prepared_comparison'?validatePreparedConfig(config,{configPath:file}):validateLaunchConfig(config);}
