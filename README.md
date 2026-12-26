# ATS Resume Scorer

ATS Resume Scorer is a FastAPI and Streamlit application that analyzes a PDF or DOCX resume against a job description. It produces an ATS score, category-level feedback, skill validation, job-description matching, saved analysis history, and an exportable PDF report.

## Features

- Upload a PDF or DOCX resume (up to 5 MB).
- Compare it with an optional job description.
- View ATS scoring for formatting, keywords, content, skill validation, and ATS compatibility.
- Receive actionable feedback and missing-keyword suggestions.
- Sign in with Supabase email/password authentication or optional Google OAuth.
- Save, revisit, delete, and export past analyses.
- Export a combined PDF report.

## Stack

- Frontend: Streamlit
- Backend: FastAPI and Uvicorn
- NLP: spaCy and Sentence Transformers
- LLM parsing: Groq (optional, when `GROQ_API_KEY` is configured)
- Authentication and history storage: Supabase
- PDF export: WeasyPrint and Jinja2

## Project structure

```text
ai-resume-ats-main/
├── backend/                 FastAPI API, NLP services, database integration
├── frontend/                Streamlit user interface
├── jupyter notebooks/       Research notebooks; not required at runtime
├── requirements.txt         Python dependencies
├── .env.example             Safe environment-variable template
└── .env                     Local secrets; never commit this file
```

## Prerequisites

- Python 3.12 recommended
- A Supabase project for sign-in and saved history
- A Groq API key if LLM-assisted resume/JD parsing is required
- On macOS, Homebrew packages for PDF generation:

```bash
brew install glib pango weasyprint
```

The application configures Homebrew's Apple Silicon library path automatically when exporting PDFs.

## Setup

From the project root:

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

The API tries `en_core_web_md` first and automatically falls back to `en_core_web_sm`, so the small English model is sufficient for local setup.

### Configure environment variables

Create a local configuration file from the safe template:

```bash
cp .env.example .env
```

Fill in `.env`:

```env
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_ANON_KEY=your_publishable_or_anon_key
SUPABASE_KEY=your_service_role_key
SUPABASE_JWT_SECRET=your_jwt_secret
GROQ_API_KEY=your_groq_key
AUTH_REDIRECT_URL=http://localhost:8501
```

`SUPABASE_KEY` is a service-role secret used only by the backend. Never place it in Streamlit secrets or client-side code. The frontend needs only `SUPABASE_URL` and `SUPABASE_ANON_KEY`.

In Supabase, enable Email authentication. If using Google OAuth, enable the Google provider and add `http://localhost:8501` to **Authentication → URL Configuration → Redirect URLs**.

### Run the application

Open two terminals in the project root and activate the same virtual environment in each:

```bash
source .venv312/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```bash
source .venv312/bin/activate
streamlit run frontend/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

Open the app at http://127.0.0.1:8501. The backend API documentation is at http://127.0.0.1:8000/docs.

## Verification

Check the API after startup:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Expected result:

```json
{"status":"healthy","nlp_loaded":true,"embedder_loaded":true}
```

## Notes and troubleshooting

- The first API startup downloads and caches the Sentence Transformer model; this can take a little longer.
- Resume upload accepts valid PDF and DOCX files. The parser uses file-signature validation and does not require the optional macOS `libmagic` library.
- On macOS, PDF export requires Homebrew's `glib` and `pango` libraries. Install them with the command in **Prerequisites** and restart the backend.
- Supabase tokens are verified against its public JWKS endpoint using a bundled CA certificate store. If sign-in configuration changes, restart the backend and Streamlit processes.
- `.env`, Streamlit secrets, logs, virtual environments, and generated reports are ignored by Git. Do not commit credentials.
