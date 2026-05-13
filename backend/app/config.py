import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "kyc_db")
JWT_SECRET = os.getenv("JWT_SECRET", "change-this-to-a-strong-random-secret-key")
JWT_ALGORITHM = "HS256"
JWT_EXPIRY_MINUTES = 60
UIPATH_WEBHOOK_URL = os.getenv("UIPATH_WEBHOOK_URL", "")
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
