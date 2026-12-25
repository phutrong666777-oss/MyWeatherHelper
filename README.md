# MyWeather — Real-Time Weather & Air Quality Dashboard

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B?style=flat&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenWeather API](https://img.shields.io/badge/API-OpenWeather-EB6E4B?style=flat)](https://openweathermap.org/api)
[![Leaflet](https://img.shields.io/badge/Map-Leaflet.js-199900?style=flat&logo=leaflet&logoColor=white)](https://leafletjs.com/)

**MyWeather** is a modular weather lookup and environmental monitoring web application built with **Python**, **Streamlit**, **Pandas**, and **Leaflet.js**, powered by real-time data from the **OpenWeather REST APIs**. It lets users query weather conditions using geographic coordinates (e.g., from Google Maps), inspect interactive multi-layer weather maps, evaluate air quality indices, analyze 5-day forecast trends, and manage saved locations per user account.

---

## Table of Contents

- [Features](#features)
- [Architecture & Data Pipeline](#architecture--data-pipeline)
- [Project Structure](#project-structure)
- [Requirements & Setup](#requirements--setup)
- [Usage](#usage)
- [Testing](#testing)
- [API Endpoints Used](#api-endpoints-used)
- [Security Notes](#security-notes)

---

## Features

### Core Capabilities
- **Coordinate Validation & Reverse Geocoding:** Accepts latitude (`-90` to `90`) and longitude (`-180` to `180`) inputs, validates numeric format and geographic bounds (`utils/validators.py`), and resolves the city name and **ISO 3166-1 alpha-2** country code via the OpenWeather Geocoding API (`services/geocode_api.py`). Direct city-to-coordinate lookup is also supported.
- **Current Weather Conditions:** Displays real-time temperature, feels-like temperature, humidity, wind speed, and weather condition descriptions.
- **Interactive Multi-Layer Weather Map:** Embeds a **Leaflet.js** map over Esri World Street Map base tiles with selectable OpenWeather overlay layers:
  - Temperature (`temp_new`)
  - Wind Speed (`wind_new`)
  - Clouds (`clouds_new`)
  - Precipitation (`precipitation_new`)
- **Air Quality Assessment (AQI):** Reports the Air Quality Index (`1` Good to `5` Very Poor) along with concentrations (μg/m³) of six key pollutants: `PM2.5`, `PM10`, `CO`, `NO2`, `O3`, and `SO2`.

### Advanced Capabilities
- **5-Day / 3-Hour Forecast Charts:** Fetches 40 forecast intervals from the OpenWeather Forecast API, converts them into a Pandas DataFrame, and renders interactive time-series line charts (`st.line_chart`) for temperature (°C), humidity (%), and wind speed (m/s).
- **Embedded OpenWeather Widget:** Integrates the official dynamic OpenWeather weather widget directly inside Streamlit via a custom iframe with automatic URL normalization to prevent mixed-content or broken asset errors.
- **User Accounts & Saved Cities:** Provides registration and login flows (both in the sidebar and on the dedicated `pages/01_User_Auth.py` page) backed by a local JSON store (`users_db.json`). Authenticated users can bookmark locations with a timestamped weather snapshot, update duplicates by coordinates, and remove entries.

---

## Architecture & Data Pipeline

The project follows a clean three-tier modular architecture separating the presentation layer, business logic/services, and external REST APIs:

```text
+-----------------------------------------------------------------------------+
|                           STREAMLIT FRONTEND                                |
|                      app.py  &  pages/01_User_Auth.py                       |
|  - Coordinate input (Latitude, Longitude) & Sidebar API Key entry           |
|  - User authentication & saved cities management                            |
|  - Visualizations: Metrics, Leaflet map, Forecast chart, Embedded widget    |
+------------------------------------+----------------------------------------+
                                     | Validate & Invoke
                                     v
+-----------------------------------------------------------------------------+
|                          SERVER-SIDE SERVICES                               |
|  [utils/validators.py]    [services/geocode_api.py]   [services/weather_api.py]
|  - Numeric parsing        - Reverse Geocoding         - Current Weather     |
|  - Lat: [-90, 90]         - ISO 3166-1 alpha-2 code   - Air Pollution (AQI) |
|  - Lon: [-180, 180]       - Direct Geocoding          - 5-Day Forecast      |
+------------------------------------+----------------------------------------+
                                     | HTTP GET (with appid)
                                     v
+-----------------------------------------------------------------------------+
|                         OPENWEATHER REST APIs                               |
|  1. Geocoding API        -> /geo/1.0/reverse & /geo/1.0/direct              |
|  2. Current Weather API  -> /data/2.5/weather                               |
|  3. Air Pollution API    -> /data/2.5/air_pollution                         |
|  4. Forecast API         -> /data/2.5/forecast                              |
|  5. Map Tile Layers      -> /map/{layer}/{z}/{x}/{y}.png                    |
+-----------------------------------------------------------------------------+
```

---

## Project Structure

```text
WeatherAPI/
├── app.py                     # Main Streamlit dashboard and visualizations
├── config.py                  # Loads environment configuration (API key)
├── notebook.ipynb             # Detailed project report & interactive tests
├── test_services.py           # Automated service-layer verification script
├── requirements.txt           # Python dependencies
├── .env.example               # Template for environment variables
├── .gitignore                 # Excludes secrets (.env), caches, and local DB
├── pages/
│   └── 01_User_Auth.py        # User authentication & saved cities manager page
├── services/
│   ├── geocode_api.py         # Direct & reverse geocoding API client
│   └── weather_api.py         # Weather, air pollution, and forecast API client
└── utils/
    └── validators.py          # Geographic coordinate validation helpers
```

---

## Requirements & Setup

### 1. Prerequisites
- **Python 3.10+**
- A free [OpenWeather API Key](https://home.openweathermap.org/users/sign_up) (the free tier supports Current Weather, Geocoding, Air Pollution, and 5-Day/3-Hour Forecast APIs).

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy the example environment file and add your API key:

```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

> **Tip:** You can also enter your OpenWeather API Key directly inside the Streamlit **Sidebar** at runtime.

---

## Usage

Start the Streamlit application:
```bash
streamlit run app.py
```

By default, the app opens in your browser at `http://localhost:8501`.

1. Enter your **OpenWeather API Key** in the sidebar (if not already configured via `.env`).
2. Enter a **Latitude** and **Longitude** from Google Maps (e.g., Hanoi: `21.0285`, `105.8542`).
3. Click the lookup button to fetch and display current weather, air quality metrics, the interactive weather layer map, the 5-day forecast chart, and the embedded OpenWeather widget.
4. Optionally register/sign in to save and manage favorite cities across sessions.

For a walkthrough of the design, architecture, and sample API outputs, open [`notebook.ipynb`](notebook.ipynb) in Jupyter.

---

## Testing

Run the backend service test script to verify coordinate validation and OpenWeather API integration:

```bash
python test_services.py
```

The script tests:
1. Valid and out-of-range coordinate validation (`validate_coordinates`).
2. Reverse geocoding resolution to city name and ISO 3166-1 alpha-2 country code.
3. Current weather retrieval (temperature, humidity, wind speed).
4. Air pollution retrieval (AQI level, `PM2.5`, `PM10`, `CO`, etc.).
5. 5-day / 3-hour forecast retrieval (40 expected timestamp records).

---

## API Endpoints Used

| Service | Endpoint | Purpose |
|---|---|---|
| Reverse Geocoding | `/geo/1.0/reverse` | Convert `(lat, lon)` to city name & ISO country code |
| Direct Geocoding | `/geo/1.0/direct` | Convert city name to geographic coordinates |
| Current Weather | `/data/2.5/weather` | Current temperature, humidity, wind, and conditions |
| Air Pollution | `/data/2.5/air_pollution` | AQI rating (1–5) and pollutant concentrations |
| Forecast | `/data/2.5/forecast` | 5-day forecast in 3-hour intervals (40 data points) |
| Map Tiles | `/map/{layer}/{z}/{x}/{y}.png` | Real-time weather overlay tiles for Leaflet.js |

---

## Security Notes

- **Never commit `.env`** or hardcode paid/personal API keys in source files or notebooks.
- Both `.env` and the local runtime database (`users_db.json`) are excluded via `.gitignore`.
- Always share `.env.example` as the configuration template.
- *Note:* `users_db.json` stores local demo account credentials in plain text for educational purposes; do not use real passwords or deploy it as-is in production without proper password hashing.
