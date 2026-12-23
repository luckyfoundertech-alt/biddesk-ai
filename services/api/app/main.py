from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI(title="BidDesk AI API", version="0.1.0")

# Set explicit production origins via environment before deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8081"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

class TenderQuery(BaseModel):
    q: str | None = Field(default=None, max_length=200)
    source: Literal["all", "gem", "cppp", "state"] = "all"
    state: str | None = None
    page: int = Field(default=1, ge=1, le=500)
    page_size: int = Field(default=20, ge=1, le=100)

@app.get("/health")
def health():
    return {"status": "ok", "service": "biddesk-api", "version": "0.1.0"}

@app.get("/v1")
def api_info():
    return {
        "name": "BidDesk AI",
        "coverage": ["gem", "cppp", "state"],
        "account_model": "personal-and-multi-company",
        "submission_mode": "human-authorized-official-portal",
    }

@app.post("/v1/tenders/search")
def search_tenders(query: TenderQuery):
    # Data adapters and database-backed search are intentionally not mocked as live.
    # Return an explicit not-configured state until authorized source adapters are enabled.
    return {
        "items": [],
        "page": query.page,
        "page_size": query.page_size,
        "total": 0,
        "status": "sources_not_configured",
        "message": "Tender source connectors are not configured yet.",
    }
