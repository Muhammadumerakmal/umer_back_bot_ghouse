
from qdrant_client import QdrantClient
from app.config import settings
import inspect

print(f"QdrantClient imported from: {QdrantClient}")

try:
    client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    print("Client initialized.")
    print(f"Has 'search' attribute: {hasattr(client, 'search')}")
    print(f"Has 'query_points' attribute: {hasattr(client, 'query_points')}")
    
    # List public methods
    methods = [m for m in dir(client) if not m.startswith('_')]
    print(f"Public methods: {methods}")
    
except Exception as e:
    print(f"Error initializing: {e}")
