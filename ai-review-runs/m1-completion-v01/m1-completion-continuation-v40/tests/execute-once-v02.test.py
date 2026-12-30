"""Actual temporary files; subprocess.run is always replaced, never started."""
from contextlib import ExitStack
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
import hashlib
import json
import shutil
import sys
import tempfile
import unittest

H = Path(__file__).resolve().parents[1]
PRIOR = len(sys.argv) > 2 and sys.argv[2] == "prior"
SOURCE = H / ("checks/green-v03/sources/execute-once.py" if PRIOR else "execute-once.py")
EVIDENCE = []


def pin(file):
    data = file.read_bytes()
    return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def first(error):
    return error.__cause__ or error


class InjectedFailure(OSError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


class ExecutorTests(unittest.TestCase):
    def setUp(self):
        root = H / "tests/tmp"
        root.mkdir(exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix="executor-v02-", dir=root))
        self.addCleanup(self.cleanup)
        self.records = self.directory / "records"
        self.records.mkdir()
        self.control = self.directory / "evaluation-control.json"
        self.coordinates = self.directory / "coordinates.json"
        self.run_id = "C40-synthetic-binding-v01"
        self.coordinates.write_text(json.dumps({"schema_version": "F01-REGRESSION-PREPARATION-0.1", "run_id": self.run_id,
                                                "evaluation_control": str(self.control.resolve())}), encoding="utf-8")
        self.preparation = pin(self.coordinates)
        original = {"schema_version": "F01-REGRESSION-CONTROL-0.1", "run_id": self.run_id, "preparation": self.preparation,
                    "action": "pause", "authorized": False, "grant": None}
        self.original = (json.dumps(original, indent=1).replace("\n", "\r\n") + "\r\n").encode("utf-8")
        self.active = json.dumps({**original, "action": "run", "authorized": True, "grant": {"synthetic": True}}).encode("utf-8")
        self.snapshot = self.records / "evaluation-control-before-v01.json"
        self.control.write_bytes(self.original)
        self.snapshot.write_bytes(self.original)
        self.before = {"records": [], "control_snapshot": pin(self.snapshot), "evaluation_control": pin(self.control)}
        (self.records / "preservation-before.json").write_text(json.dumps(self.before), encoding="utf-8")
        self.control.write_bytes(self.active)
        self.launch_attempts = 0
        self.child_calls = 0
        self.spawn_error = None
        self.primary_error = None
        self.exit_code = 0
        self.child_mode = "success"
        self.child_files = {}
        self.restore_attempts = 0
        self.saved_kwargs = None
        self.module = ModuleType("c40_v02_executor_check")
        self.module.__file__ = str(H / "execute-once.py")
        with patch("subprocess.run", side_effect=AssertionError("import attempted to start a child")):
            exec(compile(SOURCE.read_text(encoding="utf-8"), str(SOURCE), "exec"), self.module.__dict__)

    def cleanup(self):
        assert self.directory.resolve().is_relative_to((H / "tests/tmp").resolve())
        shutil.rmtree(self.directory)

    def child(self, command, **kwargs):
        self.launch_attempts += 1
        self.saved_kwargs = kwargs
        if self.spawn_error:
            self.primary_error = self.spawn_error
            raise self.spawn_error
        self.child_calls += 1
        self.assertEqual(command, ["node", str(H / "run-evaluation.mjs"), str(self.records.resolve())])
        kwargs["stdout"].write(b"raw child stdout\r\n")
        kwargs["stderr"].write(b"raw child stderr\x00\n")
        if self.child_mode == "cancel":
            completion = b'{"action":"cancel","authorized":false,"grant":null}\n'
            result = b'{"status":"held","error":{"code":"CONTROL_CANCELLED"}}\n'
            # A child can return without restoring; the parent must still restore.
            self.control.write_bytes(completion)
        else:
            completion = self.active
            result = b'{"status":"failed_execution_wrapper","error":{"code":"MODEL_FAILURE"}}\n' if self.exit_code else b'{"status":"finished_provisional_live_regression"}\n'
            self.control.write_bytes(self.original)
        for name, value in {"evaluation-control-at-completion-v01.json": completion, "execution-result-v01.json": result}.items():
            (self.records / name).write_bytes(value)
            self.child_files[name] = value
        return SimpleNamespace(returncode=self.exit_code)

    def run_wrapper(self):
        with patch("subprocess.run", self.child):
            return self.module.execute_once(self.records)

    def capture_error(self):
        try:
            self.run_wrapper()
        except BaseException as error:
            return error
        self.fail("wrapper must report the failure")

    def assert_restored(self):
        self.assertEqual(self.control.read_bytes(), self.original, "initial control must be restored byte-for-byte")

    def assert_child_records_unchanged(self):
        for name, data in self.child_files.items():
            self.assertEqual((self.records / name).read_bytes(), data)

    def fail_start(self, phase, fail_restore=False):
        names = {"process-command": "process-command-v01.json", "stdout-open": "process-stdout-v01.txt", "stderr-open": "process-stderr-v01.txt"}
        blocked = self.records / names[phase] if phase in names else None
        if blocked:
            blocked.write_bytes(b"existing original bytes")
        else:
            self.spawn_error = InjectedFailure("NODE_CREATION_FAILED")
        original_open, original_write = Path.open, Path.write_bytes

        def opened(file, *args, **kwargs):
            try:
                return original_open(file, *args, **kwargs)
            except BaseException as error:
                if self.primary_error is None:
                    self.primary_error = error
                raise

        restore_error = InjectedFailure("RESTORE_FAILED")
        def written(file, data):
            if file == self.control:
                self.restore_attempts += 1
                raise restore_error
            return original_write(file, data)

        with ExitStack() as stack:
            stack.enter_context(patch.object(Path, "open", opened))
            if fail_restore:
                stack.enter_context(patch.object(Path, "write_bytes", written))
            error = self.capture_error()
        self.assertIs(first(error), self.primary_error)
        self.assertEqual(self.child_calls, 0)
        self.assertEqual(self.launch_attempts, 1 if phase == "node-launch" else 0)
        if blocked:
            self.assertEqual(blocked.read_bytes(), b"existing original bytes")
        if fail_restore:
            self.assertEqual(getattr(error, "errors", []), [self.primary_error, restore_error])
            self.assertEqual(self.restore_attempts, 1)
            self.assertEqual(error.details["evaluation_control_restored"], False)
        else:
            self.assert_restored()
            self.assertEqual(error.details["evaluation_control_restored"], True)
        self.assertEqual(error.details["automatic_retries"], 0)
        self.assertEqual(error.details["child_exit_code"], None)
        failure_record = json.loads((self.records / "process-wrapper-failure-v01.json").read_text(encoding="utf-8"))
        self.assertEqual(failure_record["errors"][0]["phase"], phase)
        self.assertEqual(failure_record["automatic_retries"], 0)
        if fail_restore:
            self.assertEqual(failure_record["errors"][-1]["phase"], "restoration")
        EVIDENCE.append({"test": self._testMethodName, "first_error_identity_preserved": first(error) is self.primary_error,
                         "failure_phases": [item["phase"] for item in failure_record["errors"]],
                         "control_matches_original_bytes": self.control.read_bytes() == self.original,
                         "restore_write_attempts_when_failed": self.restore_attempts if fail_restore else None,
                         "launch_attempts": self.launch_attempts, "mock_child_calls": self.child_calls,
                         "actual_child_calls": 0, "automatic_retries": 0})

    def test_import_is_dormant(self):
        self.assertEqual(self.launch_attempts, 0)
        self.assertFalse((self.records / "process-command-v01.json").exists())
        self.assertEqual(self.control.read_bytes(), self.active)

    def test_success_retains_log_contract_and_child_calls_once(self):
        result = self.run_wrapper()
        self.assertEqual(self.child_calls, 1)
        self.assertEqual(self.launch_attempts, 1)
        self.assertNotIn("timeout", self.saved_kwargs)
        self.assertEqual((self.records / "process-stdout-v01.txt").read_bytes(), b"raw child stdout\r\n")
        self.assertEqual((self.records / "process-stderr-v01.txt").read_bytes(), b"raw child stderr\x00\n")
        self.assertEqual(set(result), {"exit_code", "stdout", "stderr", "entrypoint_unchanged", "automatic_retries"})
        command = json.loads((self.records / "process-command-v01.json").read_text(encoding="utf-8"))
        self.assertEqual(set(command), {"command", "entrypoint", "automatic_retries"})
        self.assertEqual(command["entrypoint"], result["entrypoint_unchanged"])
        self.assertEqual(result["automatic_retries"], 0)
        self.assertFalse((self.records / "process-wrapper-failure-v01.json").exists())
        self.assert_child_records_unchanged()
        self.assert_restored()

    def test_child_model_failure_and_exit_code_are_preserved(self):
        self.exit_code = 7
        result = self.run_wrapper()
        self.assertEqual(result["exit_code"], 7)
        self.assertEqual(self.child_calls, 1)
        self.assertEqual(self.launch_attempts, 1)
        self.assert_child_records_unchanged()
        self.assert_restored()

    def test_child_control_cancellation_record_is_preserved_while_parent_restores(self):
        self.exit_code = 9
        self.child_mode = "cancel"
        result = self.run_wrapper()
        self.assertEqual(result["exit_code"], 9)
        self.assertEqual(self.child_calls, 1)
        self.assert_child_records_unchanged()
        self.assert_restored()

    def test_already_restored_child_control_is_not_written_again(self):
        actual_child = self.child
        original_write = Path.write_bytes
        child_finished = False
        parent_writes = []
        def child(*args, **kwargs):
            nonlocal child_finished
            result = actual_child(*args, **kwargs)
            child_finished = True
            return result
        def write(file, data):
            if file == self.control and child_finished:
                parent_writes.append(data)
                raise AssertionError("parent must not rewrite already-restored control")
            return original_write(file, data)
        with patch("subprocess.run", child), patch.object(Path, "write_bytes", write):
            self.module.execute_once(self.records)
        self.assertEqual(parent_writes, [])
        self.assert_restored()

    def test_process_result_save_failure_preserves_existing_child_failure(self):
        self.exit_code = 7
        self.child_mode = "cancel"
        error = InjectedFailure("PROCESS_RESULT_SAVE_FAILED")
        save = self.module.save
        def saving(file, value):
            if file.name == "process-result-v01.json":
                raise error
            return save(file, value)
        with patch.object(self.module, "save", saving):
            observed = self.capture_error()
        self.assertIs(first(observed), error)
        self.assertTrue(hasattr(observed, "details"), "wrapper must retain the completed child's exit code")
        self.assertEqual(observed.details["child_exit_code"], 7)
        self.assertEqual(self.child_calls, 1)
        self.assert_child_records_unchanged()
        self.assert_restored()

    def test_parent_restore_failure_keeps_child_exit_and_failure_artifacts(self):
        self.exit_code = 9
        self.child_mode = "cancel"
        actual_child, original_write = self.child, Path.write_bytes
        finished = False
        restore_error = InjectedFailure("RESTORE_FAILED_AFTER_CHILD")
        def child(*args, **kwargs):
            nonlocal finished
            result = actual_child(*args, **kwargs)
            finished = True
            return result
        def written(file, data):
            if file == self.control and finished:
                self.restore_attempts += 1
                raise restore_error
            return original_write(file, data)
        with patch.object(self, "child", child), patch.object(Path, "write_bytes", written):
            observed = self.capture_error()
        self.assertIs(first(observed), restore_error)
        self.assertEqual(observed.details["child_exit_code"], 9)
        self.assertFalse(observed.details["evaluation_control_restored"])
        self.assertEqual(self.restore_attempts, 1)
        self.assertEqual(json.loads((self.records / "process-result-v01.json").read_text(encoding="utf-8"))["exit_code"], 9)
        self.assert_child_records_unchanged()

    def test_close_failure_cannot_replace_the_node_creation_error(self):
        self.spawn_error = InjectedFailure("NODE_CREATION_FAILED")
        close_error = InjectedFailure("STDOUT_CLOSE_FAILED")
        original_open = Path.open
        class FailingClose:
            def __init__(self, handle): self.handle = handle
            def __getattr__(self, key): return getattr(self.handle, key)
            def __enter__(self): return self
            def __exit__(self, *args): self.close()
            def close(self):
                self.handle.close()
                raise close_error
        def opened(file, *args, **kwargs):
            handle = original_open(file, *args, **kwargs)
            return FailingClose(handle) if file.name == "process-stdout-v01.txt" and args and args[0] == "xb" else handle
        with patch.object(Path, "open", opened):
            observed = self.capture_error()
        self.assertIs(first(observed), self.spawn_error)
        self.assertEqual(getattr(observed, "errors", []), [self.spawn_error, close_error])
        self.assertEqual(self.child_calls, 0)
        self.assert_restored()

    def test_snapshot_disappearing_after_child_does_not_prevent_restoration(self):
        self.child_mode = "cancel"
        self.exit_code = 9
        actual_child = self.child
        def child(*args, **kwargs):
            result = actual_child(*args, **kwargs)
            self.snapshot.unlink()
            return result
        with patch.object(self, "child", child):
            result = self.run_wrapper()
        self.assertEqual(result["exit_code"], 9)
        self.assert_child_records_unchanged()
        self.assert_restored()

    def test_failure_record_error_cannot_replace_the_initial_error(self):
        self.spawn_error = InjectedFailure("NODE_CREATION_FAILED")
        error = InjectedFailure("FAILURE_RECORD_FAILED")
        save = self.module.save
        def saving(file, value):
            if file.name == "process-wrapper-failure-v01.json":
                raise error
            return save(file, value)
        with patch.object(self.module, "save", saving):
            observed = self.capture_error()
        self.assertIs(first(observed), self.spawn_error)
        self.assertEqual(getattr(observed, "errors", []), [self.spawn_error, error])
        self.assertEqual(self.child_calls, 0)
        self.assert_restored()

    def test_invalid_minimum_snapshot_refuses_without_child_or_record_writes(self):
        self.snapshot.write_bytes(b"changed snapshot")
        error = self.capture_error()
        self.assertIsInstance(first(error), ValueError)
        self.assertEqual(self.child_calls, 0)
        self.assertEqual(self.launch_attempts, 0)
        self.assertFalse((self.records / "process-command-v01.json").exists())
        self.assertEqual(self.control.read_bytes(), self.active)

    def refuse_binding(self, kind):
        unrelated = self.directory / "unrelated.json"
        unrelated_bytes = b'{"untouched":"unrelated original bytes"}\r\n'
        unrelated.write_bytes(unrelated_bytes)
        original = json.loads(self.original)
        if kind == "unrelated-target": self.before["evaluation_control"]["record_ref"] = str(unrelated.resolve())
        if kind == "missing-preparation": del original["preparation"]
        if kind == "changed-preparation-pin": self.coordinates.write_bytes(self.coordinates.read_bytes() + b" ")
        if kind == "missing-preparation-file": self.coordinates.unlink()
        if kind == "different-run-id": original["run_id"] = "different-synthetic-run"
        if kind in {"invalid-preparation-schema", "noncanonical-coordinate-target"}:
            coordinates = json.loads(self.coordinates.read_text(encoding="utf-8"))
            if kind == "invalid-preparation-schema": coordinates["schema_version"] = "not-preparation"
            else:
                coordinates["evaluation_control"] = str(unrelated.resolve())
                self.before["evaluation_control"]["record_ref"] = str(unrelated.resolve())
            self.coordinates.write_text(json.dumps(coordinates), encoding="utf-8")
            original["preparation"] = pin(self.coordinates)
        self.snapshot.write_text(json.dumps(original), encoding="utf-8")
        self.before["control_snapshot"] = pin(self.snapshot)
        self.before["evaluation_control"].update({key: self.before["control_snapshot"][key] for key in ["sha256", "bytes"]})
        (self.records / "preservation-before.json").write_text(json.dumps(self.before), encoding="utf-8")
        writes, original_open = [], Path.open
        def opened(file, mode="r", *args, **kwargs):
            if any(flag in mode for flag in "wax+"): writes.append(str(file))
            return original_open(file, mode, *args, **kwargs)
        with patch.object(Path, "open", opened):
            observed = self.capture_error()
        self.assertEqual(self.child_calls, 0)
        self.assertEqual(self.launch_attempts, 0)
        self.assertEqual(writes, [], "untrusted context must not arm restoration or write records")
        self.assertEqual(self.control.read_bytes(), self.active)
        self.assertEqual(unrelated.read_bytes(), unrelated_bytes)
        self.assertRegex(str(observed).lower(), r"preparation|coordinates|run.id|control target")
        EVIDENCE.append({"test": self._testMethodName, "case": "restoration_binding_refused", "kind": kind,
                         "intended_control_unchanged": True, "unrelated_target_unchanged": True,
                         "writes": len(writes), "launch_attempts": self.launch_attempts,
                         "mock_child_calls": self.child_calls, "actual_child_calls": 0, "automatic_retries": 0,
                         "error_type": type(observed).__name__, "error_message": str(observed)})


