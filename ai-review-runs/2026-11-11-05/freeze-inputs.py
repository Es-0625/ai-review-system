from pathlib import Path
import importlib.util,json,shutil
ROOT=Path(__file__).resolve().parent;BASE=ROOT/'case-c'
spec=importlib.util.spec_from_file_location('exp',ROOT/'experiment.py');x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x)
assert not (ROOT/'frozen-input-ledger.json').exists()
x.check_preserved();assert x.read(ROOT/'s12-validation.json')['pass'];assert x.read(ROOT/'s12-validator-tests.json')['pass'];assert x.read(ROOT/'asset-validation.json')['pass']
c=x.read(BASE/'run-config.json');b=x.builder();payload={'phase':'plan','case_packet':c['packet'],**b.catalogs(c)}
for d in ['inputs','payloads','outputs','dispatch']:(BASE/d).mkdir(parents=True,exist_ok=True)
x.save(BASE/'payloads/01-plan.json',payload);x.write(BASE/'inputs/01-plan.md',b.input_text(c,'plan',payload))
x.write(BASE/'validate-run.mjs',"import {validateRun} from '../stage-validator.mjs';\nimport {fileURLToPath} from 'node:url';\nvalidateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');\n")
entry=x.dispatch('plan','plan','01-plan');x.save_manifest({'created_utc':x.now(),'prompt_revision':'0.9','output_schema_version':'0.6','case_id':'DOC-203','context_version':3,'planned_calls':8,'retry_limit':0,'experiments':[entry]})
prov=x.read(ROOT/'case-provenance.json')
checks={'code_12_unchanged':all(x.sha(ROOT/r['path'])==r['source_sha256'] for r in x.read(ROOT/'source-code-ledger.json')['files']),'preserved_numeric_evidence':prov['preserved_evidence_match'],'scope_inventory_and_roles_unchanged':all(prov[k] for k in ['artifact_inventory_unchanged','decision_scope_unchanged','role_instructions_unchanged']),'only_s12_existing_asset_modified':len(prov['changed_existing_asset_files'])==1,'no_prior_answers':set(payload)=={'phase','case_packet','target_catalog','criterion_catalog','role_catalog'},'empty_new_outputs':not list((BASE/'outputs').iterdir())}
assert all(checks.values()),checks;x.save(ROOT/'initial-preflight.json',{'pass':True,'checks':checks})
shutil.copyfile(ROOT/'implementation-plan.md',ROOT/'frozen-plan.md')
files=[p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ['implementation-plan.md','agent-execution-manifest.json']]
x.ledger('frozen-input-ledger.json',files,'Prepared C v3 S12 contract, authored files, static checks, unchanged 0.9 protocol and initial plan input. Freeze before any actual agent output.')
print(json.dumps({'frozen_files':len(files),'plan_input_bytes':(BASE/'inputs/01-plan.md').stat().st_size,'case_version':3,'pass':True},ensure_ascii=False))
