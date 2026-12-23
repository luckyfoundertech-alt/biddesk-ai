import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from .db import get_db
from .security import hash_password, verify_password, issue_token, current_user
from .schemas import RegisterInput, LoginInput, WorkspaceInput, TenderQuery, AnalysisInput
from .ai import analyze_tender

app = FastAPI(title="BidDesk AI API", version="0.2.0")
origins = [x.strip() for x in os.getenv("WEB_ORIGIN", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET","POST","PATCH","DELETE"], allow_headers=["Authorization","Content-Type"])

@app.get("/health")
async def health():
    return {"status":"ok","service":"biddesk-api","version":"0.2.0","database_configured":bool(os.getenv("DATABASE_URL"))}

@app.get("/v1")
async def api_info():
    return {"name":"BidDesk AI","coverage":["gem","cppp","state"],"account_model":"personal-and-multi-company","submission_mode":"human-authorized-official-portal"}

@app.post("/v1/auth/register", status_code=201)
async def register(body: RegisterInput, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text("""INSERT INTO users(email,full_name,password_hash,status) VALUES(:email,:name,:password,'active') RETURNING id,email,full_name"""), {"email":body.email.lower(),"name":body.full_name,"password":hash_password(body.password)})
        user = result.mappings().one()
        workspace = await db.execute(text("""INSERT INTO workspaces(kind,name,owner_user_id) VALUES('personal',:name,:id) RETURNING id"""), {"name":f"{body.full_name}'s workspace","id":user["id"]})
        wid = workspace.scalar_one()
        await db.execute(text("INSERT INTO workspace_members(workspace_id,user_id,role) VALUES(:wid,:uid,'owner')"), {"wid":wid,"uid":user["id"]})
        await db.commit()
        return {"access_token":issue_token(str(user["id"])),"token_type":"bearer","user":{"id":str(user["id"]),"email":user["email"],"full_name":user["full_name"]},"workspace_id":str(wid)}
    except ValueError as e:
        await db.rollback(); raise HTTPException(status_code=400,detail=str(e))
    except Exception as e:
        await db.rollback()
        if "unique" in str(e).lower(): raise HTTPException(status_code=409,detail="Email already registered")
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
