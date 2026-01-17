# Bharat Aadhaar

## Unlocking Societal Trends in Aadhaar Enrolment and Updates

A data analysis platform for examining societal patterns in Aadhaar services across India. Visit Docs folder for project report(Hackathon Submission).

---

## Project Structure

```
uidai_hackathon/
├── backend/           # Flask API server
│   ├── api/           # API route blueprints
│   ├── data/          # Data loader utilities
│   ├── models/        # ML models (forecasting, anomaly detection)
│   └── app.py         # Main Flask application
├── frontend/          # Next.js dashboard
│   ├── app/           # Pages (insights, forecast, anomalies, optimize)
│   ├── components/    # Reusable UI components
│   └── lib/           # API client and utilities
├── data/
│   ├── raw/           # Original Aadhaar datasets (biometric, demographic, enrolment)
│   └── cleaned/       # Cleaned and standardized datasets
├── scripts/           # Python analysis scripts
│   ├── data_cleaner.py       # Data cleaning pipeline
│   ├── eda_analysis.py       # Exploratory data analysis
│   └── societal_analysis.py  # Societal insights generation
└── docs/              # Documentation and reports
    └── REPORT.md  # Main submission report
```

---

## Key Features

- **Societal Insights Dashboard**: View regional distribution, age demographics, and policy recommendations
- **Data Cleaning Pipeline**: 55+ state name standardizations, pincode validation, test data removal
- **Comprehensive Analysis**: Univariate, bivariate, and trivariate analysis with societal focus

---

## Getting Started

### 1. Run Data Cleaning (if needed)
```bash
cd scripts
python data_cleaner.py
```

### 2. Start Backend
```bash
cd backend
python app.py
```

### 3. Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Access Dashboard
Visit `http://localhost:3000` for the main dashboard or `http://localhost:3000/insights` for societal insights.

---

## Key Findings

| Metric | Value | Interpretation |
|--------|-------|----------------|
| Child Enrolment | 65.3% | Strong birth-Aadhaar integration |
| Update:Enrolment Ratio | 21.91 | Mature ecosystem |
| Total Transactions | 124.5M | High service utilization |

---

## Tech Stack

- **Backend**: Flask, Pandas, Prophet, LightGBM
- **Frontend**: Next.js 15, React, Tailwind CSS, shadcn/ui
- **Data**: CSV datasets (~458 MB cleaned)
