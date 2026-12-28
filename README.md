# 🤖 **DAVID X: AI Agents for Data Center Tickets**

A team of small AI agents that gets a data center ticket ready to work. Each one has a single job, and the technician stays in charge.

> **🚧 Project status:** My design, plus a small demo with made-up data. The demo's rules pass all 16 of their checks. I haven't connected the agents to Copilot yet, and none of this has been used on real equipment.

---

## 📜 Introduction

Before I work on a server, I read the ticket, spot what's missing, and find the runbook for that exact model. Afterward, I write up what I did. If I guess at any of that, I could pull the wrong part.

I started with one agent, D.A.V.I.D., built in Microsoft 365 Copilot Agent Builder. It works from approved runbooks and says when to escalate. **DAVID X is my design for what comes next.** Instead of one agent with a long list of instructions, each agent gets one job and one tool.

### Objectives
- Point out what's missing or doesn't match.
- Find the approved runbook for that exact model.
- Turn it into a checklist without changing the steps.
- Draft notes from what the technician confirmed.
- Never guess.

---

## 🏗️ How a ticket moves

```mermaid
flowchart TD
    A["📥 Intake<br/>reads the ticket"] -->|"🙋 I fill in the blanks"| B["📚 Runbook<br/>finds the right guide"]
    B -->|"🙋 I confirm it"| C["✅ Planner<br/>builds the checklist"]
    B -->|"None approved"| E["📣 Escalate"]
    C -->|"🙋 I do the work"| D["📝 Documentation<br/>drafts the notes"]
    D -->|"🙋 I review them"| F["📤 I submit the notes"]
```

There's a person between every step. The 🧭 **Orchestrator** passes the work from one agent to the next.

---

## 👥 The agents

| Agent | Its one job | The one tool it gets | What the technician does |
|---|---|---|---|
| 🧭 [**Orchestrator**](.github/agents/david-x.agent.md) | Passes the work along | None | Answers its questions |
| 📥 [**Intake**](.github/agents/intake.agent.md) | Reads the ticket | `read_ticket` | Fills in what's missing |
| 📚 [**Runbook**](.github/agents/runbook.agent.md) | Finds the approved runbook | `find_runbook` | Confirms it's the right one |
| ✅ [**Planner**](.github/agents/planner.agent.md) | Builds the checklist | `build_checklist` | Does the work |
| 📝 [**Documentation**](.github/agents/documentation.agent.md) | Drafts the notes | `draft_notes` | Reviews and submits them |

**Designed for later:** Parts (reads labels), Evidence (checks proof that the fix worked), and Knowledge (finds past fixes and who to ask). I'd also like notes in English and Spanish.

---

## 🔌 Where MCP comes in

**MCP (Model Context Protocol)** is a standard way to give AI agents tools, a bit like USB for AI. I build a tool once, and any app that supports MCP can use it, including Copilot.

I put the rules in the tools, not just in the agents' instructions. An AI can ignore an instruction. It can't get steps out of a tool that won't give them.

| Rule | How the tool enforces it |
|---|---|
| Don't guess | Gives no steps until every detail is filled in |
| Use the right runbook | Rules out other models and retired versions, and says why |
| Keep the steps as written | Copies them word for word, each with its source |
| Write only what happened | Leaves out any step the technician didn't confirm |
| Look, don't touch | Only reads files, so it can't change a ticket or a server |

---

## 🎬 One ticket, start to finish

This ticket says to replace a drive, but not which slot. Here's what the demo does, shortened:

```text
1. Intake reads DEMO-1001
   model: DemoServer 2U
   drive slot: MISSING

2. Planner asks for a checklist
   Status: blocked. Steps given: 0

3. The technician checks and answers: slot 3

4. Runbook looks for the right guide
   Use RB-101, version 2
   Not RB-100. It's retired.
   Not RB-102. It's for the DemoServer 4U.

5. Planner asks again, with the answer
   (six steps, straight from the runbook)

6. The technician does the work and confirms steps 1 to 5

7. Documentation drafts the notes
   Not confirmed: step 6
   Status: Not finished
```

👉 [**Set it up yourself**](RUNBOOK.md)

---

## ⚠️ What it can't do yet

- **It can't tell who answered.** The AI could make up a slot number and pass it along as mine. For now, I check what it sends to each tool. Next, I'd have the tool ask me directly, which MCP calls *elicitation*.
- **It can't stop the AI from writing its own steps.** Steps from a runbook always show their source, so a step without one didn't come from a runbook.
- **It trusts the runbook.** If the runbook is wrong, the checklist is too.
- **It's small.** The demo has four tickets, and an approved runbook for only one kind of job.

---

## 📂 What's in here

| Item | What it is |
|---|---|
| 📘 [Runbook](RUNBOOK.md) | Run the demo, then connect it to Copilot in VS Code |
| 🤖 [Agents](.github/agents) | Instructions for all five agents |
| 🔌 [MCP server](server/server.py) | The four tools |
| 📏 [Rules](server/rules.py) | What the tools will and won't do |
| ✔️ [Checks](server/test_rules.py) | 16 tests, including a ticket that tries to trick the AI |
| 🎫 [Made-up data](server/data) | Four tickets and three runbooks |

---

## 🔒 About the data

The tickets, server models, and runbooks are all made up. There are no real tickets, procedures, locations, internal tools, or people in this repo.

This is a personal portfolio project, shared as is. It isn't a Microsoft product.
