
import requests
import json

url = "http://localhost:8000/api/chat/query"
payload = {
    "query": "What is physical AI?",
    "history": []
}
headers = {
    "Content-Type": "application/json"
}

try:
    print(f"Sending query to {url}...")
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    
    data = response.json()
    print("\n✅ Verification Successful!")
    print(f"Response: {data['response'][:100]}...")  # Show first 100 chars
    
    # Check if context_chunks are present (indicating RAG worked)
    if data.get('context_chunks'):
        print(f"\n📚 Sources found: {len(data['context_chunks'])}")
        for i, source in enumerate(data['context_chunks'][:3]):
            print(f"  {i+1}. {source.get('url', 'No URL')}")
    else:
        print("\n⚠️ No context_chunks returned - RAG might not be working correctly.")

except Exception as e:
    print(f"\n❌ verification Failed: {e}")
    if 'response' in locals():
        print(f"Status Code: {response.status_code}")
        print(f"Response Text: {response.text}")
