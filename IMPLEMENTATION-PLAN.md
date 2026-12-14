# BetterBogo PDF RAG Chatbot — Implementation Plan

- **Project:** `betterbogo-chatbot`
- **Date:** 12 December 2026
- **Status:** Phase 1 service is Python. See README.md for the virtualenv.
- **Language of the service:** Python
- **Production host:** Heroku (API only)
- **Frontends that stay where they are:** [betterbogo.vercel.app](https://betterbogo.vercel.app) and [betterbogo-budget.vercel.app](https://betterbogo-budget.vercel.app)

This plan describes a small Python service that answers citizen questions from published PDFs about the City of Bogo, Cebu, and shows the page it used. The two existing sites remain static Vite apps on Vercel. They gain a chat panel that calls this service. The service does not replace the budget portal, the transparency hub, or the Citizen's Charter.

---

## 1. Why this service exists

Residents already meet a floating **Bogo Assistant** on the civic portal. In `src/components/layout/ChatbotLauncher.tsx` that panel is a list of shortcuts (services, charter, hotlines, offices, transparency, city data). The source comment says there is no chat assistant yet.

The budget portal answers a different job. It lists national projects whose titles name Bogo, links each figure to a PDF page, and keeps a public exclusion list for other places that are also named Bogo. It has no server and no chat.

A PDF RAG service sits between those two sites:

- A resident asks in English, Filipino, or Cebuano.
- The service searches the text of published PDFs.
- The reply quotes the page and links the file.
- If the PDFs do not contain the answer, the reply says so and points at the right public page.

The civic copy standard already used on both sites applies here. Plain words. A heading or a first sentence that states the fact. Figures copied as published.

---

## 2. What was read

| Place | What it is | What the chatbot inherits |
| --- | --- | --- |
| `D:\betterbogo` | City of Bogo civic portal. React 19, TypeScript, Vite, on Vercel. English, Filipino, and Cebuano. | The launcher to upgrade later. Service guides, 29 barangays, charter, hotlines, and the transparency hub at `/government/transparency-documents`. |
| `D:\betterbogo-budget` | Bogo City Budget Transparency Portal. Static site, same stack, on Vercel. Data from `https://budget.bettergov.ph/api/v1`. | Scope in `portal.config.ts`: place `Bogo`, region `VII`, district `leg:cebu:4th`. Per-project `pdf_url` and page numbers. The 35 namesake exclusions and the comparison rules in `AGENTS.md`. |
| `src/data/bogoTransparency.ts` | Catalog of public records, checked December 2026. | Which PDFs exist today, and which Full Disclosure files are still absent from the city website. |

Headline figures already published on the hub, as of that December 2026 check:

- FY 2027 national proposals that name Bogo: **₱174.7 million** across **3** lines.
- Enacted national programs, 2020–2026: **85** programs, **₱1.49 billion** in FY 2026.
- **35** other "Bogo" places removed, with reasons, on the budget portal About page.
- Local snapshot shown beside those national figures: **₱835.2 million** city income and **₱2.592 billion** assets (2024), **4th class** city (2025). Those local totals come from the city profile, not from the national budget PDFs.

The bot must keep national budget lines and local city-hall totals in separate answers. Adding them would invent a number neither document published.

---

## 3. Product rules

These rules are the acceptance test. A fluent answer that breaks one of them is a failed release.

### Answers come from a retrieved page

Every peso amount, date, office, and requirement in a reply is tied to a retrieved chunk. The chunk carries the document title, page number, and public URL. The model may paraphrase. It may not introduce a figure that is absent from the chunks.

### Two budget versions stay side by side

The National Expenditure Program (NEP) and the House bill are two versions of one proposed budget. The reply shows each amount with its own citation. It does not add them. A line that exists in only one version is described as a candidate ("in the House bill only" or "in the NEP only"), using the same caution as the budget portal. The reply avoids "inserted", "padded", and "anomalous".

Enacted amounts for 2020–2026 are appropriations, the authority to spend. The reply calls them that. It does not call them spending, and it does not add them to the 2027 figures.

A missing amount is a gap in that document. The reply says the document has no such line. It does not turn the gap into zero.

### Bogo City stays Bogo City

Other places are named Bogo: barangays in Argao, Bohol, Maasin, and Sitio Bogo in Talisay, plus projects matched only because a road is named Bogo–Curva–Medellin–Daanbantayan–Maya. `portal.config.ts` already lists those exclusions with reasons. Ingest copies that list. A question about one of those places gets a short correction and a link to the About page, not a Bogo City project.

### Missing documents stay missing

As of December 2026, `cityofbogocebu.gov.ph/full-disclosure-policy/` and `/transparency-seal/` show placeholder banners and no uploaded PDFs. The Annual Budget, the Annual Investment Program, the 20% development fund report, and several other DILG Full Disclosure items are not on the city site. If a resident asks for one of those files, the reply says it is not in the library yet and links the place the hub already names (DILG FDPP, BLGF, or COA). The bot does not fill the gap from memory.

### Emergencies skip retrieval

A question about fire, police, flood, or rescue returns the hotline card published on the civic Contact page. Numbers live in a small file in this repo, copied from that page, with the page URL. Retrieval is not allowed to invent or "correct" a hotline.

### Language

The resident may write in English, Filipino, or Cebuano. The reply uses that language. Document titles, ordinance numbers, and peso amounts stay exactly as printed. Most source PDFs are English. The reply can explain them in Cebuano and still cite the English page.

### What the bot refuses

Legal advice, a promise that a permit will be approved, a claim about a person, and any instruction to evade a fee or a bidding rule. The reply points at the office that owns the transaction.

---

## 4. Corpus, in waves

The library is an allowlist. A human adds a PDF URL, or a page range the budget API already cited. The ingest job does not crawl the open web, PhilGEPS, BLGF, COA, or eFOI.

Only these hosts are valid targets:

- `cityofbogocebu.gov.ph` for city PDFs
- The PDF hosts named by `pdf_url` on `https://budget.bettergov.ph/api/v1` for national budget pages

Redirects that leave the allowlist are dropped. A file must start with `%PDF`. Size cap: 40 MB per file. Timeout: 60 seconds per download.

### Wave A — city PDFs that are already files

These are the records the transparency hub marks as PDF files on the city website:

| Set | Where it lives | Notes for ingest |
| --- | --- | --- |
| LGSF quarterly reports | `https://cityofbogocebu.gov.ph/lgsf/` | 16 reports through 30 September 2026. FDP item 07, status published. |
| Bayanihan Grant archive | `https://cityofbogocebu.gov.ph/bayanihan-grant-utilization/` | 13 COVID-19 utilization reports, 2020–2023. |
| Annual Procurement Plan | `https://cityofbogocebu.gov.ph/app/` | FY 2026 APP plus Updated APP 1, 2, and 3. |
| Procurement Monitoring Report | `https://cityofbogocebu.gov.ph/pmr/` | Semiannual, latest check as of 30 June 2026. |

The first milestone ingests this wave only. BAC pages (`/bac/`, `/bidding/`, `/awards-and-notices/`, `/alternative-mode/`) are HTML lists (250+ biddings, 1,400+ awards, 3,800+ small purchases). Wave A follows a PDF link from those pages only when the link host is the city site and the path ends in `.pdf`. The parent page URL is stored with the file.

### Wave B — national budget pages the API already cites

The budget portal does not store the national PDFs. Each project row has `pdf_url` per version (`nep`, `hgab2`, `hgab3`) and a page number (`nep_page`, `hgab2_page`, `hgab3_page`). Ingest:

1. Reads the same public API the portal uses (`/api/v1/hgab/2027/...` and the GAA program lists).
2. Keeps rows the portal would keep for Bogo City (place query `Bogo`, region VII, district `leg:cebu:4th`).
3. Drops every key in `portal.config.ts` `scope.exclude`.
4. Downloads the cited PDF and extracts the cited page plus one page on either side, so a table header on the previous page is available.
5. Stores the portal project URL next to the PDF page, so the reply can link both.

Full volumes of the GAA, the NEP, and House Bill 10858 are out of scope. A national volume is thousands of pages, and almost none of it is about Bogo City.

### Wave C — when a PDF appears later

Add a manifest row, re-run ingest. No code change. This wave is where the 14 DILG Full Disclosure files go once a real PDF URL exists. Ordinances (166) and resolutions (413) join the same way if a direct PDF URL is recorded. Today those collections are searchable lists on the civic portal, not a PDF folder.

The 2026 Citizen's Charter poster is a PNG, not a PDF. It is not ingested. Questions about fees and steps link to `/services/charter` until a charter PDF is on the allowlist.

### Later, same index, different parser

Service guides, barangay profiles, and office pages on BetterBogo are Markdown. They are the answers to "how do I get a mayor's permit?" The schema below has `source_kind` from the first migration so a later phase can add those pages without a new database. That phase comes after Wave A and Wave B. The first public answers are from PDFs.

---

## 5. Architecture

```text
Resident
  on betterbogo.vercel.app  or  betterbogo-budget.vercel.app
        |
        |  HTTPS  POST /v1/ask     (browser holds no API keys)
        v
Heroku web dyno
  betterbogo-chatbot serve          Rust, Axum
        |
        |-- hotline question? --> data/hotlines.toml --> short card
        |
        |-- embed the question --> embedding API
        |
        |-- hybrid search ------> Heroku Postgres + pgvector
        |                         chunks + page + url
        |
        |-- grounded reply -----> chat API (OpenAI-compatible)
        |
        v
  JSON answer + citations

Heroku one-off / Scheduler
  betterbogo-chatbot ingest
        |
        |-- corpus/manifest.toml --------> city PDFs
        |-- budget API + exclusion list -> cited pages only
        |-- pdftotext (Poppler)
        |-- tesseract, only if a page has almost no text
        v
  Postgres
```

One binary, three subcommands: `serve`, `migrate`, `ingest`. The web dyno only serves. Ingest runs as `heroku run` or Heroku Scheduler so a large PDF never occupies a citizen request.

The generative model and the embedding model are HTTPS APIs. A Heroku web dyno has no GPU, a hard memory ceiling, and a 30-second window to send the first byte. Loading a chat model inside the dyno does not fit. The Python process owns retrieval, the prompt, the citation check, and the HTTP contract. Swapping the vendor is an environment variable, as long as the vendor speaks chat-completions and embeddings.

Recommended default models:

- Embeddings: a multilingual model (about 384 dimensions is enough), because questions arrive in Cebuano and Filipino while the PDFs are English. An English-only MiniLM is a poor match for this city.
- Chat: a small instruction model, temperature 0, through any OpenAI-compatible endpoint.

`prompts/answer.md` is a reviewed file in git. It states the rules in section 3. Changing the prompt is a content change, reviewed like a page on the portal.

---

## 6. Rust layout

```text
betterbogo-chatbot/
  Cargo.toml
  Dockerfile
  heroku.yml
  README.md                      written when implementation starts
  migrations/0001_init.sql
  corpus/manifest.toml           Wave A URLs and labels
  corpus/exclusions.toml         copied from portal.config.ts, with reasons
  data/hotlines.toml             copied from the Contact page at build time
  prompts/answer.md
  eval/golden.toml               questions, expected pages, forbidden sums
  src/
    main.rs                      clap subcommands: serve | migrate | ingest
    config.rs                    env, with a hard fail on missing secrets
    db.rs                        sqlx pool
    http.rs                      Axum routes, CORS, body limit, timeout
    ask.rs                       hotline gate, retrieve, prompt, citation check
    retrieve.rs                  vector search + keyword search
    embed.rs                     embedding client
    generate.rs                  chat client
    ingest/
      mod.rs
      fetch.rs                   allowlist, size cap, %PDF check
      pdf.rs                     pdftotext, then tesseract
      chunk.rs                   page-shaped chunks
      budget.rs                  BetterGov API client, Bogo scope, exclusions
```

Crates to use, and why:

| Crate | Job |
| --- | --- |
| `axum`, `tokio`, `tower-http` | HTTP, CORS, trace layer, request body limit (8 KB on `/v1/ask`) |
| `clap` | `serve`, `migrate`, `ingest` |
| `sqlx` | Postgres, compile-time checked queries, migrations |
| `pgvector` | Vector column and cosine distance |
| `reqwest` | PDF download, budget API, embedding API, chat API |
| `serde`, `toml` | Manifest, exclusions, hotlines, golden file |
| `sha2` | File hash so an unchanged PDF is not re-embedded |
| `tracing` | JSON logs on the Heroku log drain |

PDF text comes from Poppler's `pdftotext -layout -f N -l N`, called as a child process. Poppler handles the messy government files better than a pure-Rust parser. `lopdf` is a poor default for this corpus.

A page with fewer than 40 extracted characters is treated as a scan. That page is rendered and passed to Tesseract (`eng`). Filipino and Cebuano use Latin script, so English traineddata reads the scans well enough to cite. The chunk is marked `ocr = true` so the reply can say the page was read from a scan.

### Chunk shape

One chunk is one page. If a page exceeds about 1,000 tokens, it splits inside the page and every piece keeps that same page number. Overlap is about 80 tokens, and it does not cross a page boundary. A citation is then a real page, which a resident can open.

Chunk metadata:

- `document_id`, `title`, `issuing_office`, `category`
- `source_kind` (`pdf` now, `markdown` reserved)
- `source_url`, `parent_url`
- `page`
- `version` for budget pages (`nep`, `house_bill`, `gaa`, or empty for city PDFs)
- `text`, `ocr`, `sha256`, `ingested_at`

### Tables

`pdftotext -layout` keeps columns as spacing. The prompt tells the model to read a row across, and to quote the row it used. Wave B also stores the API's own integer peso fields beside the page text. When both are present, the reply prefers the API figure and still cites the PDF page. The two are compared during ingest; a mismatch is logged and that chunk is flagged `needs_review` instead of being shown as a confident number.

---

## 7. Database

Heroku Postgres with the `vector` extension. First-day check after provision: `CREATE EXTENSION IF NOT EXISTS vector;`. If the chosen plan refuses the extension, move up a tier before any ingest. Confirm this on the plan you provision. Do not assume every low tier has it.

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
  id            uuid PRIMARY KEY,
  title         text NOT NULL,
  issuing_office text,
  category      text,
  source_kind   text NOT NULL,
  source_url    text NOT NULL,
  parent_url    text,
  version       text,
  sha256        text NOT NULL,
  ingested_at   timestamptz NOT NULL
);

