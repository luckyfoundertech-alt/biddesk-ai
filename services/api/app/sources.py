"""Authorized-feed adapter contract. No portal scraping is enabled by default."""
import os
from dataclasses import dataclass
from typing import Protocol

@dataclass
class TenderRecord:
    source: str
    source_tender_id: str
    title: str
    source_url: str
    published_at: str | None = None
    deadline_at: str | None = None
    buyer: str | None = None
    state: str | None = None
    document_url: str | None = None

class TenderAdapter(Protocol):
    source: str
    async def search(self, query: str | None, state: str | None, page: int = 1) -> list[TenderRecord]: ...

class NotConfiguredAdapter:
    def __init__(self, source: str, env_name: str):
        self.source, self.env_name = source, env_name
    @property
    def configured(self) -> bool: return bool(os.getenv(self.env_name))
    async def search(self, query=None, state=None, page=1):
        raise RuntimeError(f"{self.source} authorized feed is not configured")

ADAPTERS = {
    "gem": NotConfiguredAdapter("GeM", "GEM_AUTHORIZED_FEED_URL"),
    "cppp": NotConfiguredAdapter("CPPP", "CPPP_AUTHORIZED_FEED_URL"),
    "state": NotConfiguredAdapter("State portals", "STATE_AUTHORIZED_FEED_URL"),
}
def source_status():
    return [{"source":k,"configured":v.configured,"status":"adapter_validation_required" if v.configured else "not_configured"} for k,v in ADAPTERS.items()]