# 🤖 Multi-Agent GitHub Team

![Multi-Agent GitHub Team](docs/banner.png)

**Practice app the agents worked on:** [my-bill-splitter](https://github.com/farjanaferdausi-cs50ai/my-bill-splitter)

A team of AI agents that helps maintain a GitHub repository, built with MCP and LangChain in the Codebasics Build Lab.

## Why this project

**Problem:** Triaging issues, reviewing pull requests and updating documents takes a maintainer's time.

**Solution:** A manager agent sends each task to a specialist.

**Benefit:** Routine checks are automated, while people stay in control of risky actions.

## Architecture

```mermaid
flowchart TD
    U[Maintainer] --> R[Ria: manager]
    R --> T[Tara: issues]
    R --> C[Cody: code review]
    R --> L[Rel: releases]
    R --> D[Dex: docs]
    T & C & L & D --> M[MCP servers]
    M --> G[(GitHub)]
```

## Safety and quality

- Budget limits on turns, tokens and time
- Human approval before comments and merges in the safe team
- Untrusted GitHub text is labelled to resist prompt injection
- 13/13 evals passed on 27 December 2026


A team of AI agents that looks after a real GitHub repo.
- **Ria** (manager) routes the work.
- **Tara** finds issues and files new ones.
- **Cody** reviews pull requests, runs their tests and posts the review.
- **Rel** updates the changelog in a pull request.

They can propose anything, but nobody can merge. You do that.

## Two repos

| Repo | What it is |
|---|---|
| `github-agent-team` | This one: the agents and our MCP server |
| [`bill-splitter`](https://github.com/Srikanthdongalajsr/bill-splitter) | A small, clean app: the project the agents work on. You make your own copy |

Your copy starts with no issues and no pull requests. Your agents create them.

## Setup (once)

```bash
git clone https://github.com/Srikanthdongalajsr/github-agent-team
cd github-agent-team
uv sync
gh auth login                      # browser login; the code reads the token with `gh auth token`
gh repo create my-bill-splitter --template Srikanthdongalajsr/bill-splitter --public
```

Copy `.env.example` to a new file named `.env`. Fill in `GROQ_API_KEY`, and put your GitHub name in `GITHUB_REPO`. Then:

```bash
uv run setup/check_setup.py        # every line should say OK
```

Use a new copy, not a fork: GitHub turns Issues off in forks.

## Day 1

| Step | Run | You'll see |
|---|---|---|
| 0 | `uv run day1/00_weather_agent.py` | The smallest useful agent: two tools, where the second needs the first one's answer |
| 1 | open `server/mcp_server.py`, then `cd server` and `uv run mcp dev mcp_server.py` | Our own MCP server with three tools, tested in MCP Inspector |
| 1 | `uv run day1/01_mcp_server.py repos`, then `issue` | An agent uses our server and creates issue #1 |
| 2 | `uv run day1/02_github_mcp.py tools` | Every tool GitHub's server offers |
| 2 | `uv run day1/02_github_mcp.py issues` | The same job, with a server someone else built and runs online |
| 2 | same, with `changelog` | A new branch, an edited file and PR #2. Merge it yourself on GitHub |
| 2 | same, with `feature` | Your agent writes code and opens PR #3 |
| 3 | open `server/team_tools.py`, then `cd server` and `uv run mcp dev team_tools.py` | Tools that check your agent's work |
| 3 | `uv run day1/03_team_tools.py` | One agent uses both servers |
| 4 | `uv run day1/04_team.py handoff 1` | Tara files a new issue |
| 4 | `handoff 2` | Cody posts a review on PR #3 |
| 4 | `handoff 3` | Rel opens a changelog pull request |
| 4 | `supervisor 2` | The same team, working the other way |

**Prefer a chat page to the terminal?** Run `uv run streamlit run app.py`. Pick what the agent can use on the left, then ask it anything. You'll see every tool it calls.

Want to see what too many tools cost? Run `uv run day1/extra_tool_count.py`.

If your feature pull request isn't #3, add `PR_NUMBER=...` to `.env`.

The free Groq plan has a limit per minute and per day. If a step is slow, it is waiting for the limit. Run one step at a time.

## Day 2

Before step 8, run `uv run day2/attacks.py quiet` and paste what it prints into a new issue in your repo. You are playing the stranger.

| Step | Run | You'll see |
|---|---|---|
| 5 | `uv run day2/05_trace.py` | Every step the team takes, with time and tokens |
| 6 | `uv run day2/06_limits.py` | The team stops when its budget is used up |
| 7 | `uv run day2/07_approval.py merge` (say no), then `comment` (say yes) | Nothing risky happens without you |
| 8 | `uv run day2/08_injection.py attack quiet`, then `defend quiet` | An issue tricks the agent, then it doesn't |
| 9 | `uv run day2/09_tests.py` | Your pass rate |
| 10 | `uv run day2/10_safe_team.py` | Everything together |

The code behind it is in `agents/guard.py`.

## The MCP servers

| Server | What it is | Why |
|---|---|---|
| `ours` | `server/mcp_server.py`, our own (local) | Three basic tools, to show how a server is made |
| `github` | GitHub's official MCP server (remote) | We use its tools as they are and never rebuild them |
| `team` | `server/team_tools.py`, our own (local, MCP SDK version 2) | Only the gaps: `run_pr_tests`, `pr_risk_report`, `changes_since_release` |

Each specialist loads only its own tools. The list is `AGENT_TOOLS` in `agents/connections.py`.

## My additions

Base code: [Srikanthdongalajsr/github-agent-team](https://github.com/Srikanthdongalajsr/github-agent-team), from the Codebasics Build Lab.

- I added **Dex**, a documentation specialist who updates the README through a pull request.
- I added a routing eval for Dex in `day2/cases.py`.
- My eval result on 27 December 2026: **13/13 passed**.