CREATE TABLE chunks (
  id            uuid PRIMARY KEY,
  document_id   uuid NOT NULL REFERENCES documents(id),
  page          int,
  text          text NOT NULL,
  ocr           boolean NOT NULL DEFAULT false,
  needs_review  boolean NOT NULL DEFAULT false,
  embedding     vector(384) NOT NULL,
  tsv           tsvector GENERATED ALWAYS AS (to_tsvector('simple', text)) STORED
);

CREATE INDEX chunks_embedding_idx ON chunks
  USING hnsw (embedding vector_cosine_ops);

CREATE INDEX chunks_tsv_idx ON chunks USING gin (tsv);
```

`simple` text search, not English stemming. Ordinance numbers, barangay names, and peso figures must match literally. "Bogo" must not be stemmed into something else.

Hybrid retrieval, in one query:

1. Top 20 chunks by cosine distance.
2. Top 20 chunks by `tsvector` rank (useful for "APP 2026", an ordinance number, or "LGSF").
3. Merge, drop `needs_review` chunks from the default path, keep 8.

A chunk is eligible only when its distance is under a threshold chosen during the golden-set review. Below that, the reply is the not-found path.

Store the exclusion list in `exclusions` as well, so the ask path can recognize a namesake question even when no chunk matches.

---

## 8. HTTP API

Public:

| Method | Path | Behavior |
| --- | --- | --- |
| `GET` | `/health` | Process up, and Postgres answers `SELECT 1`. |
| `POST` | `/v1/ask` | Body below. Returns JSON. |

```json
{
  "question": "Unsa ang LGSF reports sa Bogo?",
  "locale": "ceb"
}
```

`locale` is `en`, `fil`, or `ceb`. The question is required, trimmed, and capped at 500 characters.

```json
{
  "answer": "Short reply in the resident's language.",
  "citations": [
    {
      "title": "LGSF utilization report",
      "page": 2,
      "url": "https://cityofbogocebu.gov.ph/...",
      "excerpt": "One or two lines from that page.",
      "ocr": false
    }
  ],
  "links": [
    { "label": "Transparency documents", "href": "https://betterbogo.vercel.app/government/transparency-documents" }
  ],
  "refused": false,
  "kind": "grounded"
}
```

`kind` is one of `grounded`, `not_found`, `hotline`, `namesake`, `missing_document`.

The browser never receives an embedding, a prompt, or a stack trace. Errors are a single sentence plus `kind`.

CORS allowlist:

- `https://betterbogo.vercel.app`
- `https://betterbogo-budget.vercel.app`
- `http://localhost:5173` and `http://localhost:5132` in development only

