FROM node:24-slim AS web
WORKDIR /w
COPY web/package.json ./
RUN npm install --no-audit --no-fund
COPY web/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app/src FASTEMBED_CACHE_PATH=/opt/fastembed
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -c "from fastembed import TextEmbedding; list(TextEmbedding('BAAI/bge-small-en-v1.5').embed(['warm up']))"
COPY --from=web /w/dist /srv/web
COPY . .
CMD ["sh","-c","uvicorn queryproof.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
