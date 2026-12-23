import os
from fastapi import FastAPI, Depends, HTTPException, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from .db import get_db
from .security import hash_password, verify_password, issue_token, current_user
from .schemas import RegisterInput, LoginInput, WorkspaceInput, TenderQuery, AnalysisInput
from .ai import analyze_tender
from .billing import create_order, verify_webhook
from .documents import router as documents_router
from .sources import source_status
from .state_portals import STATE_PORTALS

app = FastAPI(title="BidDesk AI API", version="0.3.0")
app.include_router(documents_router)
origins = [x.strip() for x in os.getenv("WEB_ORIGIN", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET","POST","PATCH","DELETE"], allow_headers=["Authorization","Content-Type"])

@app.get("/health")
async def health():
    return {"status":"ok","service":"biddesk-api","version":"0.3.0","database_configured":bool(os.getenv("DATABASE_URL"))}

@app.get("/v1")
async def api_info():
    return {"name":"BidDesk AI","coverage":["gem","cppp","state"],"account_model":"single-owner-multiple-company-workspaces","submission_mode":"human-authorized-official-portal"}

@app.post("/v1/auth/register", status_code=201)
async def register(body: RegisterInput, db: AsyncSession = Depends(get_db)):
    try:
        email = body.email.lower()
        owner_email = os.getenv("OWNER_EMAIL", "").strip().lower()
        if owner_email and email != owner_email:
            raise HTTPException(status_code=403, detail="Registration is restricted to the configured owner email")
        # Serialize first-account creation so two simultaneous signups cannot create two owners.
        await db.execute(text("SELECT pg_advisory_xact_lock(734829104)"))
        existing = await db.execute(text("SELECT count(*) FROM users"))
        if existing.scalar_one() > 0:
            raise HTTPException(status_code=403, detail="The single owner account is already initialized")
        result = await db.execute(text("""INSERT INTO users(email,full_name,password_hash,status) VALUES(:email,:name,:password,'active') RETURNING id,email,full_name"""), {"email":email,"name":body.full_name,"password":hash_password(body.password)})
        user = result.mappings().one()
        workspace = await db.execute(text("""INSERT INTO workspaces(kind,name,owner_user_id) VALUES('personal',:name,:id) RETURNING id"""), {"name":f"{body.full_name}'s workspace","id":user["id"]})
        wid = workspace.scalar_one()
        await db.execute(text("INSERT INTO workspace_members(workspace_id,user_id,role) VALUES(:wid,:uid,'owner')"), {"wid":wid,"uid":user["id"]})
        await db.commit()
        return {"access_token":issue_token(str(user["id"])),"token_type":"bearer","user":{"id":str(user["id"]),"email":user["email"],"full_name":user["full_name"]},"workspace_id":str(wid)}
    except HTTPException:
        await db.rollback()
        raise
    except ValueError as e:
        await db.rollback()
        raise HTTPException(status_code=400,detail=str(e))
    except Exception as e:
        await db.rollback()
        if "unique" in str(e).lower():
            raise HTTPException(status_code=409,detail="Email already registered")
        raise HTTPException(status_code=500,detail="Registration failed")

@app.post("/v1/auth/login")
async def login(body: LoginInput, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT id,email,full_name,password_hash,status FROM users WHERE email=:email"), {"email":body.email.lower()})
    user = result.mappings().first()
    if not user or not user["password_hash"] or not verify_password(body.password,user["password_hash"]) or user["status"] != "active":
        raise HTTPException(status_code=401,detail="Invalid email or password")
    return {"access_token":issue_token(str(user["id"])),"token_type":"bearer","user":{"id":str(user["id"]),"email":user["email"],"full_name":user["full_name"]}}

@app.get("/v1/auth/me")
async def me(user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT id,email,full_name,status FROM users WHERE id=:id"), {"id":user["id"]})
    row = result.mappings().first()
    if not row: raise HTTPException(status_code=404,detail="User not found")
    return dict(row)

@app.get("/v1/workspaces")
async def workspaces(user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("""SELECT w.id,w.kind,w.name,wm.role FROM workspaces w JOIN workspace_members wm ON wm.workspace_id=w.id WHERE wm.user_id=:uid ORDER BY w.created_at"""), {"uid":user["id"]})
    return {"items":[dict(x) for x in result.mappings().all()]}

@app.post("/v1/workspaces", status_code=201)
async def create_workspace(body: WorkspaceInput, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("INSERT INTO workspaces(kind,name,owner_user_id) VALUES(:kind,:name,:uid) RETURNING id,kind,name"), {"kind":body.kind,"name":body.name,"uid":user["id"]})
    ws = result.mappings().one()
    await db.execute(text("INSERT INTO workspace_members(workspace_id,user_id,role) VALUES(:wid,:uid,'owner')"), {"wid":ws["id"],"uid":user["id"]})
    await db.commit()
    return dict(ws)

@app.post("/v1/tenders/search")
async def search_tenders(query: TenderQuery, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    filters = ["(:source='all' OR source=:source)", "(:state IS NULL OR lower(state)=lower(:state))", "(:q IS NULL OR title ILIKE :like OR buyer ILIKE :like OR department ILIKE :like)"]
    params = {"source":query.source,"state":query.state,"q":query.q,"like":f"%{query.q}%" if query.q else None,"limit":query.page_size,"offset":(query.page-1)*query.page_size}
    where = " AND ".join(filters)
    result = await db.execute(text(f"SELECT id,source,source_tender_id,title,buyer,department,state,category,estimated_value,emd_amount,published_at,deadline_at,source_url,document_url FROM tenders WHERE {where} ORDER BY deadline_at ASC NULLS LAST LIMIT :limit OFFSET :offset"),params)
    rows = [dict(x) for x in result.mappings().all()]
    return {"items":rows,"page":query.page,"page_size":query.page_size,"status":"ok" if rows else "no_matching_ingested_tenders"}

@app.post("/v1/ai/analyze")
async def ai_analysis(body: AnalysisInput, user=Depends(current_user)):
    return {"status":"completed","analysis":await analyze_tender(body.tender_text)}

@app.get("/v1/admin/overview")
async def admin_overview(user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    role = await db.execute(text("SELECT is_platform_admin FROM users WHERE id=:uid"),{"uid":user["id"]})
    if not role.scalar_one_or_none(): raise HTTPException(status_code=403,detail="Platform admin access required")
    stats = await db.execute(text("""SELECT (SELECT count(*) FROM users) users,(SELECT count(*) FROM workspaces) workspaces,(SELECT count(*) FROM tenders) tenders,(SELECT count(*) FROM payments WHERE status='captured') captured_payments"""))
    return dict(stats.mappings().one())

@app.get("/v1/billing/plans")
async def billing_plans(db: AsyncSession = Depends(get_db)):
    rows = await db.execute(text("SELECT id,name,monthly_price_paise,limits FROM plans WHERE active=true ORDER BY monthly_price_paise"))
    return {"items":[dict(r) for r in rows.mappings().all()]}

@app.get("/v1/billing/subscriptions")
async def billing_subscriptions(workspace_id: str, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    access = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:w AND user_id=:u"), {"w":workspace_id,"u":user["id"]})
    if not access.scalar_one_or_none(): raise HTTPException(status_code=403,detail="Workspace access denied")
    rows = await db.execute(text("""SELECT s.id,s.plan_id,p.name AS plan_name,s.status,s.current_period_start,s.current_period_end,s.created_at FROM subscriptions s JOIN plans p ON p.id=s.plan_id WHERE s.workspace_id=:w ORDER BY s.created_at DESC LIMIT 20"""), {"w":workspace_id})
    return {"items":[dict(r) for r in rows.mappings().all()]}

@app.post("/v1/billing/orders", status_code=201)
async def billing_order(workspace_id: str, plan_id: str, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    member = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:wid AND user_id=:uid"), {"wid":workspace_id,"uid":user["id"]})
    if not member.scalar_one_or_none(): raise HTTPException(status_code=403,detail="Workspace access denied")
    plan = await db.execute(text("SELECT id,monthly_price_paise FROM plans WHERE id=:pid AND active=true"), {"pid":plan_id})
    p = plan.mappings().first()
    if not p: raise HTTPException(status_code=404,detail="Plan not found")
    order = await create_order(int(p["monthly_price_paise"]), f"bd-{workspace_id[:8]}-{plan_id}", {"workspace_id":workspace_id,"plan_id":plan_id})
    await db.execute(text("""INSERT INTO payments(workspace_id,plan_id,provider_order_id,amount_paise,currency,status) VALUES(:wid,:plan,:oid,:amount,'INR','created')"""), {"wid":workspace_id,"plan":plan_id,"oid":order["id"],"amount":order["amount"]})
    await db.commit()
    return {"order_id":order["id"],"amount":order["amount"],"currency":order["currency"],"razorpay_key_id":os.getenv("RAZORPAY_KEY_ID")}

@app.post("/v1/billing/razorpay/webhook")
async def razorpay_webhook(request: Request, db: AsyncSession = Depends(get_db), x_razorpay_signature: str | None = Header(default=None)):
    raw = await request.body()
    payload = verify_webhook(raw,x_razorpay_signature)
    event_id = request.headers.get("x-razorpay-event-id")
    if not event_id: raise HTTPException(status_code=400,detail="Missing event id")
    event = payload.get("event")
    payment_entity = payload.get("payload",{}).get("payment",{}).get("entity",{})
    order_id = payment_entity.get("order_id")
    payment_id = payment_entity.get("id")
    if not order_id or event not in ("payment.captured","payment.failed"):
        return {"received":True,"processed":False}
    import hashlib
    inserted = await db.execute(text("""INSERT INTO billing_webhook_events(event_id,event_type,provider_order_id,payload_hash) VALUES(:id,:type,:order,:hash) ON CONFLICT(event_id) DO NOTHING RETURNING event_id"""), {"id":event_id,"type":event,"order":order_id,"hash":hashlib.sha256(raw).hexdigest()})
    if not inserted.scalar_one_or_none():
        await db.rollback()
        return {"received":True,"processed":False,"duplicate":True}
    status = "captured" if event == "payment.captured" else "failed"
    payment = await db.execute(text("""UPDATE payments SET status=:status,provider_payment_id=COALESCE(:payment_id,provider_payment_id) WHERE provider_order_id=:order_id RETURNING id,workspace_id,plan_id"""), {"status":status,"payment_id":payment_id,"order_id":order_id})
    p = payment.mappings().first()
    if p and status == "captured" and p["plan_id"]:
        await db.execute(text("""UPDATE subscriptions SET status='expired' WHERE workspace_id=:w AND status='active'"""), {"w":p["workspace_id"]})
        sub = await db.execute(text("""INSERT INTO subscriptions(workspace_id,plan_id,status,current_period_start,current_period_end) VALUES(:w,:plan,'active',now(),now()+interval '30 days') RETURNING id"""), {"w":p["workspace_id"],"plan":p["plan_id"]})
        await db.execute(text("UPDATE payments SET subscription_id=:sid WHERE id=:pid"), {"sid":sub.scalar_one(),"pid":p["id"]})
    await db.execute(text("UPDATE billing_webhook_events SET processed_at=now() WHERE event_id=:id"), {"id":event_id})
    await db.commit()
    return {"received":True,"processed":bool(p),"duplicate":False}

@app.post("/v1/billing/subscriptions/{subscription_id}/cancel")
async def cancel_subscription(subscription_id: str, workspace_id: str, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    access = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:w AND user_id=:u"), {"w":workspace_id,"u":user["id"]})
    if not access.scalar_one_or_none(): raise HTTPException(status_code=403,detail="Workspace access denied")
    result = await db.execute(text("""UPDATE subscriptions SET status='cancelled' WHERE id=:id AND workspace_id=:w AND status IN ('active','trialing') RETURNING id,status"""), {"id":subscription_id,"w":workspace_id})
    row=result.mappings().first()
    if not row: raise HTTPException(status_code=404,detail="Active subscription not found")
    await db.commit()
    return dict(row)

@app.get("/v1/sources/status")
async def tender_source_status(user=Depends(current_user)):
    return {"items":source_status(),"live_data_claimed":False}

@app.get("/v1/admin/usage")
async def admin_usage(user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    admin = await db.execute(text("SELECT is_platform_admin FROM users WHERE id=:uid"), {"uid":user["id"]})
    if not admin.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="Platform admin access required")
    result = await db.execute(text("""SELECT feature,COUNT(*) requests,COALESCE(SUM(input_tokens),0) input_tokens,COALESCE(SUM(output_tokens),0) output_tokens,COALESCE(SUM(cost_paise),0) cost_paise FROM ai_usage_logs GROUP BY feature ORDER BY requests DESC"""))
    return {"items":[dict(r) for r in result.mappings().all()]}


@app.get("/v1/sources/portals")
async def tender_portal_directory(user=Depends(current_user)):
    return {"items":STATE_PORTALS,"count":len(STATE_PORTALS),"notice":"Official portal directory only; not a live tender feed."}
