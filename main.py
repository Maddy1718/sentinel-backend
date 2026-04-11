from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os

# THIS LINE DEFINE THE 'app' THAT RENDER IS LOOKING FOR
app = FastAPI()

# Enable CORS for your mobile app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Sentinel API is Live", "status": "online"}

@app.get("/api/market")
async def get_market():
    api_key = os.getenv("CG-U4sQ6SfsZG4skEX7x6TQMQWB")
    url = "https://api.coingecko.com/api/v3/coins/markets"
    
    params = {
        "vs_currency": "usd", 
        "order": "market_cap_desc", 
        "per_page": 100, 
        "page": 1,
        "sparkline": "false"
    }
    
    headers = {"x-cg-demo-api-key": api_key} if api_key else {}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, headers=headers, timeout=10.0)
            if response.status_code == 200:
                return response.json()
            return {"error": "CoinGecko Error", "status": response.status_code}
    except Exception as e:
        return {"error": str(e)}