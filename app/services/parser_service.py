import tempfile
from fastapi import UploadFile
import PyPDF2
import docx2txt
import os

async def extract_text_from_upload(file: UploadFile) -> str:
    suffix = os.path.splitext(file.filename)[1].lower()
    contents = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    text = ''
    try:
        if suffix == '.pdf':
            with open(tmp_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                pages = [p.extract_text() or '' for p in reader.pages]
                text = '\n'.join(pages)
        elif suffix in ('.docx', '.doc'):
            text = docx2txt.process(tmp_path) or ''
        else:
            text = contents.decode('utf-8', errors='ignore')
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass
    return text
