# 💸 CashMyTech — Smart E-Device Resale, Repair & Urban Mining Exchange

[![Live App](https://shields.io)](https://streamlit.app)
[![Python](https://shields.io)](https://python.org)
[![License](https://shields.io)](#)

**CashMyTech** is a full-stack circular electronics valuation and e-waste intelligence platform. It helps consumers, IT asset managers, and recyclers determine the most profitable and environmentally responsible pathway for used or damaged electronic devices—comparing **instant resale payouts across 25+ Indian & global marketplaces**, **repair-and-refurbish ROI**, and **live precious metal urban mining recovery**.

🔗 **Live Web Application:** [https://cashmytech.streamlit.app/](https://streamlit.app)

---

## ✨ Key Features

* **📦 Master Global Hardware Catalog (1,600+ Models):**
  * Covers **Smartphones, Laptops, Tablets, Wearables, Gaming Consoles, and PC Components** (CPUs, GPUs, Motherboards, RAM, SSDs, HDDs, PSUs, and Coolers).
  * Stores verified unit weights and elemental metal concentrations (**Gold, Platinum, Palladium, Silver, Tin, Cobalt, Nickel, Copper, Lithium, and Aluminum**).
  * Includes **Browse Catalog**, **Instant Global Search**, **Custom Device Builder**, **2-Device Side-by-Side Comparison**, and a **Mixed Lot Batch Cart**.

* **🛠️ Hardware Damage & Defect Diagnostics:**
  * Evaluates **14 real-world hardware faults** (shattered OLED screens, dead motherboards, swollen batteries, liquid corrosion, broken USB-C ports, activation locks, etc.).
  * Dynamically adjusts resale retention percentages, hydrometallurgical refining efficiency, and estimated repair costs.

* **📈 25-Platform Resale Exchange & Sparkline Trends:**
  * Benchmarks real-time estimated cash payouts across **25 Indian and global resale platforms** (*Cashify, OLX India, Amazon Renewed, Flipkart Reset, ControlZ, ReFit Global, eBay, Swappa, Back Market, Apple/Samsung Trade-In*, and more).
  * Color-coded trend sparklines (**Green ▲ High**, **Amber ▶ Moderate**, **Red ▼ Near Scrap Floor**).

* **🔧 Repair vs. Resell vs. Recycle Financial Simulator:**
  * Automatically compares net profit across three pathways:
    1. **Resell As-Is** (Direct buyback payout)
    2. **Repair & Resell** (Restored value minus repair cost)
    3. **Urban Mining** (Precious metal refining + CPCB EPR credits minus processing cost)

* **💎 Live Elemental Spot Rates & Sustainability Reporting:**
  * Syncs real-time global commodity spot prices converted to **INR/gram** with Indian bullion parity.
  * Calculates **Gross Metal Value**, **Net Scrap Profit**, **CPCB Extended Producer Responsibility (EPR) Credits**, and **CO₂ Emissions Saved** vs. virgin ore mining.
  * One-click **CSV Data Report** and **HTML Valuation Quote** exports.

* **📍 Government-Authorized E-Waste Recycler Locator:**
  * Interactive map and city filter of **KSPCB and CPCB authorized recycling centers** across Karnataka (*Bengaluru, Mysuru, Mangaluru, Hubballi*) and major Indian metros.

---

## 🏗️ Project Architecture

```text
cashmytech/
├── web_app.py            # Streamlit frontend UI, custom CSS animations, Plotly charts & maps
├── core_engine.py        # Live commodity FX/spot fetcher, defect engine, resale & EPR math
├── generate_catalog.py   # Generator script for building the 1,600+ model hardware database
├── devices_catalog.csv   # Structured elemental composition & unit weight dataset
├── requirements.txt      # Python dependencies for local & Streamlit Cloud deployment
└── README.md             # Project documentation
```

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd cashmytech
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Regenerate the master device catalog:**
   ```bash
   python generate_catalog.py
   ```

4. **Launch the application:**
   ```bash
   streamlit run web_app.py
   ```

---

## 🛠️ Tech Stack

* **Frontend & Web Framework:** Streamlit, Custom HTML5/CSS3 Keyframe Animations, Base64 Embedded Hardware Graphics
* **Data & Analytics:** Pandas, NumPy
* **Interactive Visualizations:** Plotly Express, Plotly Graph Objects, Streamlit Maps
* **Live Market Data:** Multi-source FX (`://er-api.com`) & Commodity Spot Feeds (`Yahoo Finance`)
