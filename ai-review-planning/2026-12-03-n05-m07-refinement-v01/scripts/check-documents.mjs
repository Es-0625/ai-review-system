import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const root=path.resolve(import.meta.dirname,'..');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const issues=[],checks=[];
function check(id,ok,detail){checks.push({id,status:ok?'passed':'failed',detail});if(!ok)issues.push(id);}
const review=read('records/d11-review.json'),boundaries=read('records/boundary-cases.json'),index=read('records/source-index.json'),prep=read('records/preparation.json');
check('DOC01',review.rows.length===6&&new Set(review.rows.map(x=>x.slot_id)).size===6,'D11 three repetitions in both arms');
check('DOC02',review.rows.every(r=>r.user_final==='not_run')&&review.user_final==='not_run'&&!review.canonical_results_modified&&review.additional_evaluation_model_calls===0,'No invented user decision or extra evaluation');
let originalsMatch=true;
for(const row of review.rows){const o=JSON.parse(fs.readFileSync(row.raw_output.record_ref)),m=JSON.parse(fs.readFileSync(row.original_meaning.record_ref));originalsMatch&&=JSON.stringify(row.first_action)===JSON.stringify(o.review.next_actions.find(a=>a.order===1))&&JSON.stringify(row.original_m07)===JSON.stringify(m.verdicts.find(v=>v.check_id==='N05-M07'));}
check('DOC03',originalsMatch,'Excerpts and original M07 verdicts match immutable sources');
check('DOC04',boundaries.count===24&&boundaries.cases.length===24&&new Set(boundaries.cases.map(x=>x.id)).size===24&&boundaries.cases.every(x=>x.execution_status==='not_run'),'24 planned boundaries remain unexecuted');
check('DOC05',review.rows.length+boundaries.cases.length===30,'Six raw outputs plus 24 planned boundaries, not 30 passed tests');
let sourcesMatch=true;
for(const ref of index.subjects){const b=fs.readFileSync(ref.record_ref);sourcesMatch&&=b.length===ref.bytes&&hash(b)===ref.sha256;}
check('DOC06',sourcesMatch,'All directly indexed source hashes match');
const docs=fs.readdirSync(root).filter(f=>f.endsWith('.md'));let links=0;const broken=[],placeholders=[];
for(const f of docs){const content=fs.readFileSync(path.join(root,f),'utf8');if(/\b(?:TODO|TBD|undefined|NaN)\b/.test(content))placeholders.push(f);for(const m of content.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){const target=m[1].replace(/^<|>$/g,'').split('#')[0];if(!target||/^https?:/.test(target))continue;links++;const destination=path.resolve(root,target);if(!fs.existsSync(destination)&&!['records/document-check.json','bundle-manifest.json'].includes(target))broken.push({file:f,target});}}
check('DOC07',broken.length===0,'Markdown links resolve; only final check and manifest are created next');
check('DOC08',placeholders.length===0,'No unfinished placeholders');
check('DOC09',prep.implementation_performed===false&&prep.actual_evaluation_performed===false&&prep.new_user_owned_chats_created===0,'Scope remains review and design');
const before=read('records/preservation-before.json'),after=read('records/preservation-after.json');
check('DOC10',before.status==='passed'&&after.status==='passed'&&before.source_manifest_sha256===after.source_manifest_sha256&&before.unique_files_checked===43519&&after.unique_files_checked===43519,'Entire immediately preceding run manifest plus manifest/audit preserved');
const plan=fs.readFileSync(path.join(root,'m07-refinement-plan-v01.md'),'utf8');
check('DOC11',['MC01','MC02','MC03','MC04','MC05','MC06','MC07','MC08','M07-TARGET','M07-USEFULNESS','M07-SCOPE','N05-MEANING-0.2'].every(s=>plan.includes(s)),'Expected check IDs, subjudgments and version are documented');
check('DOC12',boundaries.cases.filter(c=>c.expected_validation==='passed'&&c.expected_m07==='violation').length===5&&boundaries.cases.some(c=>c.expected_validation==='passed'&&c.expected_m07==='undetermined')&&boundaries.cases.some(c=>c.expected_validation==='unavailable'),'Plan separates valid violations, valid uncertainty, and unavailable evidence');
const result={schema_version:'N05-M07-DOC-CHECK-0.1',checked_at:new Date().toISOString(),status:issues.length?'failed':'passed',scope:'Documentation and provenance integrity only; not product, validator, or model evaluation',checks,document_count:docs.length,document_links:links,source_refs:index.subjects.length,prior_run_files_preserved:after.unique_files_checked,existing_outputs:6,planned_boundary_rows:24,product_tests_run:0,actual_evaluation_model_calls:0,user_final:'not_run',broken_links:broken,placeholders,issues};
const destination=path.join(root,'records',issues.length?'document-check-failed-'+Date.now()+'.json':'document-check.json');
fs.writeFileSync(destination,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:result.status,checks:checks.length,issues,document_count:docs.length,links,prior_run_files_preserved:after.unique_files_checked}));
if(issues.length)process.exitCode=1;
