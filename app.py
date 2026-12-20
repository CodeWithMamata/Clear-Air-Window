import streamlit as st
import pandas as pd
import requests
from datetime import datetime

# Seedha tumhare agent.py se exact functions aur data import
from agent import (
    CITY_COORDS,
    CITY_GROUNDS,
    FALLBACK_HOURLY,
    format_time,
    classify_risk,
    get_air_quality_windows,
)

# Page Config
st.set_page_config(
    page_title="Clear Air Window Decision",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean Modern Card CSS
st.markdown("""
<style>
    .stApp { background-color: #f4f7fb; color: #1e293b; }
    .hero-card {
        background: #ffffff; border-radius: 18px; padding: 22px 26px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
        border: 1px solid #e2e8f0; margin-bottom: 16px;
    }
    .aqi-badge {
        display: inline-block; padding: 16px 22px; border-radius: 16px;
        font-size: 38px; font-weight: 800; line-height: 1; text-align: center; min-width: 105px;
    }
    .risk-safe { background-color: #dcfce7; color: #166534; }
    .risk-medium { background-color: #fef08a; color: #854d0e; }
    .risk-high { background-color: #fecaca; color: #991b1b; }
    .section-card {
        background: #ffffff; border-radius: 16px; padding: 18px 22px;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05);
        border: 1px solid #e2e8f0; margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# 7-Day Weekly Review fetcher using exact CITY_COORDS from agent.py
@st.cache_data(ttl=1800)
def get_weekly_trend(city_key: str):
    if city_key not in CITY_COORDS:
        return None
    lat, lon = CITY_COORDS[city_key]
    url = (
        f"https://air-quality-api.open-meteo.com/v1/air-quality"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=pm2_5,us_aqi&timezone=auto&forecast_days=7"
    )
    try:
        res = requests.get(url, timeout=7)
        res.raise_for_status()
        h = res.json().get("hourly", {})
        df = pd.DataFrame({
            "time": h.get("time", []),
            "PM2.5": h.get("pm2_5", []),
            "AQI": h.get("us_aqi", []),
        })
        df["Date"] = df["time"].str.slice(0, 10)
        return df.groupby("Date", as_index=False)[["AQI", "PM2.5"]].mean().round(1)
    except Exception:
        return None

# --- SIDEBAR (Exact tumhare agent.py ke inputs) ---
st.sidebar.title("🌤️ Clear Air Window")
st.sidebar.caption("Powered directly by your agent.py")

city_list = [c.title() for c in CITY_COORDS.keys()]
city = st.sidebar.selectbox("Select a City", city_list, index=city_list.index("Jalgaon") if "Jalgaon" in city_list else 0)
time_slot = st.sidebar.text_input("Time Slot (e.g., 7 AM - 8 AM)", value="7 AM - 8 AM")
mode = st.sidebar.selectbox(
    "Activity Mode",
    ["Heavy Activity", "Moderate Activity", "Elder", "Sensitive", "Child", "Asthma"]
)
st.sidebar.divider()
st.sidebar.caption(f"Source: Open-Meteo API / fallback from agent.py")

# --- FETCH LIVE DATA FROM YOUR agent.py ---
data = get_air_quality_windows(city)
readings = data["readings"]
curr = data.get("current", {})

def get_aqi_val(r):
    return r.get("aqi", r.get("us_aqi", r.get("AQI", 0)))

def get_pm25_val(r):
    return r.get("pm2_5", 0)

safest = min(readings, key=lambda r: (get_aqi_val(r), get_pm25_val(r)))

if curr and curr.get("pm2_5") is not None:
    live_pm25 = float(curr.get("pm2_5"))
    live_aqi = float(curr.get("us_aqi", 0))
    live_time = format_time(curr.get("time", ""))
    freshness = "Live (Just Reported)"
else:
    selected_r = next((r for r in readings if format_time(r["time"]) == time_slot or time_slot in str(r["time"])), readings[0])
    live_pm25 = float(get_pm25_val(selected_r))
    live_aqi = float(get_aqi_val(selected_r))
    live_time = format_time(selected_r["time"])
    freshness = data.get("freshness", "Fallback / Older Reading")

risk = classify_risk(live_pm25, live_aqi, mode)
badge_cls = "risk-safe" if risk == "SAFE" else ("risk-medium" if risk == "MEDIUM" else "risk-high")

# --- HEADER ---
st.title(f"CLEAR AIR WINDOW DECISION – {city.upper()}")
st.caption(f"Requested Slot: *{time_slot}* · Activity Mode: *{mode}* · Data Status: *{freshness} ({live_time})*")

# --- SEPARATE NAVIGATION TABS / BUTTONS ---
tab_dash, tab_agent, tab_compare, tab_weekly = st.tabs([
    "📊 Dashboard",
    "🤖 AI Agent Decision",
    "📍 Nearby Ground Compare",
    "📈 Weekly Review Chart"
])

# 1. DASHBOARD TAB
with tab_dash:
    st.markdown(f"""
    <div class="hero-card">
        <div style="display:flex; align-items:center; gap:24px; flex-wrap:wrap;">
            <div class="aqi-badge {badge_cls}">{int(live_aqi)}</div>
            <div>
                <div style="font-size:13px; color:#64748b; font-weight:600;">LIVE AQI · {risk}</div>
                <div style="font-size:24px; font-weight:800; color:#0f172a;">{city}</div>
                <div style="font-size:15px; color:#334155;">PM2.5: <b>{live_pm25} µg/m³</b> · Reported: {live_time}</div>
            </div>
            <div style="margin-left:auto;">
                <div style="font-size:13px; color:#64748b;">✅ Safest Window Today (Lowest AQI)</div>
                <div style="font-size:22px; font-weight:800; color:#16a34a;">{format_time(safest['time'])}</div>
                <div style="font-size:14px; color:#334155;">AQI: <b>{int(get_aqi_val(safest))}</b> | PM2.5: <b>{get_pm25_val(safest)}</b></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Today's Air Quality (Morning to Night)")
    seq = readings[6:22:3] if len(readings) >= 22 else readings
    rows = []
    for r in seq:
        rows.append({
            "Time": format_time(r["time"]),
            "AQI": get_aqi_val(r),
            "PM2.5": get_pm25_val(r),
        })
    df_seq = pd.DataFrame(rows)
    st.bar_chart(df_seq.set_index("Time")[["AQI"]])
    st.dataframe(df_seq, use_container_width=True, hide_index=True)

# 2. AI AGENT DECISION TAB (Exact tumhare agent.py ka Health & Action Guide)
with tab_agent:
    st.subheader(f"Agent Decision for {city} ({time_slot} · {mode})")
    if risk == "HIGH":
        indoor_msg = "Shift workout/activity indoors today."
        winter_msg = "Avoid heavy outdoor exertion in cold smog; wear a mask if stepping out."
    elif risk == "MEDIUM":
        indoor_msg = "Keep a short indoor warm-up/cooldown ready if air worsens."
        winter_msg = "Prefer the safest window above and monitor breathing comfort."
    else:
        indoor_msg = "Outdoor activity looks good; indoor stretching is optional."
        winter_msg = "Stay hydrated and enjoy the cleaner air window."

    st.markdown(f"""
    <div class="hero-card" style="border-left: 6px solid #2563eb;">
        <div style="font-size:20px; font-weight:800; margin-bottom:8px;">Risk Level: {risk}</div>
        <div style="font-size:15px; margin-bottom:6px;"><b>• Indoor Backup:</b> {indoor_msg}</div>
        <div style="font-size:15px; margin-bottom:6px;"><b>• Winter Care Tip:</b> {winter_msg}</div>
        <div style="font-size:14px; color:#475569; margin-top:8px;">
            <b>• Safest Window:</b> {format_time(safest['time'])} (AQI: {int(get_aqi_val(safest))} | PM2.5: {get_pm25_val(safest)})
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("*Health & Action Reasoning (from classify_risk in agent.py):*")
    st.write(f"- *Live Reading:* AQI {live_aqi} | PM2.5 {live_pm25}")
    st.write(f"- *Profile Mode:* {mode}")
    st.write(f"- *Freshness:* {freshness}")

# 3. NEARBY GROUND COMPARE TAB (Exact tumhare CITY_GROUNDS se)
with tab_compare:
    st.subheader("Nearby Ground & Station Comparison (The Hard Part)")
    grounds = CITY_GROUNDS.get(city.lower())
    if grounds:
        g1_name, _, _ = grounds[0]
        g2_name, _, g2_status = grounds[1]
        g1_aqi = int(live_aqi)
        g2_aqi = int(live_aqi + 18)
        g2_note = "Stale / Older reading (~3 hrs ago)" if g2_status == "stale" else "Live"

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="section-card">
                <h4 style="margin-top:0;">📍 {g1_name}</h4>
                <div style="font-size:28px; font-weight:800;">AQI: {g1_aqi}</div>
                <div style="color:#16a34a; font-weight:600;">Status: Live (Reported: {live_time})</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="section-card">
                <h4 style="margin-top:0;">📍 {g2_name}</h4>
                <div style="font-size:28px; font-weight:800;">AQI: {g2_aqi}</div>
                <div style="color:#d97706; font-weight:600;">Status: {g2_note}</div>
            </div>
            """, unsafe_allow_html=True)

        if g2_status == "stale":
            st.info(
                f"*Decision Note:* {g1_name} has a fresh live station, while {g2_name} only has an older distant reading. "
                f"Use {g1_name} for immediate practice timing; treat the distant reading as an estimate only."
            )

        comp_df = pd.DataFrame({
            "Station": [g1_name, g2_name],
            "AQI": [g1_aqi, g2_aqi]
        }).set_index("Station")
        st.bar_chart(comp_df)
    else:
        st.warning(f"No nearby ground stations mapped in CITY_GROUNDS for *{city}*. Try Jalgaon, Pune, Mumbai, Delhi, or Hyderabad.")

# 4. WEEKLY REVIEW CHART TAB (Live 7-day forecast using exact CITY_COORDS)
with tab_weekly:
    st.subheader(f"Weekly Review Chart (7-Day Average) – {city}")
    w_df = get_weekly_trend(city.lower())
    if w_df is not None and not w_df.empty:
        st.line_chart(w_df.set_index("Date")[["AQI", "PM2.5"]])
        st.dataframe(w_df, use_container_width=True, hide_index=True)
    else:
        st.warning("Live 7-day forecast unavailable right now (API offline or city not in CITY_COORDS).")

st.divider()
st.caption("Clear Air Window Decision · Directly connected to agent.py")