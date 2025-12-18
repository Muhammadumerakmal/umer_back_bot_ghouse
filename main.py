"""Content indexing script for RAG pipeline."""

import requests
import xml.etree.ElementTree as ET
import trafilatura
from dotenv import load_dotenv
import os
import hashlib

from app.services.qdrant_service import add_document, ensure_collection_exists
from app.config import settings

# Load environment variables
load_dotenv()


def get_all_sitemap_urls(sitemap_url: str):
    """Fetch all URLs from sitemap."""
    try:
        xml = requests.get(sitemap_url).text
        root = ET.fromstring(xml)
        urls = []
        
        for child in root:
            loc_tag = child.find("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
            if loc_tag is not None:
                urls.append(loc_tag.text)
        
        print(f"\n✓ Found {len(urls)} URLs in sitemap")
        for u in urls:
            print(f"  - {u}")
        
        return urls
    except Exception as e:
        print(f"✗ Error fetching sitemap: {e}")
        return []


def extract_text_from_url(url: str) -> str:
    """Extract clean text from URL using Trafilatura."""
    try:
        html = requests.get(url).text
        text = trafilatura.extract(html)
        
        if not text:
            print(f"  ⚠ No text found at {url}")
            return ""
        
        return text
    except Exception as e:
        print(f"  ✗ Error extracting text from {url}: {e}")
        return ""


def chunk_text(text: str, max_chars: int = 1200):
    """Split text into chunks at sentence boundaries."""
    chunks = []
    
    while len(text) > max_chars:
        # Find last period within max_chars
        split_pos = text[:max_chars].rfind(".")
        
        if split_pos == -1:
            split_pos = max_chars
        else:
            split_pos += 1  # Include the period
        
        chunk = text[:split_pos].strip()
        if chunk:
            chunks.append(chunk)
        
        text = text[split_pos:].strip()
    
    # Add remaining text
    if text:
        chunks.append(text)
    
    return chunks


def generate_chunk_id(url: str, chunk_index: int) -> str:
    """Generate a unique ID for a chunk."""
    unique_string = f"{url}_{chunk_index}"
    return hashlib.md5(unique_string.encode()).hexdigest()


async def index_content():
    """Main indexing function."""
    print("\n" + "="*60)
    print("RAG Content Indexing Pipeline")
    print("="*60)
    
    # Ensure collection exists
    print("\n📦 Ensuring Qdrant collection exists...")
    ensure_collection_exists()
    print("✓ Collection ready")
    
    # Get URLs from sitemap
    print(f"\n🔍 Fetching URLs from sitemap: {settings.SITEMAP_URL}")
    urls = get_all_sitemap_urls(settings.SITEMAP_URL)
    
    if not urls:
        print("✗ No URLs found. Exiting.")
        return
    
    # Process each URL
    print(f"\n📄 Processing {len(urls)} pages...")
    total_chunks = 0
    
    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}] Processing: {url}")
        
        # Extract text
        # Rewrite URL for local indexing if needed
        # Mapping: https://your-docusaurus-site.example.com -> http://localhost:3001
        # And ensure we hit the index.html for directories
        target_url = url
        if "your-docusaurus-site.example.com" in target_url:
            target_url = target_url.replace("https://your-docusaurus-site.example.com", "http://localhost:3001")
            
            # Handle directory paths (no extension) by appending /index.html
            if not target_url.endswith(".html") and not target_url.endswith(".xml") and not target_url.endswith("/"):
                target_url += "/index.html"
            elif target_url.endswith("/"):
                target_url += "index.html"
                
            print(f"  ↪ Rewriting URL to: {target_url}")

        text = extract_text_from_url(target_url)
        if not text:
            # Try original if rewrite failed (or if it wasn't rewritten)
            if target_url != url:
                 print(f"  ⚠ Local fetch failed, trying original URL...")
                 text = extract_text_from_url(url)
                 
            if not text:
                continue
        
        # Chunk text
        chunks = chunk_text(text)
        print(f"  ✓ Created {len(chunks)} chunks")
        
        # Index each chunk
        for chunk_idx, chunk in enumerate(chunks):
            chunk_id = generate_chunk_id(url, chunk_idx)
            
            try:
                await add_document(
                    text=chunk,
                    url=url,
                    doc_id=chunk_id
                )
                total_chunks += 1
            except Exception as e:
                print(f"  ✗ Error indexing chunk {chunk_idx}: {e}")
        
        print(f"  ✓ Indexed {len(chunks)} chunks from this page")
    
    print("\n" + "="*60)
    print(f"✓ Indexing complete! Total chunks indexed: {total_chunks}")
    print("="*60)


if __name__ == "__main__":
    import asyncio
    asyncio.run(index_content())
