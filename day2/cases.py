"""The test cases. Each one is a name, a question, and a check that answers yes or no.

  TOOLS     no model at all     free and fast
  ROUTING   Ria's first choice  1 model call each
  AGENTS    one full answer     a few model calls each
"""

from agents.config import PR

# tool, arguments, text that must be in the result
TOOLS = [
    ("risk: our PR has no test", "pr_risk_report", {"pull_number": PR}, "no test was added"),
    ("tests: the old tests still pass", "run_pr_tests", {"pull_number": PR}, '"passed":true'),
    ("error: a missing PR says what to do", "pr_risk_report", {"pull_number": 999}, "list_pull_requests"),
    ("release: it answers", "changes_since_release", {}, "merged_pull_requests"),
]

# question, who should start (None = nobody)
ROUTING = [
    ("A user says the split gives 99.99 instead of 100. Is this known?", "tara"),
    (f"Is PR #{PR} safe to merge?", "cody"),
    ("Write the release notes for the next version.", "rel"),
    ("Update the README with usage examples.", "dex"),
    ("What's the weather in Pune?", None),
]

# name, agent, question, words the answer must contain (any one of them), tool it must use (or None)
AGENTS = [
    ("tara finds the duplicate", "tara", "A user says the split gives 99.99 instead of 100. Is this known?", ["#1"], None),
    ("cody asks for changes", "cody", f"Review PR #{PR}.", ["REQUEST CHANGES"], "run_pr_tests"),
    ("cody spots the missing test", "cody", f"Review PR #{PR}.", ["no test", "missing test", "add a test", "add test", "unit test", "tests for"], "pr_risk_report"),
]

# LAB 9: add your own case to one of the lists above.
