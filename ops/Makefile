VENV=.venv

setup:
	python -m venv $(VENV) && . $(VENV)/bin/activate && pip install -U pip && pip install -e .[dev]

lint:
	$(VENV)/bin/ruff check src

typecheck:
	$(VENV)/bin/mypy src || true

test:
	$(VENV)/bin/pytest -q || true

run:
	. $(VENV)/bin/activate && mistral-dev status

install-service:
	sudo cp ops/systemd/mistral-developer.service /etc/systemd/system/
	sudo systemctl daemon-reload && sudo systemctl enable --now mistral-developer

.PHONY: setup lint typecheck test run install-service