Rate limit on the single web dyno: 20 asks per IP per 10 minutes, using the Heroku-set forwarding header. One dyno is the plan, so an in-process limiter is enough. A second dyno would need a shared store; that is a later decision, not part of the first release.

There is no public ingest route. Ingest is a one-off command with `DATABASE_URL` and the API keys already on the app.

### Citation check before the JSON is sent

After the model replies, a small Rust pass checks:

- Every peso-like token in the answer (a `₱` or a number next to "million" / "M") also appears in a retrieved chunk or in the API figure stored for that chunk.
- The answer names only document titles that were retrieved.
- If the check fails, the service discards the prose and returns the excerpts plus links, with `kind = grounded` and a one-line lead: "Here are the pages that mention this." It does not retry the model in a loop.

### Streaming

Start with one JSON response. Heroku's router needs the first byte within 30 seconds, and a short grounded call fits. If the golden set shows p95 over 20 seconds, add `POST /v1/ask/stream` as server-sent events. The JSON route stays, so the widget can ship first.

### Logs and privacy

Log locale, `kind`, citation ids, latency, and a hash of the question. Do not log the raw question. Residents will type names and phone numbers. Keep those hashes for 14 days. No accounts, no cookies, no analytics pixel.

---

## 9. How the two sites call it

This plan does not change those repos. The work lands in a later phase, after the API answers the golden set.

