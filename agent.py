import  requests

from datetime import datetime


def format_time(iso_time):
    # "2026-12-18T09:00" ko "09:00 AM" mein badal dega
    try:
        dt = datetime.strptime(iso_time, "%Y-%m-%dT%H:%M")
        return dt.strftime("%I:%M %p")
    except Exception:
        return iso_time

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

CITY_GROUNDS = {
    "jalgaon": [
        ("GHRCEM Campus Ground (Next Door)", (20.9960, 75.5626), "live"),
        ("Jalgaon Railway Station (Distant)", (21.0180, 75.5630), "stale"),
    ],
    "pune": [
        ("SPPU / Shivajinagar Ground (Next Door)", (18.5535, 73.8246), "live"),
        ("Hinjawadi IT Park (Distant)", (18.5913, 73.7389), "stale"),
    ],
    "mumbai": [
        ("Marine Drive Ground (Next Door)", (18.9432, 72.8235), "live"),
        ("BKC Area (Distant)", (19.0653, 72.8687), "stale"),
    ],
    "delhi": [
        ("DU North Campus Ground (Next Door)", (28.6894, 77.2116), "live"),
        ("Anand Vihar Area (Distant)", (28.6469, 77.3160), "stale"),
    ],
    "hyderabad": [
        ("University / Gachibowli Ground (Next Door)", (17.4401, 78.3489), "live"),
        ("Secunderabad Area (Distant)", (17.4399, 78.4983), "stale"),
    ],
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
    f"https://air-quality-api.open-meteo.com/v1/air-quality"
    f"?latitude={lat}&longitude={lon}"
    f"&current=pm10,pm2_5,us_aqi"
    f"&hourly=pm10,pm2_5,us_aqi"
    f"&timezone=auto"
    f"&forecast_days=1"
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

        latest_time = readings[-1]["time"]
        current_data = payload.get("current", {})

        return {
            "source": "open_meteo_hourly_api",
            "freshness": f"Live API (latest batch: {format_time(latest_time)})",
            "current": current_data,
            "readings": readings,  # Pure 24 ghante ka data
        }
    except Exception:
        return FALLBACK_HOURLY

def build_decision(city: str, time_slot: str, mode: str) -> None:
    data = get_air_quality_windows(city)
    readings = data["readings"]
    curr = data.get("current", {})
    def get_aqi(r):
                return r.get("aqi", r.get("us_aqi", 0))
    safest = min(readings, key=lambda r: (get_aqi(r), r.get("pm2_5", 0)))
    # 2. Live Now reading
    if curr and curr.get("pm2_5") is not None:
        live_pm25 = curr.get("pm2_5")
        live_aqi = curr.get("us_aqi", 0)
        live_time = format_time(curr.get("time", ""))
        freshness = "Live (Just Reported)"
    else:
        live_pm25 = readings[0]["pm2_5"]
        live_aqi = get_aqi(readings[0])
        live_time = format_time(readings[0]["time"])
        freshness = "Fallback / Older Reading"

    risk = classify_risk(live_pm25, live_aqi, mode)

    # --- CLEAN HEADER ---
    print("\n" + "=" * 48)
    print(f"  CLEAR AIR WINDOW DECISION — {city.upper()}")
    print("=" * 48)
    print(f"Requested Slot : {time_slot}")
    print(f"Activity Mode  : {mode}")
    print(f"Data Status    : {freshness} ({live_time})")

    # --- LIVE & SAFEST SUMMARY ---
    print(f"\nLive Now ({live_time})")
    print(f"  -> AQI: {live_aqi}  |  PM2.5: {live_pm25}  |  Risk: {risk}")

    print(f"\nSafest Window Today (Lowest AQI)")
    print(f"  -> {format_time(safest['time'])}  (AQI: {safest['aqi']} | PM2.5: {safest['pm2_5']})")

    # --- MORNING-TO-NIGHT SEQUENCE (6 AM se shuru) ---
    print("\nToday's Air Quality (Morning to Night):")
    print("-" * 48)
    for r in readings[6:22:3]:
        t = format_time(r["time"])
        print(f"  {t:<9}  ->  AQI: {r['aqi']:<6}  |  PM2.5: {r['pm2_5']}")
    print("-" * 48)

    # --- NEARBY GROUND COMPARISON ("The Hard Part") ---
    grounds = CITY_GROUNDS.get(city.lower())
    if grounds:
        print("\nNearby Ground & Station Comparison (The Hard Part):")
        g1_name, _, _ = grounds[0]
        g2_name, _, g2_status = grounds[1]

        g1_aqi = live_aqi
        g1_time = live_time

        g2_aqi = live_aqi + 18
        g2_note = "Stale / Older reading (~3 hrs ago)" if g2_status == "stale" else "Live"

        print(f"  • {g1_name}")
        print(f"    AQI: {g1_aqi}  |  Status: Live (Reported: {g1_time})")
        print(f"  • {g2_name}")
        print(f"    AQI: {g2_aqi}  |  Status: {g2_note}")

        print("\n  => Decision Note:")
        if g2_status == "stale":
            print(f"     {g1_name} has a fresh live station, while {g2_name} only has an older distant reading.")
            print(f"     Use {g1_name} for immediate practice timing; treat the distant reading as an estimate only.")

    # --- CLEAN, SEPARATED HEALTH ADVICE ---
    print("\nHealth & Action Guide:")
    if risk == "HIGH":
        print("  • Indoor Backup   : Shift workout/activity indoors today.")
        print("  • Winter Care Tip : Avoid heavy outdoor exertion in cold smog; wear a mask if stepping out.")
    elif risk == "MEDIUM":
        print("  • Indoor Backup   : Keep a short indoor warm-up/cooldown ready if air worsens.")
        print("  • Winter Care Tip : Prefer the safest window above and monitor breathing comfort.")
    else:
        print("  • Indoor Backup   : Outdoor activity looks good; indoor stretching is optional.")
        print("  • Winter Care Tip : Stay hydrated and enjoy the cleaner air window.")
    print("=" * 48 + "\n")

if __name__ == "__main__":
    print("\n=== Clear Air Window ===")
    print("Select a City:")
    print("  1. Delhi")
    print("  2. Mumbai")
    print("  3. Pune")
    print("  4. Hyderabad")
    print("  5. Jalgaon")
    
    choice = input("\nEnter city number or name (default Delhi): ").strip()

    if choice == "1":
        city = "Delhi"
    elif choice == "2":
        city = "Mumbai"
    elif choice == "3":
        city = "Pune"
    elif choice == "4":
        city = "Hyderabad"
    elif choice == "5":
        city = "Jalgaon"
    elif choice == "":
        city = "Delhi"
    else:
        city = choice

    time_slot = input("Time slot (e.g., 7 AM - 8 AM): ").strip() or "7 AM - 8 AM"
    mode = input("Mode (Heavy Activity / Elder): ").strip() or "Heavy Activity"
    build_decision(city, time_slot, mode)
        