from pydantic import BaseModel, EmailStr, Field
from typing import Literal

class RegisterInput(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=10, max_length=128)

class LoginInput(BaseModel):
    email: EmailStr
    password: str

class WorkspaceInput(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    kind: Literal["personal", "company"] = "personal"

class TenderQuery(BaseModel):
    q: str | None = Field(default=None, max_length=200)
    source: Literal["all", "gem", "cppp", "state"] = "all"
    state: str | None = Field(default=None, max_length=80)
    page: int = Field(default=1, ge=1, le=500)
    page_size: int = Field(default=20, ge=1, le=100)

class AnalysisInput(BaseModel):
    workspace_id: str
    title: str = Field(default="Tender analysis", min_length=2, max_length=200)
    tender_text: str = Field(min_length=100, max_length=80000)
