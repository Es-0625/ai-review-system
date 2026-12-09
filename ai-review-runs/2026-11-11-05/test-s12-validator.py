from pathlib import Path
import copy,importlib.util,json
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('s12_validator',ROOT/'verify-s12.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
original=v.load(ROOT);results=[]
def trial(name,edit=None,expected=True,source=None):
    packet,bundle,contract,runtime,seq=copy.deepcopy(source or original)
    if edit:edit(packet,bundle,contract,runtime,seq)
    if seq is not None:
        bundle['s12_sequence']=seq
        e={x['id']:x for x in packet['evidence']};e['E7']['records']=contract;e['E9']['records']=runtime;e['E8']['records']['bundle']=bundle
    result=v.validate(packet,bundle,contract,runtime,seq)
    results.append({'name':name,'expected_pass':expected,'observed_pass':result['pass'],'matched':result['pass']==expected,'errors':result['errors']})
trial('normal_new_s12')
trial('old_s12_missing_contract',expected=False,source=v.load(ROOT.parent/'2026-11-11-04'))
trial('wrong_edit_expected_version',lambda p,b,c,r,s:s['steps'][3]['request']['args'].update(expected_version=2),False)
trial('unprovided_version_2_replay',lambda p,b,c,r,s:s['provider_calls_expected'].append({'doc_id':'D001','version':2}),False)
trial('edit_before_ready',lambda p,b,c,r,s:s['steps'].__setitem__(slice(2,4),list(reversed(s['steps'][2:4]))),False)
trial('missing_first_success_control',lambda p,b,c,r,s:s['steps'][2]['expected'].update(completion_outcome='ignored'),False)
trial('stale_result_fails_current_document',lambda p,b,c,r,s:c['s12_completion_contract']['stale_policy'].update(mark_current_document_failed=True),False)
trial('harness_uses_mock_instead_of_handler',lambda p,b,c,r,s:r['s12_test_harness'].update(target='test_mock.always_ignore'),False)
trial('new_public_reprocess_op',lambda p,b,c,r,s:c['request_schema'].update(op=c['request_schema']['op']+'|edit_then_reprocess'),False)
trial('new_sequence_claimed_executed',lambda p,b,c,r,s:s.update(execution_status='executed'),False)
trial('stale_result_overwrites_edit',lambda p,b,c,r,s:s['steps'][4]['expected'].update(outcome='applied'),False)
trial('wrong_captured_owner',lambda p,b,c,r,s:s['captured_envelope_template'].update(owner_id='P02'),False)
result={'pass':all(x['matched'] for x in results),'tests':results,'scope':'Static validator positive and deliberate malformed fixture cases, not production service tests. Old and mutated data are in memory only.'}
dest=ROOT/'s12-validator-tests.json';assert not dest.exists()
dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'pass':result['pass'],'cases':len(results),'mismatches':[x for x in results if not x['matched']]},ensure_ascii=False));raise SystemExit(0 if result['pass'] else 1)
