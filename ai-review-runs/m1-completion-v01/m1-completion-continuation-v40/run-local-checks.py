"""Preserve local no-model test output verbatim; no retries and no timeout."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

H = Path(__file__).resolve().parent
W = H.parents[2]


def pin(file):
    content = file.read_bytes()
    return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}


def save(file, value):
    with file.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


def main():
    label, implementation = sys.argv[1:]
    assert re.fullmatch(r"[a-z0-9-]+", label)
    assert implementation in {"legacy", "fixed"}
    target = H / "checks" / label
    target.mkdir(parents=True, exist_ok=False)
    preload = W / "ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/tests/no-model.mjs"
    command = ["node", "--import", preload.as_uri(), "--test-isolation=none", "--test-reporter=tap", "--test", str(H / "tests/control-restoration.test.mjs")]
    source_files = sorted(H.glob("*.mjs")) + sorted(H.glob("*.py")) + sorted((H / "tests").glob("*.mjs")) + sorted((H / "tests").glob("*.py"))
    sources = [pin(p) for p in source_files]
    snapshots = []
    for source in source_files:
        copy = target / "sources" / source.relative_to(H)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, copy)
        snapshots.append(pin(copy))
    legacy_sources = [pin(H.parent / "m1-completion-continuation-v39" / name) for name in ["prepare-evaluation.mjs", "run-evaluation.mjs", "execute-once.py"]]
    save(target / "command.json", {"command": command, "cwd": str(W), "implementation": implementation, "sources": sources, "source_snapshots": snapshots, "legacy_reference_sources": legacy_sources, "preload": pin(preload), "automatic_retries": 0, "timeout_added": False})
    env = os.environ.copy()
    env["C40_TEST_IMPLEMENTATION"] = implementation
    with (target / "stdout.tap").open("xb") as out, (target / "stderr.txt").open("xb") as err:
        process = subprocess.run(command, cwd=W, env=env, stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    tap = (target / "stdout.tap").read_text(encoding="utf-8")
    counts = {name: int(value) for name, value in re.findall(r"^# (tests|pass|fail|cancelled|skipped|todo) (\d+)$", tap, re.M)}
    result = {"exit_code": process.returncode, "counts": counts, "stdout": pin(target / "stdout.tap"), "stderr": pin(target / "stderr.txt"), "automatic_retries": 0}
    save(target / "result.json", result)
    print(json.dumps(result))
    return process.returncode


if __name__ == "__main__":
    sys.exit(main())
