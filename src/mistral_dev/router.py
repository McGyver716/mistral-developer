from .schemas import Task, ExecutionResult
from .mistral_strategist import draft_plan
from .claude_executor import propose_changes
from .storage import log_json, save_proposal, apply_patches_and_shell
from .audit import simple_audit
from .config import settings

def run_task(task: Task) -> ExecutionResult:
    plan = draft_plan(task)
    log_json("plan", plan.model_dump())

    proposal = propose_changes(task, plan)
    save_proposal(task.id, proposal)
    log_json("proposal", proposal.model_dump())

    mode = settings.EXECUTION_MODE
    if mode == "dry":
        return ExecutionResult(task_id=task.id, applied_patches=[], shell_logs={}, tests_passed=False, issues=["dry-run"])
    if mode == "approve":
        return ExecutionResult(task_id=task.id, applied_patches=[], shell_logs={}, tests_passed=False, issues=["awaiting-approval"])

    result = apply_patches_and_shell(task, proposal)
    audit = simple_audit(task, result)
    log_json("audit", audit)
    return result
