"""Run only a no-model stdout-write test with an OS pipe whose reader is closed."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

H = Path(__file__).resolve().parent
W = H.parents[2]


def pin(file):
    data = file.read_bytes()
    return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


if __name__ == "__main__":
    target = H / "checks" / sys.argv[1]
    assert target.resolve().parent == (H / "checks").resolve()
    target.mkdir(exist_ok=False)
    preload = W / "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs"
    fixture = H / "tests/stdout-write-once.mjs"
    command = ["node", "--import", preload.as_uri(), str(fixture)]
    (target / "command.json").write_text(json.dumps({"command": command, "stdout_reader_closed_before_start": True,
        "preload": pin(preload), "fixture": pin(fixture), "output_helper": pin(H / "evaluation-records.mjs"),
        "automatic_retries": 0, "timeout_added": False}, indent=2) + "\n", encoding="utf-8")
    reader, writer = os.pipe()
    os.close(reader)
    try:
        with (target / "stderr.txt").open("xb") as err:
            result = subprocess.run(command, cwd=W, stdout=writer, stderr=err,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    finally:
        os.close(writer)
    summary = {"exit_code": result.returncode, "stderr": pin(target / "stderr.txt"), "automatic_retries": 0}
    (target / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    sys.exit(result.returncode)
