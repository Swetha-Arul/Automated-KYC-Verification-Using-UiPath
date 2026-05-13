import os
import httpx
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from app.auth import get_current_user
from app.database import kyc_collection, customers_collection
from app.config import UPLOAD_DIR, UIPATH_WEBHOOK_URL
from app.schemas import ALLOWED_DOC_TYPES, KYCStatusResponse

router = APIRouter(prefix="/kyc", tags=["KYC"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

DOC_NAME_MAP = {
    "aadhar_card": "Aadhaar",
    "pan_card": "PAN",
    "license": "DL",
    "passport": "Passport",
    "voter_id": "VoterID",
    "ration_card": "RationCard",
    "bank_passbook": "BankPassbook",
}

# ---- 🔒 Protected ----
@router.get("/customer/{customer_id}")
async def get_customer(customer_id: str, user: dict = Depends(get_current_user)):
    customer = await customers_collection.find_one(
        {"customer_id": customer_id}, {"_id": 0}
    )
    if not customer:
        raise HTTPException(404, "Customer ID not found")
    return customer


# ---- INTERNAL ----
@router.get("/internal/customer/{customer_id}")
async def get_customer_internal(customer_id: str):
    customer = await customers_collection.find_one(
        {"customer_id": customer_id}, {"_id": 0}
    )
    if not customer:
        raise HTTPException(404, "Customer ID not found")
    return customer



# ---- Pending customers ----
@router.get("/internal/pending")
async def get_pending_customers():
    records = await kyc_collection.find({"status": "processing"}).to_list(100)

    result = []
    for r in records:
        customer = await customers_collection.find_one(
            {"customer_id": r.get("customer_id")}
        )

        if customer and customer.get("kyc_status") in ["requested", "processing"]:
            result.append({
                "customer_id": r.get("customer_id"),
                "documents": r.get("documents", {}),
                "status": r.get("status")
            })

    return result

# ---- Upload ----
@router.post("/upload")
async def upload_document(
    customer_id: str = Form(...),
    doc_type: str = Form(...),
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    if doc_type not in ALLOWED_DOC_TYPES:
        raise HTTPException(400, f"doc_type must be {ALLOWED_DOC_TYPES}")

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"Only {ALLOWED_EXTENSIONS} allowed")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(413, "Max 5MB allowed")

    record = await kyc_collection.find_one({"customer_id": customer_id})
    if record and record.get("status") == "processing":
        raise HTTPException(400, "Cannot upload while processing")

    if record and record.get("status") in ("verified", "rejected"):
        await kyc_collection.update_one(
            {"customer_id": customer_id},
            {"$set": {"documents": {}, "status": "pending"}}
        )

        # 🔥 sync reset
        await customers_collection.update_one(
            {"customer_id": customer_id},
            {"$set": {"kyc_status": "pending"}}
        )

    customer_dir = os.path.join(UPLOAD_DIR, customer_id)
    os.makedirs(customer_dir, exist_ok=True)

    display_name = DOC_NAME_MAP.get(doc_type, doc_type)
    filename = f"{display_name}{ext}"
    file_path = os.path.join(customer_dir, filename)

    with open(file_path, "wb") as f:
        f.write(contents)

    await kyc_collection.update_one(
        {"customer_id": customer_id},
        {
            "$set": {
                f"documents.{doc_type}": filename,
                "user_email": user["email"],
                "updated_at": datetime.now(timezone.utc),
            },
            "$setOnInsert": {
                "status": "pending",
                "submitted_at": datetime.now(timezone.utc),
            },
        },
        upsert=True,
    )

    return {"message": "Uploaded", "filename": filename}


# ---- Delete ----
@router.delete("/upload")
async def remove_document(
    customer_id: str = Form(...),
    doc_type: str = Form(...),
    user: dict = Depends(get_current_user),
):
    record = await kyc_collection.find_one({"customer_id": customer_id})

    if not record or doc_type not in record.get("documents", {}):
        raise HTTPException(404, "Document not found")

    if record.get("status") == "processing":
        raise HTTPException(400, "Cannot delete while processing")

    filename = record["documents"][doc_type]
    file_path = os.path.join(UPLOAD_DIR, customer_id, filename)

    if os.path.exists(file_path):
        os.remove(file_path)

    await kyc_collection.update_one(
        {"customer_id": customer_id},
        {
            "$unset": {f"documents.{doc_type}": ""},
            "$set": {"updated_at": datetime.now(timezone.utc)},
        },
    )

    return {"message": "Deleted"}


# ---- Submit ----
@router.post("/submit")
async def submit_for_verification(
    customer_id: str = Form(...),
    user: dict = Depends(get_current_user),
):
    record = await kyc_collection.find_one({"customer_id": customer_id})

    if not record:
        raise HTTPException(404, "Upload documents first")

    if record.get("status") == "processing":
        raise HTTPException(400, "Already processing")

    # ✅ update BOTH collections
    await kyc_collection.update_one(
        {"customer_id": customer_id},
        {"$set": {"status": "processing"}}
    )

    await customers_collection.update_one(
        {"customer_id": customer_id},
        {"$set": {"kyc_status": "processing"}}
    )

    # 🔥 Trigger UiPath
    if UIPATH_WEBHOOK_URL:
        async with httpx.AsyncClient() as client:
            await client.post(
                UIPATH_WEBHOOK_URL,
                json={"customer_id": customer_id}
            )

    return {"message": "Verification started"}


# ---- Status ----
@router.get("/status/{customer_id}", response_model=KYCStatusResponse)
async def get_status(customer_id: str, user: dict = Depends(get_current_user)):
    record = await kyc_collection.find_one({"customer_id": customer_id})

    if not record:
        raise HTTPException(404, "Not found")

    return KYCStatusResponse(
        customer_id=customer_id,
        status=record.get("status", "pending"),
        documents=list(record.get("documents", {}).keys()),
        submitted_at=record.get("submitted_at"),
        verified_at=record.get("verified_at"),
    )


# ---- Callback (UiPath) ----
@router.post("/callback")
async def callback(customer_id: str = Form(...), status_value: str = Form(...)):

    # 1. Update KYC collection (existing behavior)
    await kyc_collection.update_one(
        {"customer_id": customer_id},
        {
            "$set": {
                "status": status_value,
                "verified_at": datetime.now(timezone.utc)
            }
        }
    )

    # ✅ 2. UPDATE customers_collection (ADD THIS)
    await customers_collection.update_one(
        {"customer_id": customer_id},
        {
            "$set": {
                "kyc_status": status_value
            }
        }
    )

    # ✅ 3. DELETE from kyc_collection AFTER processing
    await kyc_collection.delete_one(
        {"customer_id": customer_id}
    )

    return {"message": "Updated"}
