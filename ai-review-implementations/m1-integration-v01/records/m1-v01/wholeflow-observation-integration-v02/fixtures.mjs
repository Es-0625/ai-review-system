import {appendFileSync} from 'node:fs';
import {prepared as oldPrepared} from '../wholeflow-observation-quality-v04/tests/controller-fixture.mjs';
import {wiringRef} from '../wholeflow-observation-wiring-v02/bindings.mjs';
export function prepared(config={}){
 const p=oldPrepared(config);p.plan.wiring=wiringRef;p.plan.wiring_mode='authored_local_no_live_authority';
 p.args.planRef=p.store.append('wired-plan',p.plan);
 p.args.permissionRef=p.store.append('wired-permission',{...p.read(p.args.permissionRef),wiring:wiringRef});p.args.wiringRef=wiringRef;
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef});p.saveControl();
 p.policy.plan=p.args.planRef;p.policy.permission=p.args.permissionRef;p.args.policyRef=p.store.append('wired-policy',p.policy);
 const factory=p.args.localRunnerFactory;
 p.wires=[];p.args.localRunnerFactory=async ctx=>{const run=await factory(ctx);return async wire=>{
  p.wires.push({context:ctx,instructions:wire.instructions,inputBytes:Buffer.from(wire.inputBytes)});
  if(process.env.M1_WIRING_JOURNAL)appendFileSync(process.env.M1_WIRING_JOURNAL,JSON.stringify({fixture:p.f.dir,slot:ctx.slot,role:ctx.role,actual_model_calls:0,local_runner_invocations:1,origin:'explicit authored simulation through original conversations/providers/factory'})+'\n');
  await config.beforeLocal?.({p,ctx,wire});const response=await run(wire);await config.afterLocal?.({p,ctx,wire,response});
  return {...response,transport:{...response.transport,spawn_count:0,turn_start_acknowledged_count:1}};
 };};return p;
}
