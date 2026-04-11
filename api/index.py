@app.get("/api/market")
async def get_market_data():
    # 1. Get the key from the Environment Variable we will set in Render
    api_key = os.getenv("CG_API_KEY")
    
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 100,
        "page": 1,
        "sparkline": "false"
    }
    
    # 2. Add the key to the headers
    headers = {
        "accept": "application/json",
        "CG-U4sQ6SfsZG4skEX7x6TQMQWB": api_key if api_key else ""
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, headers=headers, timeout=15.0)
            
            if response.status_code == 200:
                return response.json()
            
            # If it fails, send a clear error message
            return {"error": "CoinGecko Error", "status": response.status_code, "msg": response.text}
            
    except Exception as e:
        return {"error": "Connection failed", "details": str(e)}