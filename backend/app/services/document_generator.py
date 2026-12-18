from io import BytesIO

from docx import Document

from app.schemas.prescription import Prescription

UNCLEAR = "Unclear - requires verification"


def _value(value: str | None) -> str:
    return value.strip() if value and value.strip() else "Not visible / not provided"


def prescription_text(p: Prescription) -> str:
    lines = [
        "AI-TRANSCRIBED PRESCRIPTION — REQUIRES VERIFICATION AGAINST THE ORIGINAL",
        "This transcription is not medical advice. Do not use for treatment until verified by a doctor or authorized reviewer.",
        "",
        f"Patient: {_value(p.patient_name)}",
        f"Date: {_value(p.prescription_date)}",
        f"Doctor: {_value(p.doctor_name)}",
        f"Diagnosis / clinical notes: {_value(p.diagnosis_or_notes)}",
        "",
        "Medicines:",
    ]
    if not p.medicines:
        lines.append("No medicines could be structured from the source.")
    for i, m in enumerate(p.medicines, 1):
        lines.extend([
            f"{i}. Name: {_value(m.name)}",
            f"   Strength: {_value(m.strength)} | Dosage: {_value(m.dosage)}",
            f"   Frequency: {_value(m.frequency)} | Duration: {_value(m.duration)}",
            f"   Route: {_value(m.route)}",
            f"   Instructions: {_value(m.instructions)}",
            f"   Visible source text: {_value(m.source_text)}",
        ])
        uncertain = m.uncertain_fields
        if uncertain:
            lines.append(f"   Requires verification: {', '.join(uncertain)}")
    lines += ["", f"Follow-up: {_value(p.follow_up_instructions)}", f"Additional notes: {_value(p.additional_notes)}"]
    if p.uncertain_fields:
        lines += ["", f"Fields requiring verification: {', '.join(p.uncertain_fields)}"]
    if p.source_text:
        lines += ["", "Transcribed visible text:", p.source_text]
    return "\n".join(lines) + "\n"


def txt_bytes(p: Prescription) -> bytes:
    return prescription_text(p).encode("utf-8")


def docx_bytes(p: Prescription) -> bytes:
    document = Document()
    document.add_heading("AI-Transcribed Prescription", 0)
    warning = document.add_paragraph()
    warning.add_run("REQUIRES VERIFICATION AGAINST THE ORIGINAL. ").bold = True
    warning.add_run("This transcription is not medical advice. Do not use for treatment until verified by a doctor or authorized reviewer.")
    for line in prescription_text(p).splitlines()[3:]:
        if line == "Medicines:":
            document.add_heading(line, level=1)
        elif line:
            document.add_paragraph(line)
    output = BytesIO()
    document.save(output)
    return output.getvalue()

