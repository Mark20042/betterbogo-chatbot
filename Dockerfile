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
