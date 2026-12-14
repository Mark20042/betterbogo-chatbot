FROM python:3.13-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates poppler-utils tesseract-ocr tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY betterbogo_chatbot ./betterbogo_chatbot
COPY migrations ./migrations
COPY prompts ./prompts
COPY data ./data
COPY corpus ./corpus
CMD ["python", "-m", "betterbogo_chatbot", "serve"]