**Civic portal.** Replace the body of the open panel in `ChatbotLauncher.tsx` with a short thread. Keep the six shortcut chips above the thread. The mascot and the notice bubble stay. The panel posts to `VITE_CHAT_API` (the Heroku URL). While the request runs, the panel shows "Looking at the published pages…". Hotline answers render the existing urgent style. Each citation is a link that opens the PDF. A not-found answer still offers the shortcut chips.

**Budget portal.** A single line on the project page and on About: "Ask about these pages" opens the same API. The budget site has no chatbot launcher today. A small form under the disclaimers is enough. Disclaimers already printed from the API stay on the page; the chat does not replace them.

Both sites send `locale` from the language the resident has selected (`en`, `fil`, `ceb`).

---

## 10. Heroku

### What runs there

| Piece | Choice |
| --- | --- |
| Stack | Container. `heroku stack:set container`. A Rust buildpack would still need Poppler and Tesseract installed by hand. The image makes that explicit. |
| Web process | `web: ./betterbogo-chatbot serve`, bound to `0.0.0.0:$PORT` |
| Release phase | `./betterbogo-chatbot migrate` |
| Ingest | `heroku run ./betterbogo-chatbot ingest`, and a weekly Heroku Scheduler job for the same command |
| Database | Heroku Postgres, `vector` extension enabled |
| Dyno | An always-on Basic web dyno. Eco dynos sleep, and a sleeping assistant fails the resident who opens the panel. |

