import os
from io import BytesIO

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from PIL import Image, UnidentifiedImageError

from app.schemas.prescription import ExportRequest
from app.services.document_generator import docx_bytes, txt_bytes
from app.services.prescription_reader import PrescriptionReadError, extract_prescription

load_dotenv()
MAX_FILE_BYTES = 12 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
app = FastAPI(title="AI Prescription Reader", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(","), allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["*"])


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/prescriptions/extract")
async def extract(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Upload a JPG, PNG, or WEBP image.")
    data = await file.read(MAX_FILE_BYTES + 1)
    if not data:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(413, "Image exceeds the 12 MB limit.")
    try:
        image = Image.open(BytesIO(data))
        image.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(400, "The uploaded file is not a valid image.")
    try:
        return extract_prescription(data, file.content_type)
    except PrescriptionReadError as exc:
        raise HTTPException(503, str(exc)) from exc


def _export(request: ExportRequest):
    if not request.reviewed:
        raise HTTPException(400, "Review the transcription and confirm it against the original before exporting.")
    return request.prescription


@app.post("/api/prescriptions/export/txt")
def export_txt(request: ExportRequest):
    return Response(txt_bytes(_export(request)), media_type="text/plain; charset=utf-8", headers={"Content-Disposition": 'attachment; filename="prescription-transcription.txt"'})


@app.post("/api/prescriptions/export/docx")
def export_docx(request: ExportRequest):
    return Response(docx_bytes(_export(request)), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers={"Content-Disposition": 'attachment; filename="prescription-transcription.docx"'})

