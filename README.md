# betterbogo-chatbot

A Python service that answers questions about the City of Bogo, Cebu from published PDF pages and shows the page it used. Chat is Gemini. Embeddings and reranking are Jina. Vectors live in Qdrant.

The two public sites stay on Vercel: [betterbogo.vercel.app](https://betterbogo.vercel.app) and [betterbogo-budget.vercel.app](https://betterbogo-budget.vercel.app). This repo is the API. The full rules, corpus, and phases are in [IMPLEMENTATION-PLAN.md](IMPLEMENTATION-PLAN.md).

## What runs today

`serve` listens on `0.0.0.0:$PORT` (local default `8080`) and answers `GET /health` after Postgres answers `SELECT 1`. `migrate` applies `migrations/0001_init.sql`. `ingest` is present and exits on purpose. City PDFs are the next session.

`preview/index.html` is a scripted sample: the assistant on the left, the cited PDF on the right. It does not call Gemini or Qdrant.

## Setup

From this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS or Linux, activate with `source .venv/bin/activate`.

Open `.env` and paste three keys. `.env` is gitignored. `.env.example` is the copy you can commit.

| Key | Provider |
| --- | --- |
| `CHAT_API_KEY` | Gemini, from [Google AI Studio](https://aistudio.google.com/apikey). Model `gemini-3.5-flash`. |
| `EMBEDDING_API_KEY` and `RERANK_API_KEY` | Jina, from [jina.ai](https://jina.ai/). Use the same key in both. |
| `QDRANT_URL` and `QDRANT_API_KEY` | Qdrant Cloud, from [cloud.qdrant.io](https://cloud.qdrant.io). Collection name `betterbogo`. |

## Run the API

`serve` still checks local Postgres. Start that database, then the process:

```powershell
docker compose up -d
python -m betterbogo_chatbot migrate
python -m betterbogo_chatbot serve
```

`DATABASE_URL` in `.env` already points at that database. Open `http://localhost:8080/health`. A healthy database returns `{"status":"ok"}`.

Run commands from this folder so `.env`, `migrations/`, and `data/hotlines.toml` resolve.

## Open the sample

```powershell
python -m http.server 8765
```

Then open `http://127.0.0.1:8765/preview/`. Chips ask a scripted question and move the PDF to the cited page.
