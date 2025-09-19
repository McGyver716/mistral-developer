# Mistral Developer

A local overseer that uses **Mistral** for strategy & auditing and **Claude** for execution proposals.
Modes: `dry` (no changes), `approve` (await sign-off), `auto` (apply + test + audit + rollback on fail).

## Quickstart
```bash
make setup
# copy .env.example -> .env and fill keys
make run
mistral-dev task new --goal "Create hello() in src/app.py and test" \
  --accept "pytest passes" --artifacts "src/app.py, tests/test_app.py"
mistral-dev task run <TASK_ID> --mode dry
```

