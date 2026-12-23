import os, hashlib, json
import httpx
from fastapi import HTTPException

async def analyze_tender(tender_text: str) -> dict:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL")
    if not api_key or not model:
        raise HTTPException(status_code=503, detail="AI provider is not configured")
    prompt = """Analyze this Indian public procurement tender. Never invent facts. Return JSON with keys: summary, eligibility (eligible/ineligible/conditional/unknown), mandatory_requirements, financial_requirements, documents, deadlines, risks, clarification_questions. Each finding must include evidence_quote, evidence_location if available, and confidence (high/medium/low). If evidence is absent, explicitly set evidence_not_found. This is decision support, not legal advice.\n\nTENDER TEXT:\n""" + tender_text[:80000]
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post("https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json"},
            json={"model":model,"messages":[{"role":"user","content":prompt}],"response_format":{"type":"json_object"},"temperature":0.1})
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail="AI provider request failed")
    data=response.json()
    try:
        analysis=json.loads(data["choices"][0]["message"]["content"])
    except Exception:
        raise HTTPException(status_code=502, detail="AI returned an unreadable response")
    usage=data.get("usage",{})
    usd_cost=float(usage.get("cost") or 0)
    usd_inr=float(os.getenv("USD_INR_RATE","85"))
    return {"analysis":analysis,"model":model,"input_tokens":int(usage.get("prompt_tokens") or 0),"output_tokens":int(usage.get("completion_tokens") or 0),"cost_paise":round(usd_cost*usd_inr*100),"input_hash":hashlib.sha256(tender_text.encode()).hexdigest()}
