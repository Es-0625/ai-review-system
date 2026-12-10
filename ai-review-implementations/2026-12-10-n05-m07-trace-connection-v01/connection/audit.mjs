import {calculateMdEvidence} from '../observer/md-audit.mjs';
import {readContract} from '../observer/md-config.mjs';
import {lifecycleFiles, readBoundCapture} from './evidence.mjs';

export function auditConnection(config, token) {
  const {raw, capture, clockAudit} = readBoundCapture(config, token);
  return calculateMdEvidence(raw, {capture, clockAudit, contract: readContract().contract,
    origin: config.kind, lifecycleFiles: [...lifecycleFiles, 'runner-accepted.json']});
}
