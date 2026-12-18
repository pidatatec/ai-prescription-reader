import json
import os
from io import BytesIO

from google import genai
from google.genai import types

from app.schemas.prescription import Prescription

PROMPT = """Transcribe this prescription faithfully into the requested JSON schema. This is transcription only, not medical advice.
Never infer, complete, normalize to a likely drug, or guess a medicine, strength, dose, frequency, duration, route, or instruction. For unreadable or absent values use null. Put every unclear field name in uncertain_fields and use the exact value 'Unclear - requires verification' when text is visibly present but unreadable. Preserve visible wording in source_text and medicine source_text; normalized English must not change meaning. Do not recommend alternatives or calculate doses. Return only JSON with keys: patient_name, prescription_date, doctor_name, diagnosis_or_notes, medicines (array of objects with name, strength, dosage, frequency, duration, route, instructions, source_text, uncertain_fields), follow_up_instructions, additional_notes, source_text, uncertain_fields."""


class PrescriptionReadError(Exception):
    pass


def extract_prescription(image_bytes: bytes, mime_type: str) -> Prescription:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise PrescriptionReadError("Gemini is not configured. Set GEMINI_API_KEY in backend/.env.")
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            contents=[PROMPT, types.Part.from_bytes(data=image_bytes, mime_type=mime_type)],
            config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
        )
        data = json.loads(response.text or "")
        return Prescription.model_validate(data)
    except Exception as exc:
        # Avoid exposing provider responses, request contents, or credentials.
        raise PrescriptionReadError("Prescription extraction failed. Check the image and Gemini configuration, then try again.") from exc

