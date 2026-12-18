# AI Prescription Reader

A standalone prototype that uses Gemini Vision to transcribe prescription images into editable structured text, then exports the human-reviewed version as TXT or DOCX. No database is used. Prescription images and results are processed in memory and are not logged or stored by this app.

## Safety

This tool performs transcription only and is not medical advice. It must not be used to make treatment decisions. The extraction prompt tells Gemini not to guess or complete unclear medicine names, strengths, dosages, frequencies, durations, or instructions. Review every field against the original and have a doctor or authorized reviewer verify it before use. Export is disabled until the reviewer confirms the review; generated files carry a verification warning.

## Requirements

- Python 3.10 or later
- Node.js 18 or later and npm
- Gemini API key from Google AI Studio

## Windows setup

Open two PowerShell terminals from the project root.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Set `GEMINI_API_KEY` in `backend/.env`, then start the API:

```powershell
uvicorn app.main:app --reload
```

The API listens on `http://localhost:8000`; health check: `http://localhost:8000/api/health`.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (usually `http://localhost:5173`). The development server proxies `/api` requests to the local backend. The prototype accepts JPG, PNG, and WEBP images up to 12 MB. PDF upload is not enabled in this initial image-based version.

## Configuration

`backend/.env.example` documents `GEMINI_API_KEY`, `GEMINI_MODEL` (defaults to `gemini-2.5-flash`), and `FRONTEND_ORIGIN`. Never commit `.env` or share the API key. The backend accepts the Gemini key only from its environment and does not return or log it.

## API

- `GET /api/health`
- `POST /api/prescriptions/extract` — multipart image field named `file`
- `POST /api/prescriptions/export/txt` — JSON `{ "prescription": ..., "reviewed": true }`
- `POST /api/prescriptions/export/docx` — same reviewed JSON shape