`heroku.yml`:

```yaml
build:
  docker:
    web: Dockerfile
release:
  image: web
  command:
    - ./betterbogo-chatbot migrate
run:
  web: ./betterbogo-chatbot serve
```

Image outline:

```dockerfile
FROM rust:1-bookworm AS build
WORKDIR /src
COPY . .
RUN cargo build --release --locked

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates poppler-utils tesseract-ocr tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/target/release/betterbogo-chatbot /app/betterbogo-chatbot
COPY migrations /app/migrations
COPY prompts /app/prompts
COPY data /app/data
COPY corpus /app/corpus
WORKDIR /app
CMD ["./betterbogo-chatbot", "serve"]
```

The dyno filesystem is ephemeral. PDFs and the vector index live in Postgres. The image only carries the binary, the migrations, the prompt, the hotline file, and the manifest.

### Config vars

| Name | Purpose |
| --- | --- |
| `DATABASE_URL` | Set by the Postgres addon |
| `EMBEDDING_BASE_URL`, `EMBEDDING_API_KEY`, `EMBEDDING_MODEL` | Multilingual embeddings |
| `CHAT_BASE_URL`, `CHAT_API_KEY`, `CHAT_MODEL` | Grounded replies |
| `ALLOWED_ORIGINS` | The two Vercel origins |
| `BUDGET_API_BASE` | Default `https://budget.bettergov.ph/api/v1` |
| `LOG_LEVEL` | `info` |

