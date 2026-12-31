"""Bounded fresh preservation checks and text diffs; no recursive historical repacking."""
from pathlib import Path
import hashlib,json,difflib
W=Path(r'<WORKSPACE>');N=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-meaning-boundary-v01';C=W/'ai-review-runs/m1-completion-v01/m1-completion-continuation-v42';P=C.parent/'m1-completion-continuation-v41'
def pin(p):
 raw=p.read_bytes();return dict(record_ref=str(p.resolve()),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
def doc(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def exact(ref):assert pin(Path(ref['record_ref']))=={k:ref[k] for k in ['record_ref','sha256','bytes']},ref['record_ref']
before=doc(C/'TASK07-before-v01/before.json');freeze=doc(C/'TASK07-FREEZE-v06.json');prior=doc(P/'TASK06-PINS-v04.json')
for ref in freeze['source_bindings']:exact(ref)
for ref in [*before['external_pins'],*before['protected4'],before['C40_helper'],before['prior_pins'],before['prior_closure'],before['prior_stop'],prior['preservation']]:exact(ref)
for ref in before['sources']:
 actual=pin(Path(ref['snapshot']['record_ref']));assert actual['sha256']==ref['sha256'] and actual['bytes']==ref['bytes'];exact(ref['snapshot'])
originals=[]
for group in before['prior_original_manifests']:
 exact(group['index'])
 for ref in doc(Path(group['index']['record_ref'])):
  exact(ref)
  if 'snapshot' in ref:
   snapshot=ref['snapshot'];snapshot=Path(snapshot['record_ref'] if isinstance(snapshot,dict) else snapshot);actual=pin(snapshot);assert actual['sha256']==ref['sha256'] and actual['bytes']==ref['bytes']
  originals.append({k:ref[k] for k in ['record_ref','sha256','bytes']})
historical=doc(P/'TASK05-before-v01/before.json');groups={}
for key in ['dependencies','documents','prior_test_evidence','original_sources','protected_task1','task03_originals','extra_originals']:
 for ref in historical[key]:exact(ref)
 groups[key]=len(historical[key])
old={row['path']:row for row in before['sources']};new={row['path']:row for row in freeze['owned_source_snapshot']};out=C/'TASK07-diffs-v04';out.mkdir();changes=[]
for number,relative in enumerate(sorted(set(old)|set(new))):
 a=old.get(relative);b=new.get(relative)
 if a and b and (a['sha256'],a['bytes'])==(b['sha256'],b['bytes']):continue
 source=Path(a['snapshot']['record_ref']).read_text(encoding='utf-8').splitlines(keepends=True) if a else []
 target=Path(b['record_ref']).read_text(encoding='utf-8').splitlines(keepends=True) if b else []
 diff=out/f'{number:03d}.diff'
 with diff.open('x',encoding='utf-8',newline='\n') as f:f.writelines(difflib.unified_diff(source,target,fromfile='Task6/'+relative,tofile='Task7/'+relative))
 changes.append(dict(path=relative,status='modified' if a and b else 'added' if b else 'deleted',before={k:a[k] for k in ['record_ref','sha256','bytes']} if a else None,after={k:b[k] for k in ['record_ref','sha256','bytes']} if b else None,diff=pin(diff)))
assert not any(row['status']=='deleted' for row in changes)
save(C/'TASK07-DIFFS-v04.json',dict(changes=changes,protected4_unchanged=True,C40_helper_unchanged=True,source_inventory_counts_are_not_test_counts=True))
value=dict(schema_version='M1-TASK07-PRESERVATION-0.1',status='passed_bounded_fresh_preservation',before=pin(C/'TASK07-before-v01/before.json'),prior_pins=before['prior_pins'],prior_closure=before['prior_closure'],prior_stop=before['prior_stop'],prior_preservation=prior['preservation'],owned_before_snapshots_verified=len(before['sources']),final_owned_sources_verified=len(new),final_source_bindings_verified=len(freeze['source_bindings']),prior_external_pins_verified=len(before['external_pins']),protected4=before['protected4'],C40_helper=before['C40_helper'],original_snapshot_indices=before['prior_original_manifests'],direct_originals_verified=len(originals),prior_preserved_group_counts=groups,group_counts_may_overlap=True,historical_fixture_trees_recursively_repacked=False,prior_failure_trees_preserved_by_unchanged_prior_manifests=True,prior_failure_tree_files_freshly_rehashed=False,source_changes=pin(C/'TASK07-DIFFS-v04.json'),source_change_count=len(changes),added_files=sum(row['status']=='added' for row in changes),deleted_files=0,actual_execution_authority=False)
save(C/'TASK07-PRESERVATION-v04.json',value);print(json.dumps(dict(preservation=pin(C/'TASK07-PRESERVATION-v04.json'),diffs=pin(C/'TASK07-DIFFS-v04.json'),changes=len(changes),added=value['added_files'],prior_groups=groups)))
