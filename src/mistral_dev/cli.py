import json, uuid, os
import typer
from rich import print
from typing import Optional, List
from .schemas import Task
from .router import run_task
from .config import settings

app = typer.Typer(help="Mistral Developer CLI")

TASKS_FILE = ".mistral_dev/tasks.jsonl"
os.makedirs(".mistral_dev", exist_ok=True)
if not os.path.exists(TASKS_FILE):
    open(TASKS_FILE, "a").close()

def _write_task(t: Task):
    with open(TASKS_FILE, "a") as f:
        f.write(json.dumps(t.model_dump()) + "\n")

@app.command("status")
def status():
    print(f"[bold green]Mistral Developer[/] mode=[cyan]{settings.EXECUTION_MODE}[/] sandbox=[cyan]{settings.SANDBOX_ROOT}[/]")

@app.command("task")
def task(
    action: str = typer.Argument(..., help="new|run"),
    goal: Optional[str] = typer.Option(None),
    accept: List[str] = typer.Option([], "--accept", help="Acceptance criteria bullets"),
    artifacts: List[str] = typer.Option([], "--artifacts", help="Expected files"),
    task_id: Optional[str] = typer.Option(None, "--id"),
    mode: Optional[str] = typer.Option(None, "--mode", help="dry|approve|auto"),
):
    if action == "new":
        tid = uuid.uuid4().hex[:8]
        t = Task(id=tid, goal=goal or "unspecified", acceptance=accept, artifacts=artifacts)
        _write_task(t)
        print({"created": t.id, "goal": t.goal, "acceptance": t.acceptance, "artifacts": t.artifacts})
    elif action == "run":
        if not task_id:
            raise typer.BadParameter("--id required")
        # load last matching
        t: Optional[Task] = None
        with open(TASKS_FILE) as f:
            for line in f:
                obj = json.loads(line)
                if obj["id"] == task_id:
                    t = Task(**obj)
        if not t:
            raise typer.BadParameter(f"task {task_id} not found")
        if mode:
            os.environ["EXECUTION_MODE"] = mode
        result = run_task(t)
        print(result.model_dump())
    else:
        raise typer.BadParameter("action must be new|run")

if __name__ == "__main__":
    app()
