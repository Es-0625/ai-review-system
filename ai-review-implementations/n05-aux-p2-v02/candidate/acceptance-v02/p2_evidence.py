"""Pure environment evidence plus read-only process image identity helpers."""
import hashlib,json,os
from pathlib import Path

def key_snapshot(environment):
    keys=sorted(k.upper() for k in environment)
    if len(set(keys))!=len(keys):raise ValueError('P2_ENV_DUPLICATE_KEY')
    return {'keys':keys,'key_names_sha256':hashlib.sha256(json.dumps(keys,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'values_recorded':False}

def build_root_environment(environment,removals,overrides):
    key_snapshot(environment)
    removed={k.upper() for k in removals}|{k.upper() for k in overrides}
    result={k:v for k,v in environment.items() if k.upper() not in removed}
    result.update(overrides)
    key_snapshot(result)
    return result

def inspect_environment(stage,environment,contract,identity):
    actual=key_snapshot(environment);expected=contract.get('stages',{}).get(stage,{})
    valid=contract.get('schema_version')=='N05-P2-ENVIRONMENT-0.2' and actual==expected
    return {'schema_version':'N05-P2-ENVIRONMENT-TRACE-0.2',**identity,'stage':stage,'status':'passed' if valid else 'failed',
        'code':None if valid else 'P2_ENVIRONMENT_BINDING','expected_key_names_sha256':expected.get('key_names_sha256'),
        'actual':actual,'added_keys':[k for k in actual['keys'] if k not in expected.get('keys',[])],
        'removed_keys':[k for k in expected.get('keys',[]) if k not in actual['keys']],'values_recorded':False}

def record_environment(cfg,stage,environment):
    identity={'run_id':cfg['run_id'],'shard_id':cfg['shard_id'],'plan_sha256':cfg['p2_environment_plan_sha256']}
    trace=inspect_environment(stage,environment,cfg['p2_environment_contract'],identity)
    with (Path(cfg['directory'])/('environment-'+stage+'.json')).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(trace,f,ensure_ascii=False,indent=2);f.write('\n')
    if trace['status']!='passed':
        error=RuntimeError('P2_ENVIRONMENT_BINDING:'+stage);error.code='P2_ENVIRONMENT_BINDING';raise error
    return trace

def image_identity(path):
    try:
        p=Path(path);canonical=p.resolve(strict=True)
        if p.is_symlink() or os.path.normcase(os.path.abspath(p))!=os.path.normcase(str(canonical)):
            raise ValueError('image alias')
        return {'status':'verified','source':'process_handle_and_file_sha256','canonical_path':str(canonical),
                'sha256':hashlib.sha256(canonical.read_bytes()).hexdigest()}
    except (OSError,ValueError,TypeError):
        return {'status':'unavailable','source':'process_handle_and_file_sha256','canonical_path':None,'sha256':None}
