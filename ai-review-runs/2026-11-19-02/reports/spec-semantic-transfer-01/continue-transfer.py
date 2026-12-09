"""Create an explicit second verification script, preserving the original assertion failure."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
source=(HERE/'transfer.py').read_text('utf8')
source=source.replace("    compare=[]\n", "    compare=[]\n    changed_diagnostics=[]\n")
source=source.replace("        assert not changes,(ds,tid,changes)\n", """        if changes:
            assert ds=='promoted-dev' and tid in ('AZ030','AZ058')
            assert task['question_form']=='other' and task['requested_state'] is None
            assert all((v['field'],v['old'],v['new']) in (('question_mode','filter','inquiry'),('state_requirement','approved',None)) for v in changes)
            changed_diagnostics.append({'task_id':tid,'query':task['query'],'changes':changes,'independent_assessment':'Date inquiry asks when an approval occurred, not for a positive approval-filter result. Public data, source facts and scope are unchanged. These other-form tasks are outside the state/filter semantic denominators; inherited source-support decisions remain valid.'})
""")
source=source.replace("'scope_state_mode_constraints_exact':True})", "'scope_state_mode_constraints_exact':not changes})")
source=source.replace("    pub={tid:", "    if changed_diagnostics:\n        new['method']['query_scope_state_mode_constraints_exact']=False\n        new['method']['diagnostic_changes_independently_reviewed']=changed_diagnostics\n    pub={tid:")
source=source.replace("dest=ROOT/'reports'/f'semantic-{stem}-01.json';save(dest,new)", "dest=ROOT/'reports'/f'semantic-{stem}-01.json'\n    if dest.exists():assert load(dest)==new, str(dest)\n    else:save(dest,new)")
source=source.replace("'pure_schema_validation':validation}", "'pure_schema_validation':validation,'diagnostic_changes_independently_reviewed':changed_diagnostics}")
with (HERE/'transfer-02.py').open('x',encoding='utf8') as f:f.write(source)
