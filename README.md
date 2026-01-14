# Migra-Trace 2026: Real-Time Urban Mobility & Resource Planning Engine

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28%2B-FF4B4B)
![Status](https://img.shields.io/badge/Status-Prototype-green)

Migra-Trace 2026 is a predictive analytics engine designed to eliminate "Ghost Infrastructure" by forecasting urban migration patterns in real-time. By leveraging **Aadhaar Demographic Update data**, it provides a "Real-time Census" that enables government agencies to allocate resources dynamically before crises occur.

---

## 🚀 Problem Statement
Traditional urban planning relies on the **decennial Census**, which is updated only every 10 years. In rapidly developing nations like India, this leads to:
*   **Ghost Infrastructure**: Schools and hospitals built in areas where populations have already left.
*   **Resource Lag**: Critical shortages of ration (PDS) and water in emerging urban slums that "don't exist" on paper yet.
*   **Unplanned Urban Sprawl**: Administrative blindness to sudden demographic shifts caused by industrial projects or drought.

## 💡 The Solution: Real-Time Mobility Mapping
Migra-Trace 2026 transforms administrative metadata (Address/PIN code updates) into actionable intelligence.

### Key Capabilities
1.  **Migration Pressure Score (MPS)**: A composite metric (0-100) that identifies districts at risk of infrastructure collapse.
    *   *Formula*: based on Inflow Volume, Demographic Shift (PSI), and Anomalous Spikes.
2.  **6-Month Forecasting**: Uses **Prophet** and **Random Forest** models to predict population surges.
3.  **Anomaly Detection**: Flags sudden "Forced Migration" events (e.g., potential distress migration) using **Isolation Forests**.
4.  **Executive Dashboard**: A plain-English interface for policymakers to simulate resource allocation scenarios.

---

## 🛠️ Tech Stack
*   **Backend**: Python, Pandas, NumPy
*   **Data Processing**: Scikit-learn (Clustering, Preprocessing, Isolation Forest)
*   **Time-Series**: Facebook Prophet
*   **Frontend**: Streamlit, Plotly (Interactive Visualizations)
*   **Data Source**: UIDAI Open Data (Demographic Updates & Enrolment)

---

## 📂 Project Structure

```text
MigraTrace-2026/
├── data/
│   ├── raw/                      # Place your UIDAI CSV datasets here
│   └── processed/                # Generated features and clean data
├── src/
│   ├── data_engine.py            # ETL Pipeline: Cleaning & Imputation
│   ├── main.py                   # Main Driver Script for Data Processing
│   ├── models/
│   │   ├── pressure.py           # Logic for Migration Pressure Score
│   │   ├── anomaly.py            # Isolation Forest Implementation
│   │   ├── cluster.py            # K-Means Clustering for "Hub" detection
│   │   └── forecast.py           # Time-series forecasting modules
│   └── district_mapper.py        # Utilities for robust name mapping
├── dashboard/
│   └── app.py                    # Streamlit Dashboard application
├── requirements.txt              # Project dependencies
└── README.md                     # Project Documentation
```

---

## 🔧 Setup & Installation

### Prerequisites
*   Python 3.8 or higher installed.

### Step 1: Clone the Repository
```bash
git clone https://github.com/Meowz-18/Migratrace.git
cd Migratrace
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Data Pipeline
This processes the raw data, calculates the MPS, and trains the models.
```bash
python src/main.py
```
*Output will be saved to `data/processed/migration_features.csv`.*

### Step 4: Launch the Dashboard
```bash
streamlit run dashboard/app.py
```

---

## 📊 Methodology Highlights

### 1. Handling Missing Data
We use **Frequency-based Imputation** for missing district names and utilize a rigorous **Name Normalization** layer (e.g., mapping "Bombay" -> "Mumbai City") to ensure data integrity.

### 2. The Migration Pressure Score (MPS)
$$ MPS_{d,t} = \alpha \cdot \mathcal{I}_{d,t} + \beta \cdot \text{PSI}_{d,t} + \gamma \cdot \mathcal{A}_{d,t} $$
*   **Migration Intensity ($\mathcal{I}$)**: Normalized volume of inflow.
*   **PSI**: Population Stability Index (demographic shift).
*   **Architecture**: Weights are tuned to prioritize sustained high-volume inflow while respecting sudden anomalies.

---

## 🔮 Future Roadmap
- [ ] Integration with **MyGov** APIs for automated alerts to District Collectors.
- [ ] **Granular Block-level** forecasting (currently District/PIN level).
- [ ] **Real-time GIS Layer** for overlaying on Bhuvan Maps.

---

**Developed for UIDAI Hackathon 2026**
*Transforming Data into Digital Public Infrastructure.*
