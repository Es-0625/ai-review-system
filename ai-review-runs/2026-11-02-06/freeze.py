from pathlib import Path
import json,hashlib,datetime

import importlib.util
root=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("builder",root/"build-run.py");b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
paths=[root/n for n in ["protocol-v05.json","protocol-v05.md","format-checks.mjs","protocol-checks.mjs","stage-validator.mjs","build-run.py","test-design.md"]]
for n in range(1,4):
 for s in ("a","b"):
  base=root/f"round-{n}"/f"case-{s}"
  c=b.read(base/"run-config.json")
  payload=b.read(base/"payloads/01-plan.json")
  assert c["protocol_contract"]==b.protocol
  assert (base/"inputs/01-plan.md").read_text(encoding="utf-8")==b.input_text(c,"plan",payload)
  assert c["packet"]==b.read(root/"round-1"/f"case-{s}"/"case-packet.json")
  assert "C1–C6은 모두 필수" in c["rules05"] and "모든 독립 보고서 사이에서 유일" in c["rules05"]
  paths.extend(base/p for p in ["run-config.json","case-packet.json","inputs/01-plan.md","payloads/01-plan.json","validate-run.mjs"])
ledger={"frozen_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"experiment_outputs_present":sum(len(list(p.glob("*.json"))) for p in root.glob("round-*/case-*/outputs")),"files":[{"path":p.relative_to(root).as_posix(),"sha256":b.sha(p)} for p in paths]}
assert ledger["experiment_outputs_present"]==0
b.save(root/"frozen-input-ledger.json",ledger)
print(json.dumps({"frozen_files":len(paths),"experiment_outputs":0,"inputs_match_shared_contract":True}))


