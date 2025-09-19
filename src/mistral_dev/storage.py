import json, os, tempfile, subprocess, pathlib, time
from typing import Any, Dict, List
from .schemas import CodePatch, ExecutionProposal, ExecutionResult, Task
from .config import settings

LOG_DIR = ".mistral_dev/logs"
PROPOSALS_DIR = ".mistral_dev/proposals"

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(PROPOSALS_DIR, exist_ok=True)
os.makedirs(settings.SANDBOX_ROOT, exist_ok=True)

def _ts() -> str:
    return time.strftime("%Y%m%d-%H%M%S")

def log_json(tag: str, data: Dict[str, Any]) -> None:
    path = os.path.join(LOG_DIR, f"{_ts()}_{tag}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def save_proposal(task_id: str, proposal: ExecutionProposal) -> str:
    path = os.path.join(PROPOSALS_DIR, f"{task_id}.json")
    with open(path, "w") as f:
        json.dump(proposal.model_dump(), f, indent=2)
    return path

def _git(cmd: List[str]) -> str:
    return subprocess.check_output(["git", *cmd], text=True).strip()

def apply_patches_and_shell(task: Task, proposal: ExecutionProposal) -> ExecutionResult:
    shell_logs: Dict[str,str] = {}
    pre_sha = ""
    try:
        # ensure git repo
        if not (pathlib.Path(".")/".git").exists():
            subprocess.check_call(["git","init","-q"])
            subprocess.check_call(["git","add","-A"])
            subprocess.check_call(["git","commit","-qm","bootstrap"])

        pre_sha = _git(["rev-parse","HEAD"])

        # apply patches
        for p in proposal.patches:
            with tempfile.NamedTemporaryFile("w", delete=False) as tf:
                tf.write(p.diff_unified)
                tmp = tf.name
            subprocess.check_call(["git","apply","--whitespace=nowarn", tmp])
            os.unlink(tmp)

        # run shell actions (sandbox cwd default)
        for i, act in enumerate(proposal.shell):
            cwd = act.cwd or settings.SANDBOX_ROOT
            proc = subprocess.Popen(act.command, shell=True, cwd=cwd,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                out, _ = proc.communicate(timeout=act.timeout_s)
            except subprocess.TimeoutExpired:
                proc.kill()
                out = f"TIMEOUT after {act.timeout_s}s"
            shell_logs[f"{i}:{act.command}"] = out

        # commit changes
        subprocess.check_call(["git","add","-A"])
        subprocess.check_call(["git","commit","-qm", f"apply task {task.id}"])

        # test
        ok = True
        try:
            out = subprocess.check_output(["pytest","-q"], text=True, stderr=subprocess.STDOUT)
            shell_logs["pytest"] = out
        except subprocess.CalledProcessError as e:
            ok = False
            shell_logs["pytest"] = e.output

        if not ok:
            subprocess.check_call(["git","reset","--hard", pre_sha])

        applied = proposal.patches if ok else []
        return ExecutionResult(task_id=task.id, applied_patches=applied, shell_logs=shell_logs, tests_passed=ok)
    except Exception as e:
        if pre_sha:
            subprocess.call(["git","reset","--hard", pre_sha])
        return ExecutionResult(task_id=task.id, applied_patches=[], shell_logs={**shell_logs, "exception": str(e)}, tests_passed=False, issues=["exception"])
