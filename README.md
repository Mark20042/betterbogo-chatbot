# betterbogo-chatbot

Phase 1 service, in Python. `serve` answers `GET /health` after Postgres answers `SELECT 1`. `migrate` creates the document and chunk tables. Ingest is the next session.

## Setup

From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate` instead. `.venv` stays on your machine. `requirements.txt` is the list everyone else installs.

## Run locally

```powershell
docker compose up -d
$env:DATABASE_URL = "postgres://betterbogo:betterbogo@localhost:5432/betterbogo"
python -m betterbogo_chatbot migrate
python -m betterbogo_chatbot serve
```

Then open `http://localhost:8080/health`. Heroku sets `PORT`; locally the default is `8080`. Run the commands from this folder so `migrations/` and `data/hotlines.toml` resolve.
