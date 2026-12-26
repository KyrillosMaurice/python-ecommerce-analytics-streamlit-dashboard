# E-Commerce Customer Analytics & Executive Dashboard

An interactive, end-to-end Python analytics platform featuring **Cohort Retention Analysis**, **RFM Customer Segmentation**, **SciPy Statistical Hypothesis Testing**, and a dark-mode **Streamlit + Plotly Executive Dashboard**.

> **Live Interactive Dashboard:** https://python-ecommerce-analytics-app-dashboard-ccce2hxfsxdtu9hskop9p.streamlit.app/

---

## Key Features

- **Executive Streamlit Dashboard (`app.py`):**
  - Dynamic sidebar filters (`Month Range`, `Category`, `Region`, `Payment Method`) updating all KPIs, charts, and tables in real time.
  - Custom dark-mode UI with KPI cards and one-click **Excel Export (`.xlsx`)**.
- **Customer Retention & RFM Engine (`src/analyzer.py`):**
  - **Cohort Retention Matrix:** Tracks monthly repeat-purchase rates across customer acquisition cohorts.
  - **RFM Segmentation:** Classifies customers into `Champions`, `Loyal Customers`, `Potential Loyalists`, `At Risk`, and `Hibernating` using vectorized `NumPy` rules.
- **Statistical Hypothesis Testing (`SciPy`):**
  - **One-Way ANOVA:** Validates revenue differences across product categories (`p < 0.05`).
  - **Welch's T-Test:** Evaluates Q4 peak-season vs. non-peak order value differences.
- **Standalone HTML Report (`src/visualizer.py`):**
  - Generates an offline interactive `Plotly` HTML report via `python main.py`.

---

## Project Structure

```text
ecommerce_customer_analytics/
├── .streamlit/
│   └── config.toml                  # Custom dark theme configuration
├── data/
│   └── ecommerce_transactions.csv   # 12-month synthetic transaction dataset
├── reports/
│   └── interactive_eda_report.html  # Standalone interactive Plotly report
├── src/
│   ├── __init__.py
│   ├── data_generator.py            # Synthetic 12-month e-commerce generator
│   ├── analyzer.py                  # Cohort, RFM & SciPy statistical engine
│   └── visualizer.py                # Interactive Plotly chart builder
├── app.py                           # Live Streamlit executive dashboard
├── main.py                          # CLI pipeline runner
├── requirements.txt
└── README.md
```

---

## Tech Stack

- **Python 3.10+**
- **Streamlit** (Interactive web dashboard)
- **Plotly** (Interactive charts, heatmaps, treemaps, box plots)
- **Pandas & NumPy** (Data manipulation & vectorized segmentation)
- **SciPy** (ANOVA & Welch's T-Test)
- **OpenPyXL** (Formatted Excel export)

---

## How to Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the interactive dashboard:**
   ```bash
   streamlit run app.py
   ```

3. *(Optional)* **Run the CLI analytics & HTML report pipeline:**
   ```bash
   python main.py
   ```
