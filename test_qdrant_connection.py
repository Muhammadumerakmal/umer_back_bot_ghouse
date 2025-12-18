
import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

# Load env vars
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

print(f"QDRANT_URL found: {'Yes' if QDRANT_URL else 'No'}")
print(f"QDRANT_API_KEY found: {'Yes' if QDRANT_API_KEY else 'No'}")

if not QDRANT_URL or not QDRANT_API_KEY:
    print("Missing credentials in .env file")
    exit(1)

try:
    print(f"Attempting to connect to {QDRANT_URL}...")
    client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    
    # Try to list collections to verify auth
    collections = client.get_collections()
    print("Successfully connected to Qdrant!")
    print(f"Collections: {collections}")
except Exception as e:
    print(f"Connection failed: {str(e)}")
