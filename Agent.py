import  requests

FALLBACK_HOURLY = {
  "source" : "local_json_fallback",
  "freshness" : "fallback data (API unavailable or city not mapped)",
  "readings" : [
    {"time" : "07:00", "pm2_5" : 170.0, "pm10" : 245.0, "AQI" : 265},
    {"time" : "11:0", "pm2_5" : 85.0, "pm10" : 130.0, "AQI" : 145},
    {"time" : "15:00", "pm2_5" : 52.0, "pm10" : 88.0, "AQI" : 92},
    {"time" : "19:00", "pm2_5" : 155.0, "pm10" : 220.0, "AQI" : 240},
  ],
}  

CITY_COORDS = {
    "delhi": (28.6139, 77.2090),
    "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567),
    "hyderabad": (17.3850, 78.4867),
    "bengaluru": (12.9716, 77.5946),
    "kolkata": (22.5726, 88.3639),
    "lucknow": (26.8467, 80.9462),
    "chennai": (13.0827, 80.2707),
    "nagpur": (21.1458, 79.0882),
    "jalgaon": (21.0077, 75.5626),
}


def classify_risk(pm25: float, aqi: float, mode: str) -> str:
    sensitive = any(k in mode.lower() for k in ["Elder", "Sensitive", "Child", "Asthma"])
    if sensitive:
        if pm25 <= 30 and aqi <= 75:
            return "SAFE"
        if pm25 <= 60 and aqi <= 150:
            return "MEDIUM"
        return "HIGH"
    else:
        if pm25 <= 45 and aqi <= 100:
            return "SAFE"
        if pm25 <= 90 and aqi <= 200:
            return "MEDIUM"
        return "HIGH"


def get_air_quality_windows(city: str) -> dict:
    key = city.strip().lower()
    if key not in CITY_COORDS:
        return FALLBACK_HOURLY

    lat, lon = CITY_COORDS[key]
    url = (
        "https://air-quality-api.open-meteo.com/v1/air-quality"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=pm10,pm2_5,us_aqi&forecast_days=1"
    )

    try:
        res = requests.get(url, timeout=7)
        res.raise_for_status()
        payload = res.json()
        hourly = payload.get("hourly", {})
        times = hourly.get("time", [])
        pm25_list = hourly.get("pm2_5", [])
        pm10_list = hourly.get("pm10", [])
        aqi_list = hourly.get("us_aqi", [])

        readings = []
        for t, p25, p10, aqi in zip(times, pm25_list, pm10_list, aqi_list):
            if p25 is not None:
                readings.append({
                    "time": t,
                    "pm2_5": float(p25),
                    "pm10": float(p10) if p10 is not None else 0.0,
                    "aqi": float(aqi) if aqi is not None else 0.0,
                })

        if not readings:
            return FALLBACK_HOURLY

        # Sample key hours (morning, afternoon, evening) if available
        sampled = readings[::3][:6] if len(readings) >= 6 else readings[:6]
        latest_time = readings[-1]["time"]

        return {
            "source": "open_meteo_hourly_api",
            "freshness": f"Hourly forecast/reading batch (latest timestamp: {latest_time})",
            "readings": sampled,
        }
    except Exception:
        return FALLBACK_HOURLY


def build_decision(city: str, time_slot: str, mode: str) -> None:
    data = get_air_quality_windows(city)
    readings = data["readings"]

    # Pick safest window based on lowest PM2.5 / AQI
    safest = min(readings, key=lambda r: (r["pm2_5"], r["aqi"]))
    current_like = readings[0]
    risk = classify_risk(current_like["pm2_5"], current_like["aqi"], mode)

    print("\n=== Clear Air Window Decision ===")
    print(f"City: {city.title()} | Requested Slot: {time_slot} | Mode: {mode}")
    print(f"Data Source: {data['source']} | Freshness: {data['freshness']}")
    print(
        f"Checked Slot Reading -> Time: {current_like['time']}, "
        f"PM2.5: {current_like['pm2_5']}, PM10: {current_like['pm10']}, AQI: {current_like['aqi']}"
    )
    print(f"Risk Level: {risk}")
    print(
        f"Safest Window Found -> {safest['time']} "
        f"(PM2.5: {safest['pm2_5']}, AQI: {safest['aqi']})"
    )

    if risk == "HIGH":
        print("Indoor Backup: Shift to indoor workout/mobility or well-ventilated indoor space.")
        print("Winter Care Tip: Avoid heavy outdoor exertion in cold smog; wear a well-fitted mask if stepping out and stay warm/hydrated.")
    elif risk == "MEDIUM":
        print("Indoor Backup: Keep a short indoor warm-up/cooldown option ready if air worsens.")
        print("Winter Care Tip: Prefer the safest window, warm up properly in winter air, and monitor breathing comfort.")
    else:
        print("Indoor Backup: Outdoor slot looks favorable; keep an indoor option handy only if wind/fog shifts.")
        print("Winter Care Tip: Good window for activity—dress in breathable winter layers and stay hydrated.")


if __name__ == "__main__":
    city = input("City (Delhi, Mumbai, Pune, Hyderabad, Jalgaon...): ").strip() or "Delhi"
    time_slot = input("Time slot (e.g., 7 AM - 8 AM): ").strip() or "7 AM - 8 AM"
    mode = input("Mode (Heavy Activity / Elder): ").strip() or "Heavy Activity"
    build_decision(city, time_slot, mode)
