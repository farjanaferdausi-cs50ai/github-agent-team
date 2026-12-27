"""Our team: Ria the manager, and three specialists. They can work together in two ways.

  build_supervisor_team()   Ria asks a specialist, gets the answer back, and replies to you
  run_handoff_team()        an agent passes the work on, and the last one replies to you
"""
from langchain.agents import create_agent
from langchain.messages import ToolMessage
from langchain.tools import tool

from .config import github_repo, llm
from .connections import tools_for

# What each specialist does. The manager reads this to choose the right one.
JOBS = {
    "tara": "Sorts issues: finds duplicates, suggests a label and priority, files new issues.",
    "cody": "Reviews pull requests: runs the tests, says APPROVE or REQUEST CHANGES, and why.",
    "rel": "Looks after releases: writes release notes, updates the changelog.",
    "dex": "Writes documentation: keeps the README up to date in a pull request.",
}

# How each specialist should work.
INSTRUCTIONS = {
    "tara": "Before you file an issue, check with search_issues that it isn't already known. "
            "Use the labels bug, feature or docs, and the priority high, medium or low.",
    "cody": "Call pr_risk_report, read the diff with pull_request_read (method get_diff), and call run_pr_tests. "
            "Failing tests, or new code without a test, means REQUEST CHANGES. Always give your reasons. "
            "Only if asked to post the review, add it once with add_issue_comment.",
    "rel": "Use changes_since_release to see what was merged. To update the changelog: create a branch, read CHANGELOG.md, "
           "send back the whole file with your notes added, and open a pull request.",
    "dex": "Read README.md and splitter/core.py. Describe only functions that exist in the code. "
           "Create a branch, send back the whole README.md, and open a pull request. Never change code.",
}

MANAGER = "You are Ria, the manager of a small GitHub team. You never do the work yourself. "


def instructions(name: str) -> str:
    owner, repo = github_repo()
    return (f"You are {name.title()}. {JOBS[name]} {INSTRUCTIONS[name]} Do only your own job. "
            f"The GitHub repo is owner='{owner}', repo='{repo}'. If a tool fails, say so. Never guess.")


async def build_specialists(middleware=(), handoffs=False) -> dict:
    team = {}
    for name in JOBS:
        tools = await tools_for(name)
        if handoffs:
            tools += [handoff_tool(other) for other in JOBS if other != name]
        team[name] = create_agent(llm(), tools, system_prompt=instructions(name), name=name, middleware=middleware)
    return team


# ---------- Way 1: supervisor. Each specialist becomes a tool for Ria.

def agent_as_tool(name: str, agent):
    @tool(f"ask_{name}", description=JOBS[name])
    async def ask(task: str) -> str:
        result = await agent.ainvoke({"messages": [{"role": "user", "content": task}]})
        return result["messages"][-1].text

    return ask


async def build_supervisor_team(middleware=(), replace=None, checkpointer=None):
    team = await build_specialists(middleware) | (replace or {})  # Day 2 replaces Rel with one who asks first
    return create_agent(
        llm(), [agent_as_tool(name, agent) for name, agent in team.items()],
        system_prompt=MANAGER + "Ask the right specialist, one at a time. They see only what you write, "
                                "so include every fact. Then give one short answer, with the reasons.",
        name="ria", middleware=middleware, checkpointer=checkpointer)


# ---------- Way 2: handoff. An agent passes the work on, with notes.

def handoff_tool(to: str):
    @tool(f"transfer_to_{to}", return_direct=True, description=f"Hand the work to {to}. {JOBS[to]}")
    def transfer(goal: str, notes: str) -> str:
        return f"Goal: {goal}\nNotes: {notes}"

    return transfer


def build_router(middleware=()):
    """Ria, when she only decides who starts."""
    return create_agent(
        llm(), [handoff_tool(name) for name in JOBS],
        system_prompt=MANAGER + "Hand the request to the one specialist who should start. "
                                "If it has nothing to do with the repo, answer briefly yourself.",
        name="ria", middleware=middleware)


async def run_handoff_team(request: str, max_handoffs: int = 4) -> str:
    team = {"ria": build_router(), **await build_specialists(handoffs=True)}
    who, ticket = "ria", ""

    for _ in range(max_handoffs + 1):
        result = await team[who].ainvoke({"messages": [{"role": "user", "content": f"Request: {request}\n{ticket}"}]})
        last = result["messages"][-1]
        if not isinstance(last, ToolMessage):  # no handoff: this is the final answer
            return f"{who}: {last.text}"

        next_one = last.name.removeprefix("transfer_to_")
        print(f"[{who} -> {next_one}]\n{last.text}\n", flush=True)
        who, ticket = next_one, f"Handoff from {who}.\n{last.text}"

    return "Stopped: too many handoffs."
