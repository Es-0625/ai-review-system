import {commonInstructions} from '../../d07-meaning-policy-v05/index.mjs';
import {STAGE_POLICY,renderStageRules} from '../../wholeflow-f01-stage-contract-v01/stage-policy.mjs';
export const stageInstructions=`[N05-F01-STAGE-0.1]
입력은 F01 규약 ${STAGE_POLICY.contract_version}과 단계 정책 ${STAGE_POLICY.policy_id}에 결합된다.
${renderStageRules()}
N05는 accepted_request와 verification_tasks[].original의 단계·근거·영향·선행 관계를 그대로 해석한다. later_review는 해결됨이나 비차단을 뜻하지 않는다. 단계 구분으로 C03 충족이나 사용자 승인을 발명하지 않는다.
보고서의 inherited 과제는 inherited_task_id로 원과제 전체에 연결한다. 원과제 단계는 실행 계층이 표시하며 모델이 새 필드를 만들어 덮어쓰지 않는다. 단계의 의미를 잘못 읽으면 관련 공통 의미 기준의 위반/미확정으로 남긴다. 기존 M07 정책과 R3-B 미확정 및 한정 확인 범위는 바꾸지 않는다.
[N05-F01-STAGE-0.1 END]`;
export const meaningInstructions=commonInstructions+'\n\n'+stageInstructions;
