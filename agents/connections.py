"""How every agent connects to its tools.

Two MCP servers:
  github  GitHub's official server (remote, Streamable HTTP). We USE it and never rebuild its tools.
  team    our own server (in the server folder, stdio). Only the tools GitHub's server doesn't have.

Least privilege: each agent gets its own GitHub connection that loads ONLY its tools
(X-MCP-Tools). The server removes every other tool. They can propose changes (issues,
comments, branches, pull requests), but nobody has the merge tool.
"""
from langchain_mcp_adapters.client import MultiServerMCPClient

from .config import GITHUB_MCP_URL, ROOT, github_token

# Which tools each specialist may use. Names are the real ones from each server.
AGENT_TOOLS = {
    "tara": {  # triage: finds issues and creates new ones
        "github": ["list_issues", "issue_read", "search_issues", "issue_write"],
        "team": [],  # GitHub's search_issues already finds similar issues, so nothing to build
    },
    "cody": {  # code review: reads pull requests and comments on them
        "github": ["list_pull_requests", "pull_request_read", "get_file_contents", "add_issue_comment"],
        "team": ["pr_risk_report", "run_pr_tests"],
    },
    "rel": {  # releases: updates the changelog in a pull request
        "github": ["get_file_contents", "create_branch", "create_or_update_file", "create_pull_request"],
        "team": ["changes_since_release"],
    },
    "dex": {  # docs: updates the README in a pull request
        "github": ["get_file_contents", "create_branch", "create_or_update_file", "create_pull_request"],
        "team": [],
    },
}


def github_connection(tools: list[str] | None = None, toolsets: str | None = None, readonly: bool = True) -> dict:
    """A connection to GitHub's MCP server. Pass `tools` or `toolsets` to load only what you need.
    e.g. tools=["list_issues", "issue_write"] or toolsets="default" or toolsets="default,search". The server
    removes every other tool. If you pass `readonly=True`, the server will reject any write attempts (like creating a branch or opening a pull request).

    result:
    {
        "transport": "streamable_http",
        "url": "https://api.githubcopilot.com/mcp/",
        "headers": {
        "Authorization": "Bearer <your login>",
        "X-MCP-Tools": "list_issues,issue_write"
        }
    }
    """
    headers = {"Authorization": f"Bearer {github_token()}"}
    if tools:
        headers["X-MCP-Tools"] = ",".join(tools)
    if toolsets:
        # for toolsets: https://github.com/github/github-mcp-server#available-toolsets
        headers["X-MCP-Toolsets"] = toolsets
    if readonly:
        headers["X-MCP-Readonly"] = "true"
    return {"transport": "streamable_http", "url": GITHUB_MCP_URL, "headers": headers}


def our_server(file: str) -> dict:
    """A connection to a server in the server folder. The client starts it as a child process (stdio).
    
    eg: our_server("team_tools.py")  # the server has its own project, so it can use MCP SDK version 2

    example result:
    {
        "transport": "stdio",
        "command": "uv",
        "args": ["run", "--quiet", "--project", "/path/to/server", "python", "/path/to/server/team_tools.py"],
        "cwd": "/path/to/workshop",
    }
    """
    path = ROOT / "server" / file
    return {
        "transport": "stdio",
        "command": "uv",  # the server has its own project, so it can use MCP SDK version 2
        "args": ["run", "--quiet", "--project", str(ROOT / "server"), "python", str(path)],
        "cwd": str(ROOT),
    }


def team_connection() -> dict:
    """The extra tools our team needs."""
    return our_server("team_tools.py")


async def tools_for(agent: str) -> list:
    """Load one specialist's tools from both servers."""
    allowed = AGENT_TOOLS[agent]
    client = MultiServerMCPClient({
        "github": github_connection(tools=allowed["github"], readonly=False),
        "team": team_connection(),
    })
    github_tools = await client.get_tools(server_name="github")
    team_tools = [t for t in await client.get_tools(server_name="team") if t.name in allowed["team"]]
    return github_tools + team_tools
