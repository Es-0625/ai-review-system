import fs from 'node:fs';
import path from 'node:path';
import {validateRun} from './stage-validator.mjs';
import {createValidationEnvelope} from './handoff-validation.mjs';
try {
 const base=path.resolve(process.argv[2]);
 const audit=validateRun(base,'reviews');
 const envelope=createValidationEnvelope(base,audit);
 const dest=path.join(base,'review-validation.json'),text=JSON.stringify(envelope,null,2)+'\n';
 if(fs.existsSync(dest)&&fs.readFileSync(dest,'utf8')!==text)throw new Error('Refuse to overwrite a different review validation report.');
 fs.writeFileSync(dest,text);
 console.log(JSON.stringify({validation_report:dest,status:envelope.report.status,report_sha256:envelope.report_sha256}));
} catch(error) {console.error(error.message);process.exitCode=2;}
