import os
import json
from typing import Optional
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from pydantic import BaseModel
import requests
import uvicorn

load_dotenv()

app = FastAPI(title="Aero-guard AQI App")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class Location(BaseModel):
    lat: float
    lon: float

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("base.html", {"request": request})

@app.get("/api/aqi")
async def get_aqi(lat: float = 40.7128, lon: float = -74.0060):
    return await _get_aqi_data(lat, lon)

@app.get("/api/search")
async def search_location(q: str):
    from geopy.geocoders import Nominatim
    geolocator = Nominatim(user_agent="aero-guard")
    try:
        location = geolocator.geocode(q)
        if location:
            return await _get_aqi_data(location.latitude, location.longitude)
        return {"error": "Location not found"}
    except:
        return {"error": "Search failed"}

async def _get_aqi_data(lat: float, lon: float):
    token = os.getenv("AQICN_TOKEN")
    if not token:
        return {"mock": True, "aqi": 45, "city": "Demo", "lat": lat, "lon": lon}
    
    url = f"https://api.waqi.info/feed/geo:{lat};{lon}/?token={token}"
    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        if data.get("status") == "ok":
            aqi_data = data["data"]
            aqi = int(aqi_data.get("aqi", 0))
            city = aqi_data.get("city", {}).get("name", f"{lat},{lon}")
            
            # Forecast safe
            forecast_raw = aqi_data.get("forecast", {})
            daily = forecast_raw.get("daily", {})
            pm25_daily = daily.get("pm25", [])
            forecast = pm25_daily[:5] if pm25_daily else [{"aqi": aqi + i + 5} for i in range(5)]
            
            iaq_data = aqi_data.get("iaqi", {})
            pm25 = iaq_data.get("pm25", {}).get("v", "--")
            pm10 = iaq_data.get("pm10", {}).get("v", "--")
            temp_data = aqi_data.get("ic", {}).get("t", {})
            temp = temp_data.get("v", "--") if isinstance(temp_data, dict) else "--"
            humidity = aqi_data.get("ic", {}).get("h", {}).get("v", "--")
            
            return {
                "aqi": aqi,
                "city": city,
                "health": get_health_recommendation(aqi),
                "forecast": forecast,
                "lat": lat,
                "lon": lon,
                "pm25": pm25,
                "pm10": pm10,
                "temp": temp,
                "humidity": humidity
            }
    except Exception as e:
        print(f"API error: {e}")
    
    # Mock fallback
    return {
        "mock": True, 
        "aqi": 65,
        "city": f"{lat:.1f},{lon:.1f}",
        "health": get_health_recommendation(65),
        "forecast": [{"aqi": 70}, {"aqi": 55}, {"aqi": 80}, {"aqi": 60}, {"aqi": 45}],
        "lat": lat,
        "lon": lon
    }

def get_health_recommendation(aqi: int) -> dict:
    if aqi < 50:
        return {"level": "Safe 🟢", "msg": "Air quality is satisfactory."}
    elif aqi <= 100:
        return {"level": "Moderate 🟡", "msg": "Caution for sensitive groups."}
    else:
        return {"level": "Warning 🔴", "msg": "Health alert: Children & asthma patients stay indoors."}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

