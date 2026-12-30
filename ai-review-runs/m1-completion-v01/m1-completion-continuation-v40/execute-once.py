"""Preserve one explicit controller invocation and raw logs; never retry."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

H = Path(__file__).resolve().parent
W = H.parents[2]


def pin(file):
    content = file.read_bytes()
    return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}


def save(file, value):
    with file.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, indent=2)
        out.write("\n")


def capture_control(records):
    before = json.loads((records / "preservation-before.json").read_text(encoding="utf-8"))
    snapshot, target = before["control_snapshot"], before["evaluation_control"]
    snapshot_file, control_file = Path(snapshot["record_ref"]), Path(target["record_ref"])
    if not snapshot_file.is_absolute() or not control_file.is_absolute() or snapshot_file.resolve() == control_file.resolve():
        raise ValueError("Separate absolute snapshot and original control locations required")
    original = snapshot_file.read_bytes()
    if type(snapshot["bytes"]) is not int or len(original) != snapshot["bytes"] or hashlib.sha256(original).hexdigest() != snapshot["sha256"]:
        raise ValueError("Original control snapshot pin changed")
    if target["bytes"] != snapshot["bytes"] or target["sha256"] != snapshot["sha256"]:
        raise ValueError("Original control and snapshot pins differ")
    control = json.loads(original.decode("utf-8"))
    if control["action"] != "pause" or control["authorized"] is not False or control["grant"] is not None:
        raise ValueError("Original control must be paused and unauthorized")
    if control.get("schema_version") != "F01-REGRESSION-CONTROL-0.1":
        raise ValueError("Original control schema cannot bind preparation")
    preparation = control.get("preparation")
    if not isinstance(preparation, dict) or not isinstance(preparation.get("record_ref"), str) or not Path(preparation["record_ref"]).is_absolute():
        raise ValueError("Snapshot preparation descriptor required")
    preparation_file = Path(preparation["record_ref"])
    preparation_bytes = preparation_file.read_bytes()
    if type(preparation.get("bytes")) is not int or len(preparation_bytes) != preparation["bytes"] or hashlib.sha256(preparation_bytes).hexdigest() != preparation.get("sha256"):
        raise ValueError("Pinned preparation coordinates changed")
    coordinates = json.loads(preparation_bytes.decode("utf-8"))
    if not isinstance(coordinates, dict) or coordinates.get("schema_version") != "F01-REGRESSION-PREPARATION-0.1":
        raise ValueError("Pinned preparation schema required")
    if not isinstance(control.get("run_id"), str) or not control["run_id"].strip() or coordinates.get("run_id") != control["run_id"]:
        raise ValueError("Original control run_id differs from pinned preparation")
    coordinate_target = coordinates.get("evaluation_control")
    if not isinstance(coordinate_target, str) or not Path(coordinate_target).is_absolute():
        raise ValueError("Pinned preparation evaluation control target required")
    expected_control = preparation_file.parent / "evaluation-control.json"
    if Path(coordinate_target).resolve() != expected_control.resolve():
        raise ValueError("Preparation coordinates must use their own evaluation control target")
    if control_file.resolve() != Path(coordinate_target).resolve():
        raise ValueError("Original control target differs from pinned preparation coordinates")
    return control_file, original


def restore_control(control_file, original):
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
    records = Path(record_directory).resolve(strict=True)
    if not records.is_dir():
        raise ValueError("Explicit record directory required")
    control_file, original = capture_control(records)
    failures, handles = [], []
    receipt, child_exit_code, invocation_attempted, restored = None, None, False, False
    phase = "process-command"
    try:
        entrypoint = H / "run-evaluation.mjs"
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
                    "evaluation_control_restored": restored, "automatic_retries": 0}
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
