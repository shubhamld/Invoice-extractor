# Invoice Extractor

Extracts structured data from invoice images and PDFs using Gemini 2.5 Flash, built with Pydantic AI and FastAPI. Results are saved to PostgreSQL.

## Architecture

```
Upload invoice (image/PDF)
        ↓
FastAPI endpoint (POST /invoice/extract)
        ↓
Convert PDF → image (if needed, via pdf2image + poppler)
        ↓
Pydantic AI agent → Gemini 2.5 Flash
        ↓
Currency conversion to USD (if needed)
        ↓
Structured Invoice model (validated by Pydantic)
        ↓
Save to PostgreSQL
        ↓
Return JSON response
```

## Prerequisites

These must be installed on your system before running the app:

- **Python 3.12+**
- **PostgreSQL** — running and accessible
- **Poppler** — required by `pdf2image` for PDF conversion
  - Windows: download from https://github.com/oschwartz10612/poppler-windows/releases, extract and add `bin/` to PATH
  - Mac: `brew install poppler`
  - Linux: `apt install poppler-utils`

## Setup

1. Clone the repo and navigate into it:
   ```bash
   cd invoice-extractor
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Copy `.env` and fill in your values:
   ```
   GEMINI_API_KEY=your_gemini_api_key
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/invoice_extractor
   JWT_SECRET=your_secret
   JWT_EXPIRY_DAYS=7
   RATE_LIMIT=10/minute
   MAX_FILE_SIZE=10
   POPPLER_PATH=C:/path/to/poppler/bin   # Windows only, leave empty on Mac/Linux
   MODEL_NAME=gemini-2.5-flash           # optional, this is the default
   CORS_ORIGINS=["http://localhost:3000"] # optional
   LOGFIRE_TOKEN=your_logfire_token       # optional, for observability
   ```

4. Start PostgreSQL (Docker example):
   ```bash
   docker run -d \
     --name invoice-postgres \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=postgres \
     -e POSTGRES_DB=invoice_extractor \
     -p 5432:5432 \
     postgres
   ```

5. Run the app:
   ```bash
   python run.py
   ```

The app starts on `http://localhost:8888`.

## API

### `POST /api/session`

Creates a JWT session token. Required before calling the extract endpoint.

```bash
curl -X POST http://localhost:8888/api/session
```

Response:
```json
{"token": "eyJ..."}
```

### `POST /invoice/extract`

Accepts a multipart file upload (image or PDF) and returns extracted invoice data as JSON. Requires a Bearer token from `/api/session`.

**curl (image):**
```bash
curl -X POST http://localhost:8888/invoice/extract \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@invoice.png"
```

**curl (PDF):**
```bash
curl -X POST http://localhost:8888/invoice/extract \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@invoice.pdf"
```

### `GET /health/live`

Liveness check — returns `200` if the app is running.

### `GET /health/ready`

Readiness check — returns `200` if the app and database are ready, `503` otherwise.

**Swagger UI:** http://localhost:8888/docs

## Observability

The app uses [Logfire](https://logfire.pydantic.dev/) for tracing and observability. It instruments Pydantic AI agent runs automatically — you can see each agent invocation, tool calls, and model responses in the Logfire dashboard.

To enable, set `LOGFIRE_TOKEN` in your `.env`. Without it the app still runs but traces are not sent.

## Testing

Run all tests:
```bash
uv run pytest tests/ -v
```

Tests use mocked agent and file system — no real Gemini calls or file uploads are made.

## Project Structure

```
app/
├── main.py              # FastAPI app, middleware, exception handlers
├── config.py            # Settings loaded from .env
├── logger.py            # Structured JSON logging
├── agent/
│   ├── agent.py         # Pydantic AI agent (Gemini 2.5 Flash)
│   ├── tools.py         # Currency conversion tool
│   └── prompt.py        # System prompt
├── api/
│   ├── deps.py          # JWT auth dependency
│   ├── limiter.py       # Rate limiter (slowapi)
│   └── routes/
│       ├── extract.py   # POST /invoice/extract
│       ├── session.py   # POST /api/session
│       └── health.py    # GET /health/live, /health/ready
├── db/
│   ├── database.py      # SQLAlchemy engine and session
│   ├── models/
│   │   └── invoice_record.py  # DB table model
│   └── repositories/
│       └── invoice_repo.py    # save_invoice()
└── schema/
    ├── invoice.py       # Invoice + LineItem Pydantic models
    └── error_response.py
tests/
├── test_tools.py        # Unit tests for currency conversion
└── test_extract.py      # API tests for extract endpoint
```

## Stack

- [Pydantic AI](https://ai.pydantic.dev/) — agent framework
- [Gemini 2.5 Flash](https://ai.google.dev/) — LLM for extraction
- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) — ORM
- [pdf2image](https://github.com/Belval/pdf2image) — PDF to image conversion
- [Logfire](https://logfire.pydantic.dev/) — observability and tracing
- [slowapi](https://github.com/laurentS/slowapi) — rate limiting
