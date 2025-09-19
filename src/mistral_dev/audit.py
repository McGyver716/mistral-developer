from typing import Dict, List
from .schemas import ExecutionResult, Task

def simple_audit(task: Task, result: ExecutionResult) -> Dict:
    acceptance_met = result.tests_passed and not result.issues
    defects: List[str] = []
    if not result.tests_passed:
        defects.append("pytest failed")
    audit = {
        "task_id": task.id,
        "acceptance_met": acceptance_met,
        "defects": defects,
        "followups": [] if acceptance_met else ["fix tests", "simplify patch"],
        "security_flags": [],
        "promote": acceptance_met,
    }
    return audit
