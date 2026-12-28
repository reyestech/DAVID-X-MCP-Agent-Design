"""Take one made-up ticket from start to finish. No AI, nothing to install.

    python server/demo.py
"""

import rules

TICKET = "DEMO-1001"


def words(name):
    return name.replace("_", " ")


print(f"1. Intake reads {TICKET}")
ticket = rules.read_ticket(TICKET)
for name, value in ticket["found"].items():
    print(f"   {words(name)}: {value}")
for name in ticket["missing"]:
    print(f"   {words(name)}: MISSING")

print("\n2. Planner asks for a checklist")
plan = rules.build_checklist(TICKET)
print(f"   Status: {plan['status']}. Steps given: {len(plan['steps'])}")
print(f"   Ask the technician for: {', '.join(words(n) for n in plan['ask_the_technician'])}")

print("\n3. The technician checks and answers: slot 3")
answers = {"drive_slot": "3"}

print("\n4. Runbook looks for the right guide")
search = rules.find_runbook(ticket["task"], ticket["found"]["model"])
print(f"   Use {search['runbook']}")
for book in search["ruled_out"]:
    print(f"   Not {book['runbook']}. {book['why']}")

print("\n5. Planner asks again, with the answer")
plan = rules.build_checklist(TICKET, answers)
for step in plan["steps"]:
    print(f"   {step['step']}. {step['do']}")
    if "stop_if" in step:
        print(f"      Stop if {step['stop_if']}")

print("\n6. The technician does the work and confirms steps 1 to 5")

print("\n7. Documentation drafts the notes")
notes = rules.draft_notes(TICKET, [1, 2, 3, 4, 5], answers)
for line in notes["notes"]:
    print(f"   - {line}")
print(f"   Not confirmed: step {', '.join(str(n) for n in notes['not_confirmed'])}")
print(f"   Status: {notes['status']}")
