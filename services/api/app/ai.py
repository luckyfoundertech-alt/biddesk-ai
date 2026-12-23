import os
import httpx
from fastapi import HTTPException

async def analyze_tender(tender_text: str) -> dict:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL")
    if not api_key or not model:
        raise HTTPException(status_code=503, detail="AI provider is not configured")
    prompt = """Analyze this Indian public procurement tender. Do not invent facts. Return JSON with keys: summary, eligibility (eligible/ineligible/conditional/unknown), mandatory_requirements (array), financial_requirements (array), documents (array), deadlines (array), risks (array), clarification_questions (array). Every finding must include a short evidence quote or say evidence_not_found. This is decision support, not legal advice. Tender text:\n""" + tender_text[:80000]
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_object"}, "temperature": 0.1},
        )
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="AI provider request failed")
    data = response.json()
    try:
        import json
        return json.loads(data["choices"][0]["message"]["content"])
    except Exception:
        raise HTTPException(status_code=502, detail="AI returned an unreadable response")
