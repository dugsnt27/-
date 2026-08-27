import unittest

from phase_agent import MineralPhaseAgent


class MineralPhaseAgentTests(unittest.TestCase):
    def setUp(self):
        self.agent = MineralPhaseAgent()

    def test_validate_input_requires_fields_and_unit(self):
        with self.assertRaises(ValueError):
            self.agent.validate_input({"unit": "wt%"})

        with self.assertRaises(ValueError):
            self.agent.validate_input(
                {
                    "element_composition": {"Fe": 50.0},
                    "sample_type": "철광석",
                    "process_info": "소결",
                }
            )

    def test_select_phases_respects_user_exclusion(self):
        selected = self.agent.select_phases(
            include=["Hematite", "Magnetite", "Quartz"],
            exclude=["Quartz"],
        )
        names = [p.name for p in selected]
        self.assertEqual(names, ["Hematite", "Magnetite"])

    def test_quantify_iteratively_removes_below_threshold(self):
        selected = self.agent.select_phases(
            include=["Hematite", "Magnetite", "Quartz"],
            exclude=[],
        )
        result = self.agent.quantify(
            composition={"Fe": 69.94, "O": 30.06, "Si": 0.01},
            selected=selected,
            threshold=1.0,
            tolerances={"Fe": 5.0, "O": 5.0, "Si": 1.0},
            enforce_sum_100=True,
        )

        self.assertIn("Hematite", result["final"])
        self.assertNotIn("Quartz", result["final"])
        self.assertTrue(any(r["phase"] == "Quartz" for r in result["removed"]))


if __name__ == "__main__":
    unittest.main()
