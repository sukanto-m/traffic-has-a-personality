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

![Traffic visualization](outputs/traffic_multicity_2025.png)

---

## 🧠 Core idea

Instead of asking *“Which city is worse?”*, this project asks:

- When does congestion peak **relative to expectations**?
- How do daily traffic rhythms differ across cities?
- How do seasons reshape traffic **within the same city**?

The analysis relies on **normalized difference heatmaps**, not raw values.

---

## 📊 What the visualization shows

### Hour-of-day “DNA” (City × Hour)

Each cell shows how a city behaves at a given hour **relative to the combined 3-city average at that same hour**.

- **Blue** → calmer than baseline  
- **Orange** → more congested than baseline  

This avoids a simplistic “who’s worse?” framing and highlights **temporal behavior**.

### Seasonal shifts (Month × Hour, faceted by city)

Each city is compared **to its own typical hour-of-day baseline**, revealing:

- Monsoon effects  
- Winter vs summer patterns  
- Whether congestion *shifts* or *intensifies* seasonally  

---

## 📈 About the metric: `TrafficIndexLive`

This analysis uses **TrafficIndexLive**, commonly associated with **TomTom’s Traffic Index**.

In simple terms:
- It measures **how much longer trips take compared to free-flow conditions**
- It is derived from **aggregated navigation / probe data**
- It is **not** a raw vehicle count or a single-sensor measurement

---

## ⚠️ Important caveats

- This is **one data source**, not universal truth  
- Probe coverage and modeling may vary by city  
- Absolute values matter less than **relative temporal patterns**  
- This shows *behavior*, not policy quality or blame  

Think of this as a **pattern detector**, not a verdict.

---

## ▶️ How to run

Install dependencies:

```bash
pip install pandas altair vl-convert-python
```

Extract / clean city-wise data:

```bash
python smart_extract.py
```

Generate the visualization:

```bash
python india-traffic-multi.py
```

Outputs:
- `outputs/traffic_multicity_2025.html` — interactive
- `outputs/traffic_multicity_2025.png` — publication-ready image

---

## 📂 Data availability

Full city-wise datasets are provided as a compressed archive:

- `data_full.zip`

Small sample CSVs are included in `data/` for structure and experimentation.

To reproduce:
1. Unzip `data_full.zip`
2. Place CSVs inside `data/`
3. Run `india-traffic-multi.py`

Raw source dataset:  
https://www.kaggle.com/datasets/bwandowando/tomtom-traffic-data-55-countries-387-cities

---

## 🧭 Why this project exists

Averages flatten cities.  
Temporal patterns explain them.

Mumbai tends to **grind**, Delhi tends to **swing**, and Kolkata tends to **breathe** — with seasonality amplifying these differences.

Cities remember.  
Traffic does too.

---

*Feel free to fork or extend this analysis to other cities or years.*
