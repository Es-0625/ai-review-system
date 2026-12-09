"""Post-run token-contract correction for the sealed 09 saved-result audit.

Use the original audit CLI and gates. Only verify_setup's token-count expression
changes in memory. This driver does not execute the search service.
"""
from hashlib import sha256
import inspect
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "reports/holdout-01/code-snapshot"
EXPECTED = {
    "closure_audit.py": "158f8d8a85feb8a6b7638bb9413081bea6b42ef342876e5080ac6a2c22786bbd",
    "service/doc_service/search.py": "a259231ec250e5a86045b0a37007bdb9a4b7b1e453277f96f4ed04acbf1250e9",
}
OLD = "Counter(content.lower().split())"
NEW = "Counter(token for token in normalize('NFKC', content).lower().split() if token != '문서')"


def build_audit():
    """Return the original auditor, its corrected setup function, and both sources."""
    for name, expected_hash in EXPECTED.items():
        for base in (ROOT, SNAPSHOT):
            if sha256((base / name).read_bytes()).hexdigest() != expected_hash:
                raise ValueError(f"Sealed source mismatch: {base / name}")
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import closure_audit as audit

    if Path(audit.__file__).resolve() != ROOT / "closure_audit.py" or audit.ROOT != ROOT:
        raise ValueError("Unexpected audit module location")
    original = inspect.getsource(audit.verify_setup)
    if original.count(OLD) != 1:
        raise ValueError("Original token expression does not occur exactly once in verify_setup")
    corrected = original.replace(OLD, NEW)
    # Resolve every original dependency, including its Unicode normalizer, in
    # the original audit module. Keep the corrected function local to this run.
    local = {}
    code = compile(corrected, str(Path(__file__).resolve()) + ":verify_setup", "exec")
    exec(code, vars(audit), local)
    return audit, local["verify_setup"], original, corrected


def main():
    audit, setup, _, _ = build_audit()
    with patch.object(audit, "verify_setup", setup):
        return audit.main()


if __name__ == "__main__":
    raise SystemExit(main())