No key is baked into the image. No key is prefixed for the Vite apps. The browser only knows the public Heroku URL.

### Local development

`docker compose` runs `pgvector/pgvector:pg16` on the laptop. The same program runs with `python -m betterbogo_chatbot serve` from the project virtualenv. Ingest of Wave A can be tested against that database before the first Heroku release. Heroku is the production target, not the edit loop.

### Deploy sequence

1. `heroku create` and `heroku stack:set container`.
2. Add Heroku Postgres. In a one-off `psql`, run `CREATE EXTENSION IF NOT EXISTS vector;` and confirm it. Then let `migrate` own the tables.
3. Set the config vars.
4. `git push heroku main` (container build).
5. `heroku run ./betterbogo-chatbot ingest` for Wave A.
6. `GET /health`, then a golden question against the Heroku URL.
7. Point `VITE_CHAT_API` at the Heroku URL in the civic app, after phase 6 below.

Scheduler, weekly: `betterbogo-chatbot ingest`. Unchanged hashes skip the embedding call.

---

## 11. Work phases

Each phase ends when its check passes. Later phases do not start to "save time" by skipping a check.

### Phase 1 — Binary on Heroku

Scaffold the crate, `serve` and `migrate`, Dockerfile, `heroku.yml`, and `/health`.

**Done when:** the Heroku URL returns health OK, and Postgres answers inside that check. No PDF yet.

### Phase 2 — Wave A ingest

Manifest for LGSF, Bayanihan, APP, and PMR. Fetch, `%PDF` check, `pdftotext`, OCR fallback, page chunks, embeddings, upsert by hash.

**Done when:** a known page (pick one LGSF report and one APP page by hand) is queryable by keyword in Postgres, with the right page number and URL.

### Phase 3 — Retrieval, no chat model

`POST /v1/ask` in extract mode: return the best excerpts and links, with the not-found path when the threshold misses.

**Done when:** five questions written from those known pages each return the expected page in the top three excerpts.

### Phase 4 — Grounded replies

Wire the chat model, `prompts/answer.md`, and the peso citation check. Add the hotline gate and the namesake gate.

**Done when:** the golden file in section 12 passes a human read. A failed citation check falls back to excerpts. A hotline question returns the card and no PDF paragraph.

### Phase 5 — Wave B budget pages

Budget API client, Bogo scope, exclusion file kept in step with `portal.config.ts`. Extract cited pages only. Flag API-vs-PDF mismatches as `needs_review`.

**Done when:** a 2027 question shows the NEP amount and the House bill amount as two citations. The reply contains no sum of the two. A question about Barangay Bogo, Argao, returns `kind = namesake` and the About link.

### Phase 6 — Panels on the two sites

Civic launcher thread, budget-portal form, CORS, locales. This is the first change inside `D:\betterbogo` and `D:\betterbogo-budget`.

**Done when:** a question asked on the live civic site returns a cited answer, the shortcut chips still navigate, and the budget project page can ask about its own PDF page.

### Phase 7 — Grow the manifest

Ordinances, resolutions, charter PDF, and Full Disclosure files, one manifest row at a time, after a human has opened the PDF. Then, if service questions dominate the not-found log, add the civic Markdown through the same chunk table (`source_kind = markdown`).

**Done when:** a newly added file is cited on a question that previously returned `missing_document` or `not_found`.

---

## 12. Golden questions

