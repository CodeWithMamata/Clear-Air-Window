# ❄️ Clear Air Window Decision

*Making winter outdoor planning safer with AI & Cloud.*

A smart winter outdoor and health decision agent that evaluates live AQI, PM2.5, and PM10 readings to recommend the safest outdoor time window, compare nearby ground stations, and provide personalized activity guidance.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?style=flat&logo=awslambda&logoColor=white)
![Amazon S3](https://img.shields.io/badge/Amazon-S3-569A31?style=flat&logo=amazons3&logoColor=white)
![Winter Hacks](https://img.shields.io/badge/Winter%20Hacks-2026-6f42c1?style=flat)

[Overview](#problem-statement) · [Architecture](#-system-architecture--workflow-diagram) · [Features](#-dashboard-modules--features) · [Tech Stack](#-tech-stack--component-breakdown) · [Run Locally](#-how-to-run-locally)

---

## 🎯 Problem Statement

During winter, fluctuating air pollution makes it difficult to decide *when* and *where* it is safe to go outdoors for exercise, sports, or daily walks—especially for sensitive groups like elders, children, and people with respiratory concerns. *Clear Air Window Decision* turns raw air quality data into actionable, easy-to-read daily safety decisions.

---

## 🏗️ System Architecture & Workflow Diagram

```mermaid
flowchart TD
    A[User Inputs: City, Time Slot & Sensitivity Mode] --> B[Streamlit Frontend - app.py]
    B --> C[AI Decision Engine - agent.py]
    C --> D{Live API Available?}
    D -->|Yes| E[Open-Meteo Air Quality API]
    D -->|No / Timeout| F[Local JSON Fallback Data]
    E --> G[classify_risk & Freshness Check]
    F --> G
    G --> H[Actionable Output: Dashboard, Decision, Compare & Charts]
    C -->|Cloud Hosting & Storage| I[AWS Lambda: Clear-Air-Window & S3: clear-air-window-mamata-2026] 
```


---

## ✨ Dashboard Modules & Features

| Tab / Module | What It Does | Key Benefit |
| :--- | :--- | :--- |
| *1. Dashboard* | Shows live AQI, PM2.5, PM10 metrics and clear Open/Close status guidance. | Instant health safety overview at a glance. |
| *2. AI Agent Decision* | Tailors outdoor advice based on sensitivity mode (Heavy Activity / Sports, Elder, Sensitive). | Personalized recommendations instead of generic numbers. |
| *3. Nearby Ground Compare* | Compares nearby locations side-by-side (CITY_GROUNDS) and flags stale/older readings. | Helps pick cleaner and fresher-data locations nearby. |
| *4. Weekly Review Chart* | Visualizes air quality trends across the week. | Supports better planning for outdoor routines. |

---

## 🛠️ Tech Stack & Component Breakdown

| Layer | Technology / Service | Purpose |
| :--- | :--- | :--- |
| *Language* | Python | Core backend logic, data processing, and UI scripting. |
| *Frontend / UI* | Streamlit (app.py) | Interactive 4-tab web dashboard. |
| *Decision Engine* | agent.py | Coordinate mapping (CITY_COORDS), ground data (CITY_GROUNDS), fallback handling, and classify_risk. |
| *Data Source* | Open-Meteo Air Quality API | Real-time AQI, PM2.5, and PM10 readings (with local JSON fallback). |
| *Cloud* | AWS Lambda & Amazon S3 | Serverless backend (Clear-Air-Window) and cloud storage (clear-air-window-mamata-2026). |

---

## 📁 Project Structure

text
Clear-Air-Window/
├── app.py       # 4-tab Streamlit web dashboard
├── agent.py     # Open-Meteo API integration, fallback logic, CITY_COORDS, CITY_GROUNDS & classify_risk
└── README.md    # Project documentation, architecture diagram, and setup guide


---

## 🚀 How to Run Locally

bash
# 1. Clone the repository
git clone [https://github.com/CodeWithMamata/Clear-Air-Window.git](https://github.com/CodeWithMamata/Clear-Air-Window.git)
cd Clear-Air-Window

# 2. Install dependencies
pip install streamlit requests

# 3. Run the Streamlit dashboard
py -m streamlit run app.py


---

## 👤 Author

*Mamata Mourya* : [GitHub (@CodeWithMamata)](https://github.com/CodeWithMamata)  
