import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
import {randomUUID} from 'node:crypto';
import {fixture,clone} from '../test/fixtures.mjs';
import {ArtifactStore} from '../src/artifacts.mjs';
import {runLocalReview} from '../src/workflow.mjs';
const root=fileURLToPath(new URL('../../',import.meta.url));
const scenario=process.argv[2]??'normal';
const expected={normal:'completed',hold:'completed',failed:'failed',unavailable:'on_hold',cancelled:'cancelled'};
if(!(scenario in expected))throw new Error('Use normal | hold | failed | unavailable | cancelled');
const f=await fixture({tag:'demo-'+scenario});
const args={manifest:f.manifest,roots:f.roots,runDirectory:join(f.root,'n05'),controlProvider:async()=>clone(f.current_control),transport:f.transport};
if(scenario==='failed')f.manifest.f01_artifacts.output.sha256='0'.repeat(64);
if(scenario==='unavailable')args.validator=null;
if(scenario==='cancelled')args.transport={kind:'local_replay',async invoke(input){const response=await f.transport.invoke(input);f.current_control.control='cancel';return response;}};
if(scenario==='hold'){
 f.expected.review.proposed_disposition.value='hold';f.expected.review.proposed_disposition.signals.no_permitted_next_validation=true;
 f.expected.review.proposed_disposition.reason='가상 로컬 제어 예: 허용된 다음 검증을 정할 조건 확인이 필요하다.';
 f.expected.review.next_actions[0].kind='clarify_condition';
 // This is a format/control demonstration, not a claim that hold is semantically correct for the source.
}
const run=await runLocalReview(args);
const summary={schema_version:'N05-LOCAL-DEMO-0.1',scenario,kind:'synthetic_local_replay',actual_model_calls:0,replay_invocations:run.replay_invocations,expected_execution:expected[scenario],observed_execution:run.result?.execution_status??null,result:run.artifact,candidate_report:run.candidate_report,notice:run.notice_artifact,source_fixture:f.root,meaning_judgment:'not_evaluated',success:run.result?.execution_status===expected[scenario]&&run.artifact!==null};
const store=new ArtifactStore(join(root,'records','demos',scenario+'-'+randomUUID()));
const ref=store.append('demo-result',summary);
console.log(JSON.stringify({record:ref,...summary},null,2));
process.exitCode=summary.success?0:1;
