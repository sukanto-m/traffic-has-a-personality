# 🚦 Traffic Has a Personality  
### Kolkata vs Mumbai vs New Delhi (2025)

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![pandas](https://img.shields.io/badge/pandas-data%20analysis-brightgreen)
![Altair](https://img.shields.io/badge/Altair-data%20viz-orange)
![Vega--Lite](https://img.shields.io/badge/Vega--Lite-declarative%20charts-lightgrey)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow)

Urban traffic isn’t just “bad” or “good”.  
It has **rhythms**, **habits**, and **seasonal moods**.

This project analyzes **hourly traffic patterns** for **Kolkata, Mumbai, and New Delhi** across **2025**, focusing on *when* congestion shows up — daily and seasonally — rather than ranking cities by severity.

The result is a set of **difference-based visualizations** that reveal each city’s distinct traffic “personality”.

---

![traffic](/outputs/traffic_multicity_2025.png)

## 🧠 Core idea

Instead of asking *“Which city is worse?”*, this project asks:

- When does congestion peak **relative to expectations**?
- How do daily rhythms differ across cities?
- How do seasons reshape traffic **within the same city**?

To answer these, the analysis relies on **normalized difference heatmaps**, not raw values.

---

## 📊 What the visualization shows

### 1️⃣ Hour-of-day “DNA” (City × Hour)
Each cell shows how a city behaves at a given hour **relative to the combined 3-city average at that same hour**.

- **Blue** → calmer than baseline  
- **Orange** → more congested than baseline  

This avoids a simplistic “who’s worse?” framing and instead highlights **temporal behavior**.

---

### 2️⃣ Seasonal shifts (Month × Hour, faceted by city)
Each city is compared **to its own typical hour-of-day baseline**.

This reveals:
- Monsoon effects  
- Winter vs summer patterns  
- Whether congestion *shifts* or *intensifies* seasonally  

---

## 📈 About the metric: `TrafficIndexLive`

The analysis uses **TrafficIndexLive**, a metric commonly associated with **TomTom’s Traffic Index**.

In plain terms:
- It reflects **how much longer trips take compared to free-flow conditions**
- It is derived from **aggregated navigation / probe data**
- It is **not** a raw vehicle count or a single-sensor measurement

---

## ⚠️ Important caveats (data deserves humility)

- This is **one data source**, not universal truth  
- Probe coverage and modeling may vary by city  
- Absolute values matter less here than **relative temporal patterns**  
- The analysis shows *behavior*, not policy quality, blame, or “best city” rankings  

Think of this as a **pattern detector**, not a verdict.

---

## 🗂 Repository structure

├── smart_extract.py
│ └─ Extracts and cleans city-wise traffic data into CSV files
│
├── india-traffic-multi.py
│ └─ Generates the multi-city Altair visualization
│
├── data/
│ ├── kolkata_traffic_extracted.csv
│ ├── mumbai_traffic_extracted.csv
│ ├── new-delhi_traffic_extracted.csv
│ └── ForExportNewApi.csv
│
├── outputs/
│ ├── traffic_multicity_2025.html
│ └── traffic_multicity_2025.png
│
└── README.md


---

## ▶️ How to run

### 1) Install dependencies
```bash
pip install pandas altair vl-convert-python


### 🗂 Extract / clean city-wise data

python smart_extract.py

This generates the *_traffic_extracted.csv files inside the data/ folder.


### Generate the visualization

python india-traffic-multi.py

Outputs:

- outputs/traffic_multicity_2025.html — interactive (hover, tooltips)

- outputs/traffic_multicity_2025.png — publication-ready static image

## Data availability

The full city-wise datasets are provided as a compressed archive:

- `data_full.zip` — complete extracted traffic data used for the analysis

To keep the repository lightweight, individual CSVs are not tracked directly.
Small sample CSVs are included in `data/` to illustrate structure and allow
quick experimentation.

To reproduce the full analysis:
1. Download and unzip `data_full.zip`
2. Place the extracted CSVs inside the `data/` directory
3. Run `india-traffic-multi.py`

Raw data for all cities: https://www.kaggle.com/datasets/bwandowando/tomtom-traffic-data-55-countries-387-cities



### 🧭 Why this project exists

Averages flatten cities.
Temporal patterns explain them.

Mumbai tends to grind, Delhi tends to swing, and Kolkata tends to breathe — and seasonality amplifies these differences in distinct ways.

Cities remember.
Traffic does too.

_If you’re interested in the methodology, code, or extending this analysis to other cities or years, feel free to explore or fork the repo._