import json
from .schemas import Task, Plan, ExecutionProposal, CodePatch, ShellAction
from .config import settings

PROPOSAL_PROMPT = """You are Claude Executor.
Propose ONLY unified-diff patches and safe shell actions. No file writes yourself.
Keep patches small and idempotent. Return JSON ExecutionProposal."""

def propose_changes(task: Task, plan: Plan) -> ExecutionProposal:
    # Offline-safe seed: create a trivial example proposal user can inspect.
    # Real Claude API call can replace this logic.
    notes = "Seed proposal; replace via Claude API integration."
    patches = []

    # Example: create src/app.py and tests/test_app.py if requested
    if any("app.py" in a for a in task.artifacts):
        # Minimal unified diff that adds new file
        diff_app = """--- /dev/null
+++ b/src/app.py
@@ -0,0 +1,2 @@
+def hello() -> str:
+    return "hello"
"""
        diff_test = """--- /dev/null
+++ b/tests/test_app.py
@@ -0,0 +1,4 @@
+from src.app import hello
+
+def test_hello():
+    assert hello() == "hello"
"""
        patches = [
            CodePatch(file_path="src/app.py", diff_unified=diff_app),
            CodePatch(file_path="tests/test_app.py", diff_unified=diff_test),
        ]

    shell = [ShellAction(command="pytest -q", timeout_s=120, expect_changes=False)]
    return ExecutionProposal(task_id=task.id, patches=patches, shell=shell, notes=notes)
