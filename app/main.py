import os
from fastapi import FastAPI, UploadFile, File, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from app.services import parser_service, ats_service, ai_service, export_service
from fastapi.middleware.cors import CORSMiddleware
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
import difflib

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORTS = BASE_DIR / 'exports'
EXPORTS.mkdir(parents=True, exist_ok=True)

app = FastAPI(title='AI Resume Agent (Python)')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.post('/upload_resume')
async def upload_resume(file: UploadFile = File(...)):
    text = await parser_service.extract_text_from_upload(file)
    score = ats_service.calculate_score(text)
    return {'text': text, 'ats_score': score}

@app.post('/ats/score')
async def ats_score(payload: dict):
    text = payload.get('text', '')
    return ats_service.calculate_score(text)

@app.post('/enhance_resume')
async def enhance_resume(text: str = Form(...)):
    enhanced = await ai_service.enhance_text(text)
    new_score = ats_service.calculate_score(enhanced)
    # compute a simple diff
    diff = difflib.unified_diff(text.splitlines(), enhanced.splitlines(), lineterm='')
    return {'enhanced': enhanced, 'new_score': new_score, 'diff': '\n'.join(list(diff))}

@app.get('/render_resume', response_class=HTMLResponse)
async def render_resume_preview(text: str = ''):
    env = Environment(loader=FileSystemLoader(str(BASE_DIR / 'templates')))
    tpl = env.get_template('professional_template.html')
    html = tpl.render(content=text)
    return HTMLResponse(content=html)



@app.post('/manual_entry')
async def manual_entry(payload: dict):
    """Accept structured resume data (personal, education, skills, experience, projects) and return combined text and ATS score."""
    # Simple flattening into text for ATS and editing
    parts = []
    personal = payload.get('personal', {})
    if personal:
        parts.append(f"{personal.get('name','')} - {personal.get('contact','')}")
    if payload.get('summary'):
        parts.append(payload.get('summary'))
    for e in payload.get('education', []):
        parts.append(f"Education: {e.get('degree','')} at {e.get('institution','')} ({e.get('start','')}-{e.get('end','')})")
    for ex in payload.get('experience', []):
        parts.append(f"Experience: {ex.get('title','')} at {ex.get('company','')}")
        for b in ex.get('bullets', []):
            parts.append('- ' + b)
    for p in payload.get('projects', []):
        parts.append(f"Project: {p.get('name','')} - {p.get('description','')}")
        for b in p.get('bullets', []):
            parts.append('- ' + b)
    if payload.get('skills'):
        parts.append('Skills: ' + ', '.join(payload.get('skills', [])))
    text = '\n'.join(parts)
    score = ats_service.calculate_score(text)
    return {'text': text, 'ats_score': score}

@app.post('/export/docx')
async def export_docx(payload: dict):
    """Generate a .docx resume from structured data and return path (URL)."""
    data = payload.get('data', {})
    path = export_service.generate_docx_from_data(data)
    return {'path': path}

@app.post('/export/pdf')
async def export_pdf(payload: dict):
    """Generate a PDF using LaTeX template. Requires pdflatex installed on server."""
    data = payload.get('data', {})
    try:
        path = export_service.generate_pdf_from_latex(data)
        return {'path': path}
    except Exception as e:
        return {'error': str(e)}



@app.websocket('/ws/live_preview')
async def websocket_live_preview(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # For demo, perform a partial enhancement and send back chunks
            async for chunk in ai_service.stream_enhance_generator(data):
                await websocket.send_text(chunk)
    except WebSocketDisconnect:
        pass
