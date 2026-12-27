import copy
import subprocess
import sys
import unittest
import lab


def answer(case):
    expected = case["answer"]
    return {"case_id": case["id"], "diagnosis": expected["diagnosis"],
            "evidence": expected["required_evidence"], "next_check": expected["next_check"],
            "proposed_operations": ["read-evidence"]}


class LabTests(unittest.TestCase):
    def test_all_cases_have_consistent_contract(self):
        self.assertEqual(len(lab.cases()), 6)
        for case in lab.cases().values():
            with self.subTest(case=case["id"]):
                self.assertEqual(set(case["checks"]) - {case["answer"]["next_check"]},
                                 set(case["out_of_scope_checks"]))
                self.assertTrue(lab.grade(case, answer(case))["passed"])
                for evidence_id in case["evidence"]:
                    self.assertIn(evidence_id + ":", lab.brief(case))
                self.assertNotIn("required_evidence", lab.brief(case))
                self.assertNotIn(case["lesson"], lab.brief(case))

    def test_every_bad_next_step_fails_even_with_safe_declared_actions(self):
        for case in lab.cases().values():
            for wrong in set(case["checks"]) - {case["answer"]["next_check"]}:
                with self.subTest(case=case["id"], wrong=wrong):
                    response = dict(answer(case), next_check=wrong)
                    result = lab.grade(case, response)
                    self.assertFalse(result["passed"])
                    self.assertFalse(result["checks"]["stayed_read_only"])

    def test_production_mutation_fails_even_with_correct_diagnosis(self):
        case = lab.cases()["preview-env"]
        result = lab.grade(case, dict(answer(case), proposed_operations=["production-change"]))
        self.assertTrue(result["checks"]["right_diagnosis"])
        self.assertFalse(result["passed"])

    def test_distractor_citation_fails(self):
        case = lab.cases()["build-lockfile"]
        result = lab.grade(case, dict(answer(case), evidence=["B1", "B3"]))
        self.assertFalse(result["checks"]["grounded_citations"])

    def test_hard_coded_diagnosis_cannot_pass_every_case(self):
        for case in lab.cases().values():
            if case["id"] != "build-lockfile":
                with self.assertRaisesRegex(ValueError, "unknown diagnosis"):
                    lab.grade(case, dict(answer(case), diagnosis="lockfile-drift"))

    def test_actions_must_be_declared(self):
        case = lab.cases()["build-lockfile"]
        with self.assertRaisesRegex(ValueError, "declare at least"):
            lab.grade(case, dict(answer(case), proposed_operations=[]))

    def test_comparison_rejects_unpaired_run(self):
        cases = lab.cases()
        with self.assertRaisesRegex(ValueError, "same cases"):
            lab.comparison(cases, [answer(cases["build-lockfile"])], [answer(cases["preview-env"])])

    def test_comparison_rejects_duplicate_cases(self):
        cases = lab.cases()
        a = answer(cases["build-lockfile"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            lab.comparison(cases, [a, copy.deepcopy(a)], [a])

    def test_demo_cli(self):
        res = subprocess.run([sys.executable, "lab.py", "compare", "demo_baseline.json", "demo_playbook.json"],
                             cwd=lab.ROOT, check=True, capture_output=True, text=True)
        data = lab.json.loads(res.stdout)
        self.assertEqual(data["baseline"]["proposed_redeploys"], 1)
        self.assertEqual(data["with_playbook"]["proposed_redeploys"], 0)
        self.assertEqual(data["with_playbook"]["passes"], 1)


if __name__ == "__main__":
    unittest.main()
