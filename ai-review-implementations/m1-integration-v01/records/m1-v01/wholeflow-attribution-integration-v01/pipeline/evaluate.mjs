import {runPairSchedule} from '../controller/runner.mjs';
import {saveWholeflowReport} from '../controller/report.mjs';
import {inspectFinalReport} from './final-report.mjs';
export {runPairSchedule,saveWholeflowReport,inspectFinalReport};
export {integrationSources} from '../source.mjs';
export async function evaluateStageProfile(args,{reportDirectory}){
 const evaluation=await runPairSchedule(args);
 const saved=await saveWholeflowReport({evaluationRef:evaluation.artifact,roots:args.roots,directory:reportDirectory});
 const validation=await inspectFinalReport({args,evaluation,saved});
 return {evaluation,saved,validation,actual_model_calls:evaluation.result.actual_model_calls,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,live_execution_authorized:false};
}
