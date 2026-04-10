from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache to avoid being blocked by CoinGecko
cache = {"data": [], "last_fetch": 0}

@app.get("/api/market")
def get_market_data():
    current_time = time.time()
    
    # Return cache if fetched within the last 60 seconds
    if current_time - cache["last_fetch"] < 60 and cache["data"]:
        return cache["data"]

    try:
        url = "https://api.coingecko.com/api/v3/coins/markets"
        params = {
            "vs_currency": "usd",
            "order": "market_cap_desc",
            "per_page": 100,  # <--- CHANGED TO 100
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h"
        }
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 429:
            return cache["data"] # Return old data if rate limited
            
        response.raise_for_status()
        data = response.json()
        
        cache["data"] = data
        cache["last_fetch"] = current_time
        return data
        
    except Exception as e:
        return cache["data"] if cache["data"] else []

import uvicorn
import os

if __name__ == "__main__":
    # Render provides a PORT environment variable, we must use it
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)