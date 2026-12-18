from pydantic import BaseModel, Field


class Medicine(BaseModel):
    name: str | None = None
    strength: str | None = None
    dosage: str | None = None
    frequency: str | None = None
    duration: str | None = None
    route: str | None = None
    instructions: str | None = None
    source_text: str | None = None
    uncertain_fields: list[str] = Field(default_factory=list)


class Prescription(BaseModel):
    patient_name: str | None = None
    prescription_date: str | None = None
    doctor_name: str | None = None
    diagnosis_or_notes: str | None = None
    medicines: list[Medicine] = Field(default_factory=list)
    follow_up_instructions: str | None = None
    additional_notes: str | None = None
    source_text: str | None = None
    uncertain_fields: list[str] = Field(default_factory=list)


class ExportRequest(BaseModel):
    prescription: Prescription
    reviewed: bool = False

