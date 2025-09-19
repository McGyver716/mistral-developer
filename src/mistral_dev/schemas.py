from pydantic import BaseModel, Field
from typing import List, Literal, Optional, Dict

Role = Literal["strategist", "executor", "auditor", "router"]

class CodePatch(BaseModel):
    file_path: str
    diff_unified: str

class ShellAction(BaseModel):
    command: str
    cwd: Optional[str] = None
    timeout_s: int = 600
    expect_changes: bool = True

class Task(BaseModel):
    id: str
    goal: str
    acceptance: List[str]
    constraints: List[str] = []
    artifacts: List[str] = []
    steps_hint: List[str] = []
    risk_flags: List[str] = []
    mode: Literal["plan","implement","test","refactor"] = "plan"
    allow_shell: bool = False
    allow_file_write: bool = True

class Plan(BaseModel):
    task_id: str
    steps: List[str]
    risks: List[str]
    test_plan: List[str]

class ExecutionProposal(BaseModel):
    task_id: str
    patches: List[CodePatch] = []
    shell: List[ShellAction] = []
    notes: str = ""

class ExecutionResult(BaseModel):
    task_id: str
    applied_patches: List[CodePatch]
    shell_logs: Dict[str, str]
    tests_passed: bool
    issues: List[str] = []
