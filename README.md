# Aero-guard: Real-time AQI WebApp 🌍

Highly attractive 3D animated webapp with:
- Real-time AQI by location
- Forecast graph (Chart.js)
- AQI heatmap on map (Leaflet)
- Health recommendations
- Simulated push notifications

## Setup
1. Create venv:
   ```
   python -m venv venv
   ```
2. Activate (PowerShell):
   ```
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   venv\\Scripts\\Activate.ps1
   ```
3. Install deps:
   ```
   pip install -r requirements.txt
   ```
4. Get AQICN API token (free): https://aqicn.org/data-platform/register/
5. Copy `.env.example` to `.env`:
   ```
   cp .env.example .env
   ```
   Edit `.env` with `AQICN_TOKEN=ac1724b193f299c2214b23f1ef15eb108e68d52a`

6. Run server:
   ```
   uvicorn app:app --reload --port 8000
   ```
7. Open http://127.0.0.1:8000

## Features
- Auto-detect location
- 3D animated globe (Three.js)
- Interactive map heatmap
- AQI forecast chart
- Personalized health tips
- Threshold notifications (AQI >100)

Check TODO.md for progress.

