from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI()

# Enable CORS so your mobile app can communicate with Render
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Replace this with the key you copied from RapidAPI
RAPID_API_KEY = "b4cee0d246msh997326361ba93a5p1d5434jsnf892d63e9a27"
RAPID_API_HOST = "coingecko.p.rapidapi.com"

@app.get("/")
async def health_check():
    return {"status": "online", "gateway": "RapidAPI Proxy Active"}

@app.get("/api/market")
async def get_market_data():
    url = f"https://{RAPID_API_HOST}/coins/markets"
    
    # These parameters match your existing CoinGecko setup
    params = {
        "vs_currency": "usd",
        "page": "1",
        "per_page": 100,
        "order": "market_cap_desc",
        "sparkline": "false",
        "price_change_percentage": "24h"
    }
    
    headers = {
        "X-RapidAPI-Key": RAPID_API_KEY,
        "X-RapidAPI-Host": RAPID_API_HOST
    }

    try:
        async with httpx.AsyncClient() as client:
            # We call RapidAPI instead of calling CoinGecko directly
            response = await client.get(url, headers=headers, params=params, timeout=15.0)
            
            # If everything is okay, return the data
            if response.status_code == 200:
                return response.json()
            
            # If RapidAPI is limited, return a friendly error message
            return {"error": "API Gateway busy", "status": response.status_code}
            
    except Exception as e:
        return {"error": "Connection failed", "details": str(e)}