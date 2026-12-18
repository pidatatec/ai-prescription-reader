from app.schemas.prescription import Medicine, Prescription
from app.services.document_generator import docx_bytes, txt_bytes


def sample():
    return Prescription(
        patient_name="Example",
        medicines=[Medicine(name="Unclear - requires verification", uncertain_fields=["name"])],
    )


def test_txt_marks_ai_transcription_and_preserves_uncertainty():
    text = txt_bytes(sample()).decode("utf-8")
    assert "AI-TRANSCRIBED" in text
    assert "REQUIRES VERIFICATION AGAINST THE ORIGINAL" in text
    assert "Unclear - requires verification" in text


def test_docx_is_generated():
    content = docx_bytes(sample())
    assert content.startswith(b"PK")
    assert len(content) > 500

