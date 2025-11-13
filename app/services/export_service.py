
import os
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
from docx import Document
import subprocess
import uuid

BASE_DIR = Path(__file__).resolve().parent.parent
EXPORTS = BASE_DIR / 'exports'
EXPORTS.mkdir(parents=True, exist_ok=True)

def generate_docx_from_data(data: dict) -> str:
    """Create a simple .docx resume from structured data. Returns path to file."""
    doc = Document()
    name = data.get('personal', {}).get('name', 'Name')
    contact = data.get('personal', {}).get('contact', '')
    doc.add_heading(name, level=0)
    if contact:
        doc.add_paragraph(contact)
    summary = data.get('summary', '')
    if summary:
        doc.add_heading('Summary', level=1)
        doc.add_paragraph(summary)
    education = data.get('education', [])
    if education:
        doc.add_heading('Education', level=1)
        for e in education:
            p = doc.add_paragraph()
            p.add_run(e.get('degree','') + ' - ').bold = True
            p.add_run(e.get('institution',''))
            if e.get('start') or e.get('end'):
                p.add_run(f" ({e.get('start','')} - {e.get('end','')})")
    experience = data.get('experience', [])
    if experience:
        doc.add_heading('Experience', level=1)
        for ex in experience:
            p = doc.add_paragraph()
            p.add_run(ex.get('title','') + ' @ ').bold = True
            p.add_run(ex.get('company',''))
            if ex.get('start') or ex.get('end'):
                p.add_run(f" ({ex.get('start','')} - {ex.get('end','')})")
            for b in ex.get('bullets', []):
                doc.add_paragraph(b, style='List Bullet')
    projects = data.get('projects', [])
    if projects:
        doc.add_heading('Projects', level=1)
        for pr in projects:
            doc.add_paragraph(pr.get('name',''), style='List Bullet')
            doc.add_paragraph(pr.get('description',''))
    skills = data.get('skills', [])
    if skills:
        doc.add_heading('Skills', level=1)
        doc.add_paragraph(', '.join(skills))
    fname = EXPORTS / f"resume_{uuid.uuid4().hex}.docx"
    doc.save(str(fname))
    return str(fname)

def generate_pdf_from_latex(data: dict) -> str:
    """Render LaTeX template with Jinja2 and run pdflatex to create PDF.
    Requires a LaTeX toolchain (pdflatex) installed on the system.
    Returns path to PDF file."""
    env = Environment(loader=FileSystemLoader(str(BASE_DIR / 'templates')))
    tpl = env.get_template('autocv_template.tex')
    rendered = tpl.render(**data)
    tex_path = EXPORTS / f"resume_{uuid.uuid4().hex}.tex"
    with open(tex_path, 'w', encoding='utf-8') as f:
        f.write(rendered)
    cwd = str(EXPORTS)
    # Run pdflatex twice for references
    pdfname = tex_path.with_suffix('.pdf')
    try:
        subprocess.run(['pdflatex', '-interaction=nonstopmode', tex_path.name], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        subprocess.run(['pdflatex', '-interaction=nonstopmode', tex_path.name], cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    except Exception as e:
        # If pdflatex is not available or fails, raise
        raise RuntimeError(f'pdflatex failed: {e}')
    # Clean aux files
    for ext in ['.aux', '.log', '.out', '.tex']:
        p = tex_path.with_suffix(ext)
        try:
            os.remove(p)
        except Exception:
            pass
    return str(pdfname)
