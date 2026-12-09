"""Pure analysis regression checks; this never starts or collects a live run."""
import importlib.util
from pathlib import Path
import unittest


SOURCE = Path(__file__).with_name("collect_results.py")
MODULE = None
if SOURCE.exists():
    SPEC = importlib.util.spec_from_file_location("c03_collector", SOURCE)
    MODULE = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(MODULE)


class CollectionRules(unittest.TestCase):
    def api(self):
        self.assertIsNotNone(MODULE, "The analysis collector source has not been implemented")
        return MODULE

    def output(self, c05="met"):
        return {
            "scope": {"status": "supported"},
            "completion": [
                {"id": f"F01-C{i:02}", "result": c05 if i == 5 else "met",
                 "reason": f"reason {i}", "refs": [], "unknown_ids": []}
                for i in [6, 1, 4, 2, 5, 3]
            ],
            "decision": {"status": "ready_for_review"},
            "next_action": {"type": "handoff"},
            "questions": [],
        }

    def row(self, fields, status="failed", output_hash="a", input_hash="i"):
        return {"fields": fields, "observed_output": True, "fixed_field_status": status,
                "output_sha256": output_hash, "input_sha256": input_hash,
                "hash_verification": {"input": {"status": "passed"}}}

    def test_completion_lookup_uses_id_and_actual_json_pointer(self):
        value = self.api().extract_output(self.output())
        self.assertEqual(value["completion"]["F01-C03"], "met")
        self.assertEqual(value["c03"]["output_ref"], "/completion/5")
        self.assertEqual(value["c03"]["reason"], "reason 3")

    def test_duplicate_completion_id_cannot_be_silently_overwritten(self):
        output = self.output()
        output["completion"].append(output["completion"][-1].copy())
        value = self.api().extract_output(output)
        self.assertIsNone(value["completion"]["F01-C03"])
        self.assertIsNone(value["all_completion_met"])
        self.assertFalse(value["primary_vector_available"])
        self.assertEqual(len(value["completion_entries"]["F01-C03"]), 2)

    def test_full_variation_is_visible_when_c05_changes_primary_is_same(self):
        api = self.api()
        first, second = self.output(), self.output("undetermined")
        # Keep all_completion_met false in both while varying only C05.
        for output in [first, second]:
            next(row for row in output["completion"] if row["id"] == "F01-C04")["result"] = "not_met"
        values = [api.extract_output(first), api.extract_output(second), api.extract_output(first)]
        rows = [self.row(value, output_hash=str(i)) for i, value in enumerate(values)]
        result = api.case_consistency(rows)
        self.assertTrue(result["primary_vector_consistent"])
        self.assertFalse(result["full_vector_consistent"])
        self.assertFalse(result["all_fixed_fields_match"])
        self.assertFalse(result["literal_raw_outputs_identical"])
        self.assertEqual(result["completion_variation"]["F01-C05"], ["met", "undetermined"])

    def test_same_wrong_outputs_are_raw_consistent_but_not_correct(self):
        api = self.api()
        fields = api.extract_output(self.output())
        rows = [self.row(fields) for _ in range(3)]
        result = api.case_consistency(rows)
        self.assertTrue(result["primary_vector_consistent"])
        self.assertFalse(result["development_unit_consistent"])

    def test_two_observations_cannot_count_as_three_run_consistency(self):
        api = self.api()
        fields = api.extract_output(self.output())
        rows = [self.row(fields, status="passed") for _ in range(2)]
        self.assertFalse(api.case_consistency(rows)["primary_vector_consistent"])

    def test_different_input_bytes_cannot_count_as_same_input_consistency(self):
        api = self.api()
        fields = api.extract_output(self.output())
        rows = [self.row(fields), self.row(fields), self.row(fields, input_hash="changed")]
        self.assertFalse(api.case_consistency(rows)["primary_vector_consistent"])

    def test_absent_summary_is_not_evidence_of_not_run(self):
        api = self.api()
        self.assertEqual(api.observation_status(False, False, []), "unavailable")
        self.assertEqual(api.observation_status(False, False, [{"started": False}]), "not_run")
        self.assertEqual(api.observation_status(True, False, [{"started": True}]), "unavailable")

    def test_unknown_tokens_are_not_zero_or_estimated(self):
        result = self.api().observed_total([2, None, 3, True, -1], denominator=36)
        self.assertEqual(result["observed_sum"], 5)
        self.assertEqual(result["known_observations"], 2)
        self.assertEqual(result["unknown_planned_slots"], 34)
        self.assertIsNone(self.api().observed_total([None] * 36)["observed_sum"])

    def test_summary_index_detects_missing_and_duplicate_ids(self):
        api = self.api()
        rows = [{"replay_id": "B"}, {"replay_id": "A"}, {"replay_id": "A"}]
        result = api.index_summary(rows, ["A", "B", "C"])
        self.assertEqual(result["missing_ids"], ["C"])
        self.assertEqual(result["duplicate_ids"], ["A"])
        self.assertEqual(result["by_id"]["B"][0]["replay_id"], "B")

    def test_hash_disagreement_is_retained(self):
        result = self.api().hash_agreement("a" * 64, {"plan": "a" * 64, "summary": "b" * 64})
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["mismatches"], ["summary"])

    def test_unfixed_completion_expectations_remain_unfixed(self):
        fields = self.api().expected_fields({
            "scope": "supported", "decision": "clarifying", "next_action": "ask_user",
            "all_completion_met": False, "must_met": ["F01-C01"],
            "must_not_met": ["F01-C03"], "completion_results": {"F01-C03": "not_met"},
        })
        self.assertEqual(fields["F01-C03"], "not_met")
        self.assertIsNone(fields["F01-C05"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
