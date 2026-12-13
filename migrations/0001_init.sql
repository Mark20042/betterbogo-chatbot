CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
    id             uuid PRIMARY KEY,
    title          text NOT NULL,
    issuing_office text,
    category       text,
    source_kind    text NOT NULL,
    source_url     text NOT NULL,
    parent_url     text,
    version        text,
    sha256         text NOT NULL,
    ingested_at    timestamptz NOT NULL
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
