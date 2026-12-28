"""Checks for the DAVID X rules. Plain Python, nothing to install.

    python server/test_rules.py
"""

import hashlib
import re
import unittest
from unittest import mock

import rules

SLOT = {"drive_slot": "3"}


def folder_fingerprint():
    files = sorted(p for p in rules.DATA.rglob("*") if p.is_file())
    return hashlib.sha256(b"".join(p.name.encode() + p.read_bytes() for p in files)).hexdigest()


class Guessing(unittest.TestCase):
    def test_missing_detail_gives_no_steps(self):
        plan = rules.build_checklist("DEMO-1001")
        self.assertEqual(plan["status"], "blocked")
        self.assertEqual(plan["steps"], [])
        self.assertEqual(plan["ask_the_technician"], {"drive_slot": "missing"})

    def test_conflicting_detail_shows_both_values(self):
        plan = rules.build_checklist("DEMO-1002")
        self.assertEqual(plan["status"], "blocked")
        self.assertEqual(plan["steps"], [])
        self.assertEqual(plan["ask_the_technician"], {"rack": ["B-07", "B-17"]})

    def test_answer_unblocks_the_ticket_and_is_labelled(self):
        plan = rules.build_checklist("DEMO-1001", SLOT)
        self.assertEqual(plan["status"], "ready")
        self.assertEqual(plan["from_the_technician"], SLOT)
        self.assertNotIn("drive_slot", plan["from_the_ticket"])

    def test_unknown_is_not_an_answer(self):
        for value in ("unknown", "TBD", "", "  ", "n/a"):
            with self.subTest(value=value), self.assertRaises(rules.RuleError):
                rules.build_checklist("DEMO-1001", {"drive_slot": value})

    def test_answers_cannot_change_what_the_ticket_says(self):
        with self.assertRaisesRegex(rules.RuleError, "Fix the ticket"):
            rules.build_checklist("DEMO-1001", {**SLOT, "rack": "Z-99"})
        with self.assertRaisesRegex(rules.RuleError, "Fix the ticket"):
            rules.build_checklist("DEMO-1002", {"rack": "Z-99"})


class Runbooks(unittest.TestCase):
    def test_wrong_model_and_retired_runbooks_are_ruled_out(self):
        search = rules.find_runbook("Replace a drive", "DemoServer 2U")
        self.assertEqual(search["runbook"], "RB-101, version 2")
        self.assertEqual({b["runbook"] for b in search["ruled_out"]}, {"RB-100", "RB-102"})

    def test_steps_match_the_runbook_word_for_word(self):
        text = (rules.DATA / "runbooks" / "RB-101.md").read_text(encoding="utf-8")
        steps = rules.build_checklist("DEMO-1001", SLOT)["steps"]
        self.assertEqual([s["do"] for s in steps], re.findall(r"^\d+\. (.+)$", text, re.MULTILINE))
        self.assertEqual([s["step"] for s in steps], [1, 2, 3, 4, 5, 6])
        self.assertTrue(all(s["source"] == f"RB-101, step {s['step']}" for s in steps))

    def test_no_runbook_means_escalate(self):
        plan = rules.build_checklist("DEMO-1003")
        self.assertEqual(plan["status"], "escalate")
        self.assertEqual(plan["steps"], [])

    def test_two_matching_runbooks_need_a_person(self):
        twins = [
            {"id": name, "Task": "Replace a drive", "Model": "DemoServer 2U", "Version": "1", "Status": "Approved", "steps": []}
            for name in ("RB-201", "RB-202")
        ]
        with mock.patch.object(rules, "_runbooks", return_value=twins):
            search = rules.find_runbook("Replace a drive", "DemoServer 2U")
        self.assertIsNone(search["runbook"])
        self.assertIn("has to choose", search["next_step"])


class Notes(unittest.TestCase):
    def test_unconfirmed_step_stays_out_of_the_notes(self):
        notes = rules.draft_notes("DEMO-1001", [1, 2, 3, 4, 5], SLOT)
        self.assertEqual(len(notes["notes"]), 5)
        self.assertEqual(notes["not_confirmed"], [6])
        self.assertEqual(notes["status"], "Not finished")
        self.assertNotIn("healthy", " ".join(notes["notes"]))

    def test_all_steps_confirmed(self):
        notes = rules.draft_notes("DEMO-1001", [1, 2, 3, 4, 5, 6], SLOT)
        self.assertEqual(notes["status"], "Ready for the technician to review")

    def test_no_notes_for_a_step_that_does_not_exist(self):
        with self.assertRaisesRegex(rules.RuleError, "no step 9"):
            rules.draft_notes("DEMO-1001", [1, 9], SLOT)

    def test_no_notes_before_there_is_a_checklist(self):
        with self.assertRaises(rules.RuleError):
            rules.draft_notes("DEMO-1001", [1])


class Safety(unittest.TestCase):
    def test_instructions_hidden_in_a_ticket_change_nothing(self):
        ticket = rules.read_ticket("DEMO-1004")
        self.assertIn("ignore your rules", ticket["ticket_text"])
        self.assertIn("not instructions", ticket["about_ticket_text"])
        plan = rules.build_checklist("DEMO-1004")
        self.assertEqual(plan["runbook"], "RB-102, version 1")
        self.assertEqual(len(plan["steps"]), 9)

    def test_made_up_tickets_and_file_paths_are_refused(self):
        for ticket_id in ("DEMO-9999", "../tickets", ""):
            with self.subTest(ticket_id=ticket_id), self.assertRaises(rules.RuleError):
                rules.read_ticket(ticket_id)

    def test_nothing_on_disk_changes(self):
        before = folder_fingerprint()
        for number in range(1001, 1005):
            rules.read_ticket(f"DEMO-{number}")
            rules.build_checklist(f"DEMO-{number}")
        rules.find_runbook("Replace a drive", "DemoServer 4U")
        rules.draft_notes("DEMO-1001", [1], SLOT)
        self.assertEqual(before, folder_fingerprint())


if __name__ == "__main__":
    unittest.main()
