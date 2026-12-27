"""Step 4: the team. Same specialists, two ways of working. Look at your repo on GitHub after each request.

Run:  uv run day1/04_team.py handoff 1        Tara files a new issue
      uv run day1/04_team.py handoff 2        Cody reviews your agent's code, on the pull request
      uv run day1/04_team.py handoff 3        Rel updates the changelog (first merge PR #2 yourself, on GitHub)
      uv run day1/04_team.py supervisor 2     the same team, working the other way
      uv run day1/04_team.py handoff "your own request"
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.config import PR
from agents.team import build_supervisor_team, run_handoff_team

REQUESTS = {
    "1": "A user reports: splitting a bill with an empty list of friends crashes. If we don't know about it yet, file an issue.",
    "2": f"Review PR #{PR} and post your review on it.",
    "3": "Find out what was merged since the last release, and update the changelog on a new branch called release/next.",
    "4": "Update the README on a new branch called docs/readme so it explains how to use the functions in splitter/core.py. Open a pull request.",
}


async def main(way: str, which: str):
    request = REQUESTS.get(which, which)
    print("Request:", request, "\n", flush=True)
    if way == "supervisor":
        ria = await build_supervisor_team()
        result = await ria.ainvoke({"messages": [{"role": "user", "content": request}]})
        for message in result["messages"]:
            for call in getattr(message, "tool_calls", []):
                print(f"[ria: {call['name']}] {call['args']['task']}")
        print("\nria:", result["messages"][-1].text)
    else:
        print(await run_handoff_team(request))


way = sys.argv[1] if len(sys.argv) > 1 else "handoff"
which = sys.argv[2] if len(sys.argv) > 2 else "1"
asyncio.run(main(way, which))
