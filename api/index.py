from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx  # Better for Async FastAPI than 'requests'
import time
import asyncio

# The 'app' instance must be at the top level
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Cache (Note: In Serverless, this reset when the function "cold starts")
cache = {"data": [], "last_fetch": 0}

@app.get("/")
async def root():
    return {"message": "Sentinel Core API is live", "status": "online"}

@app.get("/api/market")
async def get_market_data():
    current_time = time.time()
    
    # 1. Check Cache (60 seconds)
    if current_time - cache["last_fetch"] < 60 and cache["data"]:
        return cache["data"]

    # 2. Fetch from CoinGecko
    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 100,
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h"
        }
        
        # Using httpx for better async performance on Vercel
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=10.0)
        
        # Handle Rate Limiting (CoinGecko Free Tier is strict)
        if response.status_code == 429:
            return cache["data"] if cache["data"] else {"error": "Rate limited, try again later"}
            
        response.raise_for_status()
        data = response.json()
        
        # 3. Update Cache
        cache["data"] = data
        cache["last_fetch"] = current_time
        return data
        
    except Exception as e:
        # Fallback to cache or empty list
        print(f"Error fetching data: {e}")
        return cache["data"] if cache["data"] else []

# Do NOT use app.run() or uvicorn.run() here. 
# Vercel handles the execution automatically.