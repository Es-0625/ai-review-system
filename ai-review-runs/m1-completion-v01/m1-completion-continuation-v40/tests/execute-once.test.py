"""Only temporary records and a replaced subprocess.run; no child is started."""
from pathlib import Path
from contextlib import redirect_stdout
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest

H = Path(__file__).resolve().parents[1]
LEGACY = len(sys.argv) > 2 and sys.argv[2] == "legacy"


class ExecutorTests(unittest.TestCase):
    def setUp(self):
        root = H / "tests/tmp"
        root.mkdir(exist_ok=True)
        self.directory = Path(tempfile.mkdtemp(prefix="executor-", dir=root))
        self.addCleanup(self.cleanup)
        self.records = self.directory / "records"
        self.records.mkdir()
        self.calls = []
        self.exit_code = 0
        self.control = self.directory / "evaluation-control.json"
        def pin(file):
            data = file.read_bytes()
            return {"record_ref": str(file.resolve()), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        coordinates = self.directory / "coordinates.json"
        coordinates.write_text(json.dumps({"schema_version": "F01-REGRESSION-PREPARATION-0.1", "run_id": "C40-legacy-contract-check",
                                           "evaluation_control": str(self.control.resolve())}), encoding="utf-8")
        self.original = (json.dumps({"schema_version": "F01-REGRESSION-CONTROL-0.1", "run_id": "C40-legacy-contract-check", "preparation": pin(coordinates),
                                    "action": "pause", "authorized": False, "grant": None}) + "\r\n").encode("utf-8")
        self.control.write_bytes(self.original)
        snapshot = self.records / "evaluation-control-before-v01.json"
        snapshot.write_bytes(self.original)
        (self.records / "preservation-before.json").write_text(json.dumps({"records": [], "control_snapshot": pin(snapshot), "evaluation_control": pin(self.control)}), encoding="utf-8")
        self.control.write_bytes(b'{"action":"run","authorized":true,"grant":{"synthetic":true}}')

    def cleanup(self):
        assert self.directory.resolve().is_relative_to((H / "tests/tmp").resolve())
        shutil.rmtree(self.directory)

    def runner(self, command, **kwargs):
        self.calls.append((command, kwargs))
        kwargs["stdout"].write(b"raw stdout\r\n")
        kwargs["stderr"].write(b"raw stderr\x00\n")
        self.control.write_bytes(self.original)
        return SimpleNamespace(returncode=self.exit_code)

    def load(self):
        module = ModuleType("c40_executor_check")
        if LEGACY:
            source = H.parent / "m1-completion-continuation-v39/execute-once.py"
            module.__file__ = str(self.records / "execute-once.py")
            (self.records / "run-evaluation.mjs").write_text("// synthetic, never executed\n", encoding="utf-8")
        else:
            source = H / "execute-once.py"
            module.__file__ = str(source)
        with patch("subprocess.run", self.runner), redirect_stdout(io.StringIO()):
            exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), module.__dict__)
        return module

    def test_import_is_dormant(self):
        self.load()
        self.assertEqual(self.calls, [], "import must not invoke the controller")
        self.assertFalse((self.records / "process-command-v01.json").exists())

    @unittest.skipIf(LEGACY, "new explicit-directory API")
    def test_success_preserves_raw_logs_and_calls_once(self):
        module = self.load()
        with patch("subprocess.run", self.runner):
            receipt = module.execute_once(self.records)
        self.assertEqual(len(self.calls), 1)
        command, kwargs = self.calls[0]
        self.assertEqual(command, ["node", str(H / "run-evaluation.mjs"), str(self.records.resolve())])
        self.assertNotIn("timeout", kwargs)
        self.assertEqual((self.records / "process-stdout-v01.txt").read_bytes(), b"raw stdout\r\n")
        self.assertEqual((self.records / "process-stderr-v01.txt").read_bytes(), b"raw stderr\x00\n")
        self.assertEqual(set(receipt), {"exit_code", "stdout", "stderr", "entrypoint_unchanged", "automatic_retries"})
        self.assertEqual(receipt["automatic_retries"], 0)
        self.assertEqual(receipt["exit_code"], 0)
        command_record = json.loads((self.records / "process-command-v01.json").read_text(encoding="utf-8"))
        self.assertEqual(set(command_record), {"command", "entrypoint", "automatic_retries"})
        self.assertEqual(command_record["automatic_retries"], 0)
        self.assertEqual(command_record["entrypoint"], receipt["entrypoint_unchanged"])

    @unittest.skipIf(LEGACY, "new explicit-directory API")
    def test_nonzero_result_is_preserved_without_retry(self):
        module = self.load()
        self.exit_code = 7
        with patch("subprocess.run", self.runner):
            receipt = module.execute_once(self.records)
        self.assertEqual(receipt["exit_code"], 7)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(json.loads((self.records / "process-result-v01.json").read_text(encoding="utf-8"))["exit_code"], 7)

    @unittest.skipIf(LEGACY, "new explicit-directory API")
    def test_existing_command_record_prevents_another_call(self):
        module = self.load()
        command_file = self.records / "process-command-v01.json"
        command_file.write_bytes(b"existing original command")
        with patch("subprocess.run", self.runner), self.assertRaises(Exception) as raised:
            module.execute_once(self.records)
        self.assertIsInstance(raised.exception.__cause__ or raised.exception, FileExistsError)
        self.assertEqual(self.calls, [])
        self.assertEqual(command_file.read_bytes(), b"existing original command")
        self.assertEqual(self.control.read_bytes(), self.original)


if __name__ == "__main__":
    directory = H / "checks" / sys.argv[1]
    assert directory.resolve().parent == (H / "checks").resolve()
    directory.mkdir(exist_ok=False)
    log = directory / "unittest.txt"
    with log.open("x", encoding="utf-8", newline="\n") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExecutorTests))
    summary = {"tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
               "actual_subprocess_calls": 0, "automatic_retries": 0, "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest()}
    (directory / "result.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    sys.exit(0 if result.wasSuccessful() else 1)
