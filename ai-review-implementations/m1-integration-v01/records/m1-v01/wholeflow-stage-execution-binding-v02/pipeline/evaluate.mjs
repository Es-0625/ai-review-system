import {runPairSchedule} from '../controller/runner.mjs';
import {saveWholeflowReport} from '../controller/report.mjs';
import {inspectFinalReport} from './final-report.mjs';
// Importing this module has no execution side effect. Existing mode, permission,
// source, environment and current-control checks remain owned by the controller.
export async function evaluateStageProfile(args,{reportDirectory}){
 const evaluation=await runPairSchedule(args);
 const saved=await saveWholeflowReport({evaluationRef:evaluation.artifact,roots:args.roots,directory:reportDirectory});
 const validation=inspectFinalReport({args,evaluation,saved});
 return {evaluation,saved,validation,actual_model_calls:evaluation.result.actual_model_calls,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
}
