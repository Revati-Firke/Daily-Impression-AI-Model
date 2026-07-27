.PHONY: install dev run cli test docker clean

# ── Setup ─────────────────────────────────────
install:
	python -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

dev:
	.venv/bin/pip install -e .

# ── Run ───────────────────────────────────────
run:
	.venv/bin/python run.py

cli:
	.venv/bin/python run.py --cli $(FILE)

production:
	.venv/bin/gunicorn wsgi:app --bind 0.0.0.0:5000 --workers 4 --timeout 120

# ── Docker ────────────────────────────────────
docker:
	docker compose up --build -d

docker-stop:
	docker compose down

# ── Clean ─────────────────────────────────────
clean:
	rm -rf __pycache__ lemma_ai/__pycache__ *.egg-info build dist .pytest_cache
