"""Preserve one explicit controller invocation and raw logs; never retry."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

H = Path(__file__).resolve().parent
N = H.parent
W = N.parents[4]
RUNS_ROOT = N / "execution-runs"


def pin(file):
    content = file.read_bytes()
    return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}


def save(file, value):
    with file.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, indent=2)
        out.write("\n")


def safe_path(value):
    file = Path(value)
    if not file.is_absolute():
        raise ValueError("Absolute path required")
    normal = Path(os.path.abspath(file))
    if str(normal) != str(file):
        raise ValueError("Canonical absolute path required")
    for current in [file, *file.parents]:
        if current.is_symlink() or getattr(current, "is_junction", lambda: False)():
            raise ValueError("Redirected path")
        if current.exists() and os.path.realpath(current) != str(current):
            raise ValueError("Redirected output ancestor")
    return file


def descriptor_shape(ref):
    if not isinstance(ref, dict) or not isinstance(ref.get("record_ref"), str):
        raise ValueError("Pinned descriptor required")
    file = Path(ref["record_ref"])
    if not file.is_absolute() or os.path.abspath(file) != str(file):
        raise ValueError("Canonical absolute descriptor required")
    digest = ref.get("sha256")
    if type(ref.get("bytes")) is not int or ref["bytes"] < 0 or not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Pinned length and digest required")


def pinned_bytes(ref):
    descriptor_shape(ref)
    content = safe_path(ref["record_ref"]).read_bytes()
    if len(content) != ref["bytes"] or hashlib.sha256(content).hexdigest() != ref["sha256"]:
        raise ValueError("Pinned bytes changed: " + ref["record_ref"])
    return content


def same_json(left, right, label):
    def equal(a, b):
        if type(a) is not type(b):
            return False
        if isinstance(a, dict):
            return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
        if isinstance(a, list):
            return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
        return a == b
    if not equal(left, right):
        raise ValueError(label)


def unlinked_target(file):
    try:
        info = file.stat()
    except FileNotFoundError:
        return
    if not file.is_file() or info.st_nlink != 1:
        raise ValueError("Hard-linked or non-file control target is unsafe")


def capture_control(records):
    records = safe_path(records)
    if not records.is_dir():
        raise ValueError("Explicit record directory required")
    before = json.loads(safe_path(records / "preservation-before.json").read_text(encoding="utf-8"))
    if before.get("schema_version") != "M1-MEANING-EVALUATION-PRESERVATION-0.1":
        raise ValueError("Wholeflow preservation context required")
    preparation = before["preparation_coordinates"]
    coordinates = json.loads(pinned_bytes(preparation).decode("utf-8"))
    if coordinates.get("schema_version") != "M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1":
        raise ValueError("Wholeflow preparation coordinates required")
    run = safe_path(coordinates["run_directory"])
    if str(run.parent) != str(RUNS_ROOT) or not run.name or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-" for c in run.name) or not run.name[0].isalnum():
        raise ValueError("Run must be a new owned execution directory")
    if preparation["record_ref"] != str(run / "coordinates.json") or str(records) != str(run / "runtime-records"):
        raise ValueError("Preparation and runtime records must share their owned directory")
    same_json(before["owned_paths"], {"run_directory": str(run), "record_directory": str(records)}, "Owned paths changed")
    base = N.parent
    expected_paths = {"roots": [str(W)], "environmentDirectory": str(run / "environment"), "modelDirectory": str(run / "evaluation"),
                      "reportDirectory": str(run / "report"), "boundDirectory": str(run / "bound"), "controlFile": str(run / "probe-control.json"),
                      "authorizationFile": str(run / "probe-authorization.json"), "evaluationControlFile": str(run / "evaluation-control.json"),
                      "evaluationAuthorizationFile": str(run / "evaluation-authorization.json"),
                      "formalCore": {"root": str(base.parent.parent), "planDirectory": str(base / "formal-plan-09"), "runDirectory": str(base / "formal-run-09")}}
    same_json(coordinates["paths"], expected_paths, "Exact new preparation paths required")
    snapshot, target = before["control_snapshot"], before["evaluation_control"]
    snapshot_file, control_file = safe_path(snapshot["record_ref"]), safe_path(target["record_ref"])
    if str(control_file) != coordinates["paths"]["evaluationControlFile"]:
        raise ValueError("Original target differs from preparation coordinates")
    unlinked_target(control_file)
    if str(snapshot_file) == str(control_file):
        raise ValueError("Separate snapshot and original control locations required")
    if str(snapshot_file) != str(records / "evaluation-control-original.json"):
        raise ValueError("Snapshot must be in the owned record directory")
    original = pinned_bytes(snapshot)
    initial = coordinates["evaluation_initial_control"]
    if str(Path(initial["record_ref"]).parent) != str(run / "records"):
        raise ValueError("Initial control must be owned by preparation")
    if pinned_bytes(initial) != original:
        raise ValueError("Snapshot differs from initial control descriptor")
    if target["bytes"] != snapshot["bytes"] or target["sha256"] != snapshot["sha256"]:
        raise ValueError("Original target and snapshot pins differ")
    control = json.loads(original.decode("utf-8"))
    if control.get("schema_version") != "M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1" or control.get("action") != "pause" or control.get("authorized") is not False or control.get("permission", True) is not None:
        raise ValueError("Original wholeflow control must be paused and unauthorized")
    limits = {"R3_B": "undetermined", "user_final": "not_run", "approval_expanded": False, "M1_complete": False, "closed_trial_resume": False}
    for value in [before, coordinates, control]:
        for key, expected in limits.items():
            same_json(value[key], expected, "Invariant changed: " + key)
    for key in ["plan", "source_manifest"]:
        same_json(before[key], coordinates[key], key + " preservation changed")
        same_json(control[key], coordinates[key], key + " initial binding changed")
        descriptor_shape(coordinates[key])
    if str(Path(coordinates["plan"]["record_ref"]).parent) != str(run / "records"):
        raise ValueError("Plan must be owned by preparation")
    if coordinates["source_manifest"]["record_ref"] != str(N / "source-manifest.json"):
        raise ValueError("New source manifest required")
    # Downstream plan/source bytes are checked by Node inside its protection.
    # Their staleness must not prevent the parent from restoring this bound target.
    return control_file, original


def restore_control(control_file, original):
    control_file = safe_path(control_file)
    unlinked_target(control_file)
    try:
        current = control_file.read_bytes()
    except OSError:
        current = None
    if current != original:
        control_file.write_bytes(original)
    if control_file.read_bytes() != original:
        raise OSError("Restored control differs from original bytes")


def failure_records(failures):
    return [{"phase": phase, "type": type(error).__name__, "code": getattr(error, "code", None),
             "errno": getattr(error, "errno", None), "message": str(error)} for phase, error in failures]


class ExecutionFailure(Exception):
    """The first exception is the cause; later cleanup failures never replace it."""
    def __init__(self, failures, details):
        super().__init__("; ".join(record["phase"] + ": " + record["message"] for record in failure_records(failures)))
        self.errors = [error for _, error in failures]
        self.failures = failures
        self.details = details


def execute_once(record_directory):
    records = safe_path(record_directory)
    if not records.is_dir():
        raise ValueError("Explicit record directory required")
    control_file, original = capture_control(records)
    failures, handles = [], []
    receipt, child_exit_code, invocation_attempted, restored = None, None, False, False
    phase = "process-command"
    try:
        entrypoint = N / "entrypoint" / "evaluate.mjs"
        command = ["node", str(entrypoint), str(records)]
        save(records / "process-command-v01.json", {"command": command, "entrypoint": pin(entrypoint), "automatic_retries": 0})
        phase = "stdout-open"
        out = (records / "process-stdout-v01.txt").open("xb")
        handles.append(("stdout-close", out))
        phase = "stderr-open"
        err = (records / "process-stderr-v01.txt").open("xb")
        handles.append(("stderr-close", err))
        phase = "node-launch"
        invocation_attempted = True
        result = subprocess.run(command, cwd=W, stdout=out, stderr=err,
                                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        child_exit_code = result.returncode
    except BaseException as error:
        failures.append((phase, error))
    # Close separately so a close error cannot replace the original launch error.
    for phase, handle in reversed(handles):
        try:
            handle.close()
        except BaseException as error:
            failures.append((phase, error))
    if not failures:
        try:
            receipt = {"exit_code": child_exit_code, "stdout": pin(records / "process-stdout-v01.txt"),
                       "stderr": pin(records / "process-stderr-v01.txt"), "entrypoint_unchanged": pin(entrypoint), "automatic_retries": 0}
            save(records / "process-result-v01.json", receipt)
        except BaseException as error:
            failures.append(("process-result", error))
    try:
        restore_control(control_file, original)
        restored = True
    except BaseException as error:
        failures.append(("restoration", error))
    if failures:
        def details():
            return {"status": "failed_process_wrapper", "errors": failure_records(failures),
                    "process_invocation_attempted": invocation_attempted, "child_exit_code": child_exit_code,
                    "evaluation_control_restored": restored, "restoration_attempted": True,
                    "evaluation_authorized": False if restored else None, "automatic_retries": 0}
        try:
            save(records / "process-wrapper-failure-v01.json", details())
        except BaseException as error:
            failures.append(("failure-record", error))
        raise ExecutionFailure(failures, details()) from failures[0][1]
    return receipt


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: execute-once.py <record-directory>")
    try:
        receipt = execute_once(sys.argv[1])
    except ExecutionFailure as error:
        print(json.dumps(error.details), file=sys.stderr)
        sys.exit(1)
    print(json.dumps({"exit_code": receipt["exit_code"], "logs_preserved": True, "automatic_retries": 0}))
    sys.exit(receipt["exit_code"])