for startup_phase in ["process-command", "stdout-open", "stderr-open", "node-launch"]:
    for restore_failure in [False, True]:
        def check(self, phase=startup_phase, both=restore_failure):
            self.fail_start(phase, both)
        name = "test_" + startup_phase.replace("-", "_") + ("_and_restore_failure_preserve_both" if restore_failure else "_failure_restores_before_any_child")
        setattr(ExecutorTests, name, check)

for binding_case in ["unrelated-target", "missing-preparation", "changed-preparation-pin", "missing-preparation-file", "different-run-id", "invalid-preparation-schema", "noncanonical-coordinate-target"]:
    def check_binding(self, kind=binding_case):
        self.refuse_binding(kind)
    setattr(ExecutorTests, "test_refuse_unbound_restoration_" + binding_case.replace("-", "_"), check_binding)


if __name__ == "__main__":
    directory = H / "checks" / sys.argv[1]
    assert directory.resolve().parent == (H / "checks").resolve()
    directory.mkdir(exist_ok=False)
    sources = [SOURCE, Path(__file__).resolve()]
    snapshots = []
    for source in sources:
        copy = directory / source.name
        shutil.copyfile(source, copy)
        snapshots.append(pin(copy))
    command = {"command": [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]], "tested_source": pin(SOURCE),
               "source_snapshots": snapshots, "actual_subprocess_calls": 0, "automatic_retries": 0, "timeout_added": False}
    (directory / "command.json").write_text(json.dumps(command, indent=2) + "\n", encoding="utf-8")
    log = directory / "unittest.txt"
    with log.open("x", encoding="utf-8", newline="\n") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExecutorTests))
    evidence = directory / "evidence.json"
    evidence.write_text(json.dumps(EVIDENCE, indent=2) + "\n", encoding="utf-8")
    summary = {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
               "actual_subprocess_calls": 0, "automatic_retries": 0, "log": pin(log), "startup_evidence": pin(evidence)}
    (directory / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    sys.exit(0 if result.wasSuccessful() else 1)