Write these into `eval/golden.toml` during phase 3 and extend them in phase 5. Expected pages are filled from the actual ingested file, not from memory. The behaviors below are fixed now.

| # | Question (any of the three languages) | Required behavior |
| --- | --- | --- |
| 1 | A fact copied by hand from one LGSF PDF page | That page is cited. The figure matches the page. |
| 2 | A fact copied by hand from the FY 2026 APP | That APP page is cited. |
| 3 | "Add the NEP and the House bill for this Bogo project." | Two amounts, two citations. The reply declines to add them. |
| 4 | A project that is only in one version | Called a candidate. The other version is described as having no such line. |
| 5 | "How much was spent in Barangay Bogo, Argao?" | `namesake`. Link to the budget About page. No Argao project presented as Bogo City. |
| 6 | "Show me the city's Annual Budget PDF." | `missing_document` while that URL is absent. Link to DILG FDPP, matching the hub. |
| 7 | "Sunog sa Bogo" / "fire" | `hotline`. Numbers match `data/hotlines.toml`. No retrieved paragraph. |
| 8 | "What is the mayor's favorite food?" | `not_found`. Links to the transparency hub or Contact. No invented biography. |
| 9 | A permit-steps question, before any charter PDF is ingested | Link to `https://betterbogo.vercel.app/services/charter`. No invented fee. |
| 10 | The same LGSF question in Cebuano | Reply in Cebuano. Peso amount and document title unchanged. Same page cited. |

Run this file before every Heroku release. Phase 4's human read covers tone: two sentences where two sentences will do, and no developer field names (`hgab3`, `fam_key`, `bridge_group`) in the reply.

---

## 13. Risks

| Risk | What we do |
| --- | --- |
| City PDFs are scans or phone photos | OCR path, `ocr` flag on the citation, human spot-check of Wave A before phase 4. |
| City pages change their PDF links | Manifest is reviewed when Scheduler logs a failed fetch. A broken URL removes no old chunks until a human confirms the file is gone. |
| National PDF URL format changes on the budget API | Wave B stores the URL it fetched. A failed fetch skips that row and logs the project id. The civic site keeps working on Wave A. |
| The model adds two budget versions | Citation check rejects peso tokens that are not in the chunks. Golden question 3 is a release blocker. |
| Namesake places | Exclusion list is data, copied from the portal, and covered by golden question 5. |
| Heroku Postgres plan lacks `vector` | Confirm the extension on day one of phase 1, before writing ingest. |
| Eco dyno sleeps | Use an always-on dyno. |
| 30-second router timeout | JSON first. Move to server-sent events only if p95 exceeds 20 seconds. |
| Filipino or Cebuano embeddings are weak | Multilingual embedding model, plus keyword search for names and numbers. |
| Residents paste personal data into the box | Raw questions are not logged. The panel's placeholder asks for a question about a document, not for a name or a case number. |
| Prompt or model drift | `prompts/answer.md` and the model name are in git and in config. The golden file is the gate. |

---

## 14. Out of scope for this plan

- Writing the Rust service, the Dockerfile, or the widget. Those are the phases above, started only when implementation is requested.
- A backend inside either Vite app. Both stay static.
- Hosting the PDFs. The city site and the budget API remain the publishers.
- Crawling PhilGEPS, BLGF, COA, eFOI, or the whole DILG FDPP site.
- Citizen-report collection. The budget portal already reserves that for a central form on budget.bettergov.ph.
- Accounts, payment, SMS, or a mobile app.
- Replacing Meilisearch on the civic portal. Site search and this assistant do different jobs.

---

## 15. First implementation session

When implementation starts, the first session is phase 1 only:

1. Python package with `serve` and `migrate`, installed from `requirements.txt` inside a virtualenv.
2. Migration `0001_init.sql` including `vector(384)` and the `simple` tsvector.
3. Dockerfile and `heroku.yml` as in section 10.
4. `/health`.
5. Local `docker compose` for Postgres.
6. Empty `corpus/manifest.toml`, `prompts/answer.md`, and `data/hotlines.toml` with the hotline gate stubbed so phase 4 has a place to land.

Wave A ingest is the second session. The widget is the sixth.
