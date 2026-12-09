from pathlib import Path
import json,hashlib,subprocess,importlib.util,datetime
root=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location("builder",root/"build-run.py");b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
results=[];all_outputs=[];input_checks=[];selection_count=0;time_count=0;optional_time_count=0
for n in range(1,4):
 for case in ("a","b"):
  base=root/f"round-{n}"/f"case-{case}";config=read(base/"run-config.json")
  proc=subprocess.run(["node",str(base/"validate-run.mjs"),"all"],capture_output=True,text=True,encoding="utf-8")
  if proc.returncode not in (0,1):raise RuntimeError(proc.stderr)
  validation=read(base/"validation-all.json")
  plan=read(base/"outputs/01-plan.json");reviews=[read(base/f"outputs/02-C{i}.json") for i in range(1,7)];summary=read(base/"outputs/03-synthesize.json")
  for phase,name,role in [("plan","01-plan",None)]+[("review","02-"+r["criterion_id"],r) for r in config["roles"]]+[("synthesize","03-synthesize",None)]:
   payload=read(base/"payloads"/(name+".json"))
   match=(base/"inputs"/(name+".md")).read_text(encoding="utf-8")==b.input_text(config,phase,payload,role)
   input_checks.append({"input":(base/"inputs"/(name+".md")).relative_to(root).as_posix(),"matches_frozen_builder_and_contract":match})
   output=base/"outputs"/(name+".json");all_outputs.append({"path":output.relative_to(root).as_posix(),"sha256":sha(output),"phase":phase})
  selection_count+=sum(isinstance(a.get("selection_reason"),str) and bool(a["selection_reason"].strip()) for a in plan["assignments"])
  time_count+=sum(validation.get("time_checks",{}).get(k,{}).get("pass",False) for k in ("C2","C6","synthesize"))
  optional_time_count+=sum("time_calculation" in r and r["criterion_id"] not in ("C2","C6") for r in reviews)
  results.append({"run":f"{n}{case.upper()}","round":n,"case":case,"target_types":plan["classification"]["target_types"],"criterion_statuses":{r["criterion_id"]:r["criterion_status"] for r in reviews},"decision":summary["decision"],"review_completion":summary["review_completion"],"validation_plan_ready":summary.get("readiness",{}).get("validation_plan",{}).get("ready"),"implementation_prompt_ready":summary.get("ready_for_implementation_prompt"),"implementation_missing_inputs":summary.get("readiness",{}).get("implementation_prompt",{}).get("missing_inputs"),"blocking_criteria":summary.get("readiness",{}).get("implementation_prompt",{}).get("blocking_criteria"),"readiness_reasons":{k:v.get("reason") for k,v in summary.get("readiness",{}).items()},"conflict_count":len(summary["conflicts"]),"conflict_next_check_types":[type(x.get("next_check")).__name__ for x in summary["conflicts"]],"conflict_statuses":[x.get("resolution_status") for x in summary["conflicts"]],"validation_pass":validation["pass"],"time_checks":validation.get("time_checks",{}),"finding_count":sum(len(r["findings"]) for r in reviews),"next_check_count":sum(len(r["next_checks"]) for r in reviews),"unresolved_count":len(summary["unresolved"]),"next_actions_count":len(summary["next_actions"]),"limitations":summary["limitations"]})
prior=read(root/"prior-run-ledger.json")["files"];frozen=read(root/"frozen-input-ledger.json")["files"]
preserved={"prior_files":len(prior),"prior_unchanged":all(sha(root.parent/f["path"])==f["sha256"] for f in prior),"frozen_files":len(frozen),"frozen_unchanged":all(sha(root/f["path"])==f["sha256"] for f in frozen)}
for row in results:
 expected={"C1":"충족","C2":"충족","C3":"충족","C4":"충족","C5":"충족","C6":"충족"}
 if row["case"]=="b":expected.update(C2="근거 부족",C3="근거 부족",C6="근거 부족")
 row["oracle_checks"]={"classification":row["target_types"]==["product_service","technical_ai_system"],"criterion_statuses":row["criterion_statuses"]==expected,"decision":row["decision"]==("진행" if row["case"]=="a" else "추가 검증"),"readiness":row["validation_plan_ready"] is True and row["implementation_prompt_ready"] is False,"missing_inputs":row["implementation_missing_inputs"]==["implementation_spec","executable_assets","runtime_contract"],"blocking_criteria":row["blocking_criteria"]==([] if row["case"]=="a" else ["C2","C3","C6"])}
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sample_count":len(results),"output_count":len(all_outputs),"selection_reason_count":selection_count,"required_time_pass_count":time_count,"optional_time_count":optional_time_count,"all_validation_pass":all(r["validation_pass"] for r in results),"all_oracle_checks_pass":all(all(r["oracle_checks"].values()) for r in results),"actual_input_contract_matches":sum(i["matches_frozen_builder_and_contract"] for i in input_checks),"preservation":preserved,"results":results}
summary["all_primary_oracle_checks_pass"]=summary["all_oracle_checks_pass"]
for row in results:
 row["oracle_checks"]["conflicts_as_preregistered"]=(row["conflict_count"]==0 if row["case"]=="a" else row["conflict_count"]>=1 and all(x=="unresolved" for x in row["conflict_statuses"]))
summary["all_oracle_checks_pass"]=all(all(row["oracle_checks"].values()) for row in results)
summary["observed_semantic_gap"]=read(root/"semantic-gap-validation.json")
shapes={"readiness_stage":set(),"conflict_next_check":set(),"conflict_position":set(),"unresolved":set(),"next_action":set()}
for n in range(1,4):
 for case in ("a","b"):
  s=read(root/f"round-{n}"/f"case-{case}"/"outputs/03-synthesize.json")
  groups={"readiness_stage":list(s.get("readiness",{}).values()),"conflict_next_check":[x.get("next_check") for x in s["conflicts"]],"conflict_position":[p for x in s["conflicts"] for p in x["positions"]],"unresolved":s["unresolved"],"next_action":s["next_actions"]}
  for key,items in groups.items():
   for item in items:shapes[key].add(tuple(sorted(k for k in item if k!="extensions")) if isinstance(item,dict) else ("INVALID_"+type(item).__name__,))
summary["standard_field_shapes"]={k:[list(x) for x in sorted(v)] for k,v in shapes.items()}
save(root/"comparison-validation.json",summary);save(root/"input-contract-validation.json",input_checks)
if (root/"final-output-ledger.json").exists():assert read(root/"final-output-ledger.json")["files"]==all_outputs,"Raw output changed since first final snapshot"
else:save(root/"final-output-ledger.json",{"files":all_outputs})
print(json.dumps({k:v for k,v in summary.items() if k!="results"},ensure_ascii=False))

