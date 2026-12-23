import os, uuid, hashlib, io
import boto3
from botocore.config import Config
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from .db import get_db
from .security import current_user

router = APIRouter(prefix="/v1/documents", tags=["document-vault"])
MAX_BYTES = int(os.getenv("MAX_DOCUMENT_BYTES", str(20 * 1024 * 1024)))
ALLOWED = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}

def _s3():
    keys = ["S3_ENDPOINT_URL", "S3_BUCKET", "S3_ACCESS_KEY_ID", "S3_SECRET_ACCESS_KEY"]
    if not all(os.getenv(k) for k in keys):
        raise HTTPException(status_code=503, detail="Private object storage is not configured")
    return boto3.client("s3", endpoint_url=os.getenv("S3_ENDPOINT_URL"), aws_access_key_id=os.getenv("S3_ACCESS_KEY_ID"), aws_secret_access_key=os.getenv("S3_SECRET_ACCESS_KEY"), region_name=os.getenv("S3_REGION", "auto"), config=Config(signature_version="s3v4"))

def _extract(data: bytes, mime: str) -> str:
    if mime == "application/pdf":
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data), strict=False).pages)[:500000]
    from docx import Document
    return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)[:500000]

@router.post("", status_code=201)
async def upload_document(workspace_id: str = Form(...), document_type: str = Form("general"), file: UploadFile = File(...), user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    access = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:w AND user_id=:u"), {"w":workspace_id,"u":user["id"]})
    if not access.scalar_one_or_none(): raise HTTPException(status_code=403, detail="Workspace access denied")
    if file.content_type not in ALLOWED: raise HTTPException(status_code=415, detail="Only PDF and DOCX files are accepted")
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES: raise HTTPException(status_code=413, detail="File exceeds upload limit")
    if not data: raise HTTPException(status_code=400, detail="Empty file")
    try: extracted = _extract(data, file.content_type)
    except Exception: raise HTTPException(status_code=422, detail="File could not be parsed; scanned PDFs require OCR")
    digest = hashlib.sha256(data).hexdigest()
    key = f"private/{workspace_id}/{uuid.uuid4().hex}"
    try:
        _s3().put_object(Bucket=os.environ["S3_BUCKET"], Key=key, Body=data, ContentType=file.content_type, ServerSideEncryption="AES256", Metadata={"sha256":digest})
    except HTTPException: raise
    except Exception: raise HTTPException(status_code=502, detail="Secure storage upload failed")
    result = await db.execute(text("""INSERT INTO company_documents(workspace_id,document_type,display_name,storage_key,created_by,mime_type,byte_size,sha256,extracted_text,extraction_status) VALUES(:w,:t,:n,:k,:u,:m,:s,:h,:x,'completed') RETURNING id,display_name,document_type,mime_type,byte_size,sha256,created_at"""), {"w":workspace_id,"t":document_type[:80],"n":(file.filename or "document")[:255],"k":key,"u":user["id"],"m":file.content_type,"s":len(data),"h":digest,"x":extracted})
    await db.commit()
    return dict(result.mappings().one())

@router.get("")
async def list_documents(workspace_id: str, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    access = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:w AND user_id=:u"), {"w":workspace_id,"u":user["id"]})
    if not access.scalar_one_or_none(): raise HTTPException(status_code=403, detail="Workspace access denied")
    rows = await db.execute(text("SELECT id,display_name,document_type,mime_type,byte_size,sha256,extraction_status,created_at FROM company_documents WHERE workspace_id=:w ORDER BY created_at DESC"), {"w":workspace_id})
    return {"items":[dict(r) for r in rows.mappings().all()]}

@router.get("/{document_id}/download")
async def download_document(document_id: str, workspace_id: str, user=Depends(current_user), db: AsyncSession = Depends(get_db)):
    access = await db.execute(text("SELECT 1 FROM workspace_members WHERE workspace_id=:w AND user_id=:u"), {"w":workspace_id,"u":user["id"]})
    if not access.scalar_one_or_none(): raise HTTPException(status_code=403, detail="Workspace access denied")
    row = (await db.execute(text("SELECT storage_key FROM company_documents WHERE id=:d AND workspace_id=:w"), {"d":document_id,"w":workspace_id})).mappings().first()
    if not row: raise HTTPException(status_code=404, detail="Document not found")
    try: url = _s3().generate_presigned_url("get_object", Params={"Bucket":os.environ["S3_BUCKET"],"Key":row["storage_key"]}, ExpiresIn=90)
    except Exception: raise HTTPException(status_code=502, detail="Could not create secure download link")
    return {"url":url,"expires_in_seconds":90}