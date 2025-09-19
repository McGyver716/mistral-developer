import time, json, os
from .schemas import Task
from .router import run_task

QUEUE = ".mistral_dev/queue.jsonl"
os.makedirs(".mistral_dev", exist_ok=True)
open(QUEUE, "a").close()

def main():
    while True:
        lines = []
        with open(QUEUE) as f:
            lines = f.readlines()
        if lines:
            # pop first
            rest = lines[1:]
            with open(QUEUE, "w") as f:
                f.writelines(rest)
            task = Task(**json.loads(lines[0]))
            run_task(task)
        time.sleep(2)

if __name__ == "__main__":
    main()
