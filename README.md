# 🌬️ Clear Air Window Decision

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?logo=amazonaws&logoColor=white)
![Amazon S3](https://img.shields.io/badge/Amazon-S3-569A31?logo=amazons3&logoColor=white)
![Status](https://img.shields.io/badge/Hackathon-Submitted-success)

A smart winter outdoor and health decision agent that evaluates live *AQI, PM2.5, and PM10* readings to recommend the safest outdoor time windows, compare nearby locations, and provide personalized activity guidance.

---

## 📌 Problem Statement
During winter, fluctuating air pollution makes it difficult to decide *when* and *where* it is safe to go outdoors for exercise, sports, or daily walks—especially for sensitive groups like elders and people with respiratory concerns. *Clear Air Window Decision* turns raw air quality data into actionable, easy-to-read decisions.

---

## 🏗️ System Architecture & Workflow Diagram

mermaid
flowchart TD
    A[👤 User Inputs\nCity · Time Slot · Sensitivity Mode] --> B[🖥️ Streamlit Frontend\napp.py - 4 Tabs]
    B --> C[⚙️ Decision Engine\nagent.py]
    C --> D{Live API Available?}
    D -- Yes --> E[🌐 Open-Meteo\nAir Quality API]
    D -- No / Timeout --> F[📁 Local JSON\nFallback Data]
    E --> G[🧠 classify_risk\n& Freshness Check]
    F --> G
    G --> H[📊 Actionable Output\nDashboard · Decision · Compare · Chart]
    C -. Cloud Hosting & Storage .-> I[☁️ AWS Lambda: Clear-Air-Window\nS3: clear-air-window-mamata-2026]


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
| *Cloud Compute* | AWS Lambda (Clear-Air-Window) | Serverless backend deployment. |
| *Cloud Storage* | Amazon S3 (clear-air-window-mamata-2026) | Cloud storage for project assets and data. |

---

## 📂 Project Structure

text
Clear-Air-Window/
├── app.py        # 4-tab Streamlit web dashboard (242 lines)
├── agent.py      # Open-Meteo API integration, fallback logic, CITY_COORDS, CITY_GROUNDS, classify_risk
└── README.md     # Project documentation, architecture diagram, and setup guide


---

## 🚀 How to Run Locally

bash
# 1. Clone the repository
git clone https://github.com/CodeWithMamata/Clear-Air-Window.git
cd Clear-Air-Window

# 2. Install dependencies
pip install streamlit requests

# 3. Run the Streamlit dashboard
streamlit run app.py


---

## 👩‍💻 Author
*Mamata Mourya* · [GitHub (@CodeWithMamata)](https://github.com/CodeWithMamata)  
Built for *WeMakeDevs & AWS Winter Hacks (December 2026)*
