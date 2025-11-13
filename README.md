# AI-Resume-Agent (Python Prototype)

**AI-Powered Resume Builder & ATS Optimization Agent (FastAPI)**

This repository is a prototype containing:
- `app/` — FastAPI backend (upload & parse resumes, mock ATS scoring, AI enhancement, WebSocket live preview)
- `templates/` — Jinja2 HTML template for resume rendering
- `exports/` — generated files (PDF/DOCX) at runtime

## Features
- Upload PDF/DOCX or paste resume text
- Mock ATS scoring with suggestions
- AI-based enhancement (OpenAI placeholder)
- Live Preview via WebSocket
- Comparison Mode using difflib (server-side)

## Quick start (development)

1. Clone or unzip this repo.
2. Create a Python virtual environment and install dependencies:
   ```
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create `.env` from `.env.example` and add your `OPENAI_API_KEY`.
4. Run the app:
   ```
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
5. Open `http://localhost:8000/docs` for the interactive API docs (Swagger UI).

## Endpoints (examples)
- `POST /upload_resume` - multipart file upload
- `POST /enhance_resume` - form data `text`
- `POST /ats/score` - JSON `{ "text": "..." }`
- `GET /render_resume` - render HTML preview from query data
- `WebSocket /ws/live_preview` - send text, receive enhanced chunks

## Notes
- This is a development prototype. Replace mock ATS with a real provider and secure the OpenAI key for production.


## New features added

- Manual structured entry endpoint: `POST /manual_entry`
- Export endpoints: `POST /export/docx` and `POST /export/pdf` (PDF via LaTeX `pdflatex`).

**Note:** Generating PDF via LaTeX requires `pdflatex` installed on the server. If you prefer HTML->PDF, we can switch to WeasyPrint or wkhtmltopdf.
