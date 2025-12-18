"""Qdrant vector database service."""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
import cohere
from typing import List, Dict, Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)

# Initialize clients with error handling
qdrant: Optional[QdrantClient] = None
qdrant_available = False

try:
    qdrant = QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY,
        timeout=10
    )
    # Test connection
    qdrant.get_collections()
    qdrant_available = True
    logger.info("Qdrant connection successful")
except Exception as e:
    logger.warning(f"Qdrant not available: {e}. RAG queries will return mock responses.")
    qdrant_available = False

cohere_client = cohere.ClientV2(api_key=settings.COHERE_API_KEY)


def ensure_collection_exists():
    """Ensure the Qdrant collection exists."""
    if not qdrant_available or not qdrant:
        return
    
    try:
        qdrant.get_collection(settings.QDRANT_COLLECTION_NAME)
    except Exception:
        # Collection doesn't exist, create it
        try:
            qdrant.create_collection(
                collection_name=settings.QDRANT_COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=settings.VECTOR_DIMENSION,
                    distance=Distance.COSINE
                )
            )
            logger.info(f"Created Qdrant collection: {settings.QDRANT_COLLECTION_NAME}")
        except Exception as e:
            logger.error(f"Failed to create collection: {e}")



def embed_text(text: str) -> List[float]:
    """Embed text using Cohere."""
    response = cohere_client.embed(
        model=settings.EMBED_MODEL,
        input_type="search_document",
        texts=[text],
        embedding_types=["float"]
    )
    return response.embeddings.float_[0]


def embed_query(query: str) -> List[float]:
    """Embed query using Cohere."""
    response = cohere_client.embed(
        model=settings.EMBED_MODEL,
        input_type="search_query",
        texts=[query],
        embedding_types=["float"]
    )
    return response.embeddings.float_[0]


async def search_similar_chunks(query: str, limit: int = 5) -> List[Dict]:
    """Search for similar text chunks in Qdrant."""
    # Return mock data if Qdrant is unavailable
    if not qdrant_available or not qdrant:
        logger.warning("Qdrant unavailable, returning mock response")
        return [{
            "text": "Qdrant is not connected. Please configure Qdrant credentials to enable RAG search. "
                    "For now, you can still use authentication, personalization, and translation features!",
            "url": "https://umer-g.vercel.app/docs/intro",
            "score": 1.0
        }]
    
    ensure_collection_exists()
    
    try:
        # Embed the query
        query_vector = embed_query(query)
        
        # Search in Qdrant
        search_result = qdrant.query_points(
            collection_name=settings.QDRANT_COLLECTION_NAME,
            query=query_vector,
            limit=limit
        ).points
        
        # Format results
        chunks = []
        for hit in search_result:
            chunks.append({
                "text": hit.payload.get("text", ""),
                "url": hit.payload.get("url", ""),
                "score": hit.score
            })
        
        return chunks if chunks else [{"text": "No content indexed yet. Run the indexing script first.", "url": "", "score": 0.0}]
    except Exception as e:
        logger.error(f"Search error: {e}")
        return [{"text": f"Search error: {str(e)}", "url": "", "score": 0.0}]



async def add_document(text: str, url: str, doc_id: str):
    """Add a document chunk to Qdrant."""
    if not qdrant_available or not qdrant:
        logger.warning("Qdrant unavailable, skipping document addition")
        return
    
    ensure_collection_exists()
    
    try:
        # Embed the text
        vector = embed_text(text)
        
        # Create point
        point = PointStruct(
            id=doc_id,
            vector=vector,
            payload={
                "text": text,
                "url": url
            }
        )
        
        # Upload to Qdrant
        qdrant.upsert(
            collection_name=settings.QDRANT_COLLECTION_NAME,
            points=[point]
        )
    except Exception as e:
        logger.error(f"Failed to add document: {e}")

