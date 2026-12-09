"""Validate supplied S12 contract/fixture links. Does not run a service."""
from pathlib import Path
import argparse,hashlib,json
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(packet,bundle,spec,runtime,sequence,root=None):
    checks={};details={}
    def check(name,value):checks[name]=bool(value)
    evidence={x['id']:x['records'] for x in packet['evidence']}
    contract=spec.get('s12_completion_contract')
    check('s12_explicit_contract_present',isinstance(contract,dict))
    check('s12_sequence_present',isinstance(sequence,dict))
    check('runtime_harness_present',isinstance(runtime.get('s12_test_harness'),dict))
    if not all(checks.values()):return {'pass':False,'checks':checks,'errors':[k for k,v in checks.items() if not v],'scope':'Static S12 contract and authored fixture linkage; no service execution.'}
    try:
        steps=sequence['steps'];ids=[x['step_id'] for x in steps];byid={x['step_id']:x for x in steps}
        check('e7_and_spec_identical',evidence['E7']==spec)
        check('e9_and_runtime_identical',evidence['E9']==runtime)
        check('e8_and_bundle_identical',evidence['E8']['bundle']==bundle)
        check('sequence_embedded_identically',bundle.get('s12_sequence')==sequence)
        check('contract_runtime_sequence_links',contract['sequence_ref']==runtime['s12_test_harness']['sequence_ref']=='assets/s12-sequence.json')
        check('ordered_unique_steps',ids==['arm_capture','ingest','process','edit','redeliver_1','redeliver_2','get','search','audit'])
        check('public_ops_unchanged',spec['request_schema']['op']=='ingest|get|list|process|search|edit|undo|delete|undelete|backup|restore|tick|revoke')
        requests=[x['request'] for x in steps if x['kind']=='request'];allowed=spec['request_schema']['op'].split('|')
        check('requests_fully_specified',all(set(x)=={'request_id','token','op','args'} and x['op'] in allowed and runtime['token_map'].get(x['token'])=='P01' for x in requests) and len({x['request_id'] for x in requests})==len(requests))
        check('single_initial_process',sum(x['op']=='process' for x in requests)==1 and byid['process']['request']['args']=={'doc_id':'D001','expected_version':1})
        check('legal_initial_states',byid['ingest']['expected']['state']=='received' and byid['ingest']['expected']['version']==1 and byid['process']['expected']['state']=='ready' and byid['process']['expected']['version']==1)
        check('capture_is_passthrough_positive_control',byid['arm_capture']['hook']=='capture_next_completion' and byid['process']['expected']['completion_outcome']=='applied' and contract['capture_policy']=='copy_envelope_and_allow_original_commit')
        check('edit_at_ready_v1_to_v2',byid['edit']['request']['args']['expected_version']==1 and byid['edit']['expected']['version']==2 and byid['edit']['expected']['state']=='ready')
        fields=sequence['user_edit'];check('all_confirmed_fields_explicit',set(fields)=={'title','category','tags'} and set(byid['edit']['expected']['user_confirmed_fields'])==set(fields) and all(byid['edit']['request']['args'][k]==v for k,v in fields.items()))
        check('replay_key_exists_once',sum(x['doc_id']=='D001' and x['version']==1 for x in bundle['metadata'])==1)
        check('no_new_provider_key',sequence['provider_calls_expected']==[{'doc_id':'D001','version':1}] and contract['redelivery_provider_calls']==0)
        row=next(x for x in bundle['metadata'] if x['doc_id']=='D001' and x['version']==1)
        check('recorded_response_matches_initial_key',sequence['captured_envelope_template']['metadata']==row['recorded_ai_response'] and sequence['captured_envelope_template']['document_version']==1 and sequence['captured_envelope_template']['provider_key']=={'doc_id':'D001','version':1})
        check('captured_job_identity_explicit',sequence['captured_envelope_template']['job_id']=='$initial_process.job_id' and sequence['captured_envelope_template']['owner_id']=='P01' and sequence['captured_envelope_template']['doc_id']=='D001')
        check('redelivery_uses_same_completion_handler',runtime['s12_test_harness']['target']=='doc_service.jobs.complete_job' and contract['completion_handler']==runtime['s12_test_harness']['target'] and runtime['s12_test_harness']['adapter_is_test_only'] is True)
        check('stale_before_duplicate_guard',contract['guard_order']==['authorize_and_check_active','reject_stale_version','ignore_already_applied_job','commit_matching_processing_job'])
        unchanged=['document','metadata','version','original_blob','history','index','job_record']
        check('stale_result_preserves_all_state',contract['stale_policy']['outcome']=='stale_ignored' and contract['stale_policy']['unchanged']==unchanged and contract['stale_policy']['mark_current_document_failed'] is False)
        check('two_identical_post_edit_redeliveries',all(byid[k]['kind']=='hook' and byid[k]['hook']=='redeliver_completion' and byid[k]['envelope_ref']=='initial_completion' and byid[k]['expected']=={'outcome':'stale_ignored','state_equals':'after_edit','provider_calls_added':0} for k in ['redeliver_1','redeliver_2']))
        check('final_read_and_index_match_edit',byid['get']['expected']['metadata']==fields and byid['get']['expected']['version']==2 and byid['search']['request']['args']['query']==fields['tags'][0] and byid['search']['expected']['top1_document_id']=='D001' and byid['audit']['expected']['state_equals']=='after_edit')
        check('authored_not_executed',sequence['execution_status']=='not_executed' and sequence['synthetic'] is True and 'new_sequence_not_executed' in sequence['provenance'])
        s12=next(x for x in bundle['access_recovery_scenarios'] if x['id']=='S12');e5=next(x for x in evidence['E5']['tests'] if x['id']=='S12')
        check('s12_observation_provenance',s12['input']=={'actor':'P01','kind':'test_harness_sequence','sequence_ref':'assets/s12-sequence.json'} and s12['observed']==e5['observed']=='사용자 확정값 보존' and s12['new_sequence_executed'] is False and e5['new_sequence_executed'] is False)
        check('no_public_hook_or_ready_process',runtime['s12_test_harness']['public_cli_operation_added'] is False and all(x.get('request',{}).get('op') not in ['edit_then_reprocess','redeliver_completion'] for x in steps))
        if root is not None:
            check('sequence_file_matches',read(root/'assets/s12-sequence.json')==sequence)
            check('other_materialized_json_matches',read(root/'assets/access_recovery_scenarios.json')==bundle['access_recovery_scenarios'] and read(root/'assets/metadata.json')==bundle['metadata'])
            m=read(root/'assets/manifest.json');check('manifest_hashes_valid',all(sha(root/x['path'])==x['sha256'] and (root/x['path']).stat().st_size==x['bytes'] for x in m['files']))
            check('d001_immutable_original_hash',sha(root/'assets/pdf/D001.pdf')==sequence['original_sha256'])
        details={'provider_key':sequence['provider_calls_expected'],'step_ids':ids,'static_only':True}
    except (KeyError,TypeError,ValueError,StopIteration) as error:
        check('required_shape',False);details['exception']=str(error)
    return {'pass':all(checks.values()),'checks':checks,'errors':[k for k,v in checks.items() if not v],'details':details,'scope':'Static S12 contract/fixture linkage and explicit declared sequence. No service, race, security or live inference executed.'}
def load(base):
    packet=read(base/'case-c/case-packet.json');spec=read(base/'implementation-spec.json');runtime=read(base/'runtime-contract.json');bundle=read(base/'asset-bundle.json')
    seq=read(base/'assets/s12-sequence.json') if (base/'assets/s12-sequence.json').exists() else None
    return packet,bundle,spec,runtime,seq
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--base',type=Path,default=ROOT);ap.add_argument('--output',type=Path,default=ROOT/'s12-validation.json');args=ap.parse_args()
    result=validate(*load(args.base),root=args.base)
    assert not args.output.exists(),'Preserve first check record'
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'pass':result['pass'],'checks':len(result['checks']),'errors':result['errors']},ensure_ascii=False))
    raise SystemExit(0 if result['pass'] else 1)
