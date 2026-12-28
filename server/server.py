# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2,<3"]
# ///
"""DAVID X demo server: four tools an AI agent can use over MCP.

    uv run server/server.py

Every tool only reads made-up files. The rules live in rules.py, so an agent
can't talk its way around them.
"""

from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

import rules

LOOK_ONLY = ToolAnnotations(read_only_hint=True, open_world_hint=False)

mcp = MCPServer(
    "DAVID X demo",
    instructions=(
        "Start with read_ticket. If a detail is missing or conflicting, ask the technician. "
        "Never fill it in yourself. Only confirm steps the technician says are done."
    ),
)


def follow(rule, *details):
    """Run a rule. If it says no, tell the agent why."""
    try:
        return rule(*details)
    except rules.RuleError as reason:
        raise ToolError(str(reason)) from None


@mcp.tool(annotations=LOOK_ONLY)
def read_ticket(ticket_id: str) -> dict[str, Any]:
    """Read one ticket. Lists what it says, what's missing, and what conflicts."""
    return follow(rules.read_ticket, ticket_id)


@mcp.tool(annotations=LOOK_ONLY)
def find_runbook(task: str, model: str) -> dict[str, Any]:
    """Find the approved runbook for this exact task and server model."""
    return follow(rules.find_runbook, task, model)


@mcp.tool(annotations=LOOK_ONLY)
def build_checklist(ticket_id: str, answers: dict[str, str] | None = None) -> dict[str, Any]:
    """Get the runbook's steps for a ticket. Gives none until every detail is filled in.

    answers: details the technician gave you, such as {"drive_slot": "3"}. Never your own guess.
    """
    return follow(rules.build_checklist, ticket_id, answers)


@mcp.tool(annotations=LOOK_ONLY)
def draft_notes(
    ticket_id: str, confirmed_steps: list[int], answers: dict[str, str] | None = None
) -> dict[str, Any]:
    """Draft ticket notes from the steps the technician confirmed. This doesn't save or send them."""
    return follow(rules.draft_notes, ticket_id, confirmed_steps, answers)


if __name__ == "__main__":
    mcp.run()
