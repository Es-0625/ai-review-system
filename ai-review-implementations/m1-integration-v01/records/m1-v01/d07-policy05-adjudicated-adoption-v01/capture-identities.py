import hashlib,json,pathlib
h=pathlib.Path(__file__).resolve().parent
w=h.parents[4]
m=json.loads((h/'dependency-manifest.json').read_text(encoding='utf-8'))
def get(k):return json.loads((w/m['roles'][k]['record_ref']).read_text(encoding='utf-8'))
v={'schema_version':'D07-ADJUDICATION-IDENTITIES-0.1','checker_side_only':True,
   'originals':[{k:r[k] for k in ['slot_id','first_action_id','source_refs','source_permission','approved_field_expectations','all_other_fields']} for r in get('historical')['rows']],
   'schedule':get('plan')['slots'],'frozen_files':get('freeze')['files'],
   'implementation_files':{k:get(k)['files'] for k in ['policy_manifest','driver_manifest']},
   'pinned_files':{k:get(k)['files'] for k in ['policy_pins','driver_pins']}}
b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
with (h/'identities.json').open('xb') as f:f.write(b)
print(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}))
