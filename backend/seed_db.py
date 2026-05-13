"""
Seed MongoDB with customer data from KYC_Database.xlsx

Run:  python seed_db.py
"""

import asyncio
import openpyxl
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "kyc_db")


async def seed():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    customers = db["customers"]

    # Clear existing data
    await customers.delete_many({})

    wb = openpyxl.load_workbook("KYC_Database.xlsx")
    ws = wb.active

    headers = [cell.value for cell in ws[1]]
    print(f"Found columns: {headers}")

    docs = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        doc = {
            "customer_id": str(row[0]),
            "name": str(row[1]),
            "dob": row[2].isoformat() if row[2] else None,
            "aadhaar": str(row[3]),
            "pan": str(row[4]),
            "license": str(row[5]),
            "passport": str(row[6]),
            "voter_id": str(row[7]),
            "ration_card": str(row[8]),
            "bank_account": str(row[9]),
            "email": str(row[10]),
            "kyc_status": "pending",  
        }
        docs.append(doc)

    result = await customers.insert_many(docs)
    print(f"Inserted {len(result.inserted_ids)} customer records into '{DATABASE_NAME}.customers'")

    # Create index on customer_id for fast lookups
    await customers.create_index("customer_id", unique=True)
    print("Created unique index on customer_id")

    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
