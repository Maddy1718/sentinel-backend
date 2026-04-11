from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- INTERNAL CACHE ---
# This saves the data in the server's memory for 5 minutes
cache = {
    "data": None,
    "last_updated": 0
}

@app.get("/")
async def root():
    return {"message": "Sentinel API is Live", "cache_status": "active" if cache["data"] else "empty"}

@app.get("/api/market")
async def get_market():
    current_time = time.time()
    
    # 1. Check if we have valid data in cache (less than 5 mins old)
    # This prevents the 429 error by not calling the API every time you refresh
    if cache["data"] and (current_time - cache["last_updated"] < 300):
        return cache["data"]

    # 2. Get the API Key
    api_key = os.getenv("CG-U4sQ6SfsZG4skEX7x6TQMQWB")
    
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd", 
        "order": "market_cap_desc", 
        "per_page": 50, # Reduced to 50 for faster loading
        "page": 1,
        "sparkline": "false"
    }
    
    # Use the header format required by CoinGecko Demo Keys
    headers = {
        "x-cg-demo-api-key": api_key,
        "accept": "application/json"
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, headers=headers, timeout=15.0)
            
            if response.status_code == 200:
                data = response.json()
                # Update the cache
                cache["data"] = data
                cache["last_updated"] = current_time
                return data
            
            # 3. Fail-safe: If API fails but we have old data, show the old data!
            if cache["data"]:
                return cache["data"]
                
            return {
                "error": "CoinGecko Rate Limit", 
                "status": response.status_code,
                "hint": "Wait 1 minute and refresh. The API key is active but the server IP is shared."
            }
    except Exception as e:
        return cache["data"] if cache["data"] else {"error": str(e)}