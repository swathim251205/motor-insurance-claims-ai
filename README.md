# 🚗 Insurance Claims AI System

A machine learning system for analyzing motor insurance claims and detecting fraud.

## Features
- ✅ 100+ synthetic claims dataset
- ✅ REST API for claim analysis
- ✅ Interactive Streamlit dashboard
- ✅ Fraud risk assessment
- ✅ Production-ready

## Tech Stack
- FastAPI
- Streamlit
- Python 3.11+
- Pandas, NumPy

## Quick Start

### Local Development
```bash
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Run API
```bash
python app_simple.py
```
Visit: http://localhost:8000/docs

### Run Dashboard
```bash
streamlit run dashboard_simple.py
```
Visit: http://localhost:8501

## Live Demo
[Add your Render URL here after deployment]

## Project Structure
```
motor-insurance-claims-ai/
├── app_simple.py              # REST API
├── dashboard_simple.py        # Streamlit dashboard
├── data/
│   └── raw/synthetic_claims.json
├── requirements.txt
└── README.md
```

## Data
100 synthetic insurance claims with:
- Claim amounts (£2000-£25000)
- Vehicle information
- Previous claims history
- Fraud risk assessment

## API Endpoints
- `GET /health` - Health check
- `GET /claims` - List all claims
- `GET /claims/{claim_id}` - Get specific claim
- `POST /analyze/{claim_id}` - Analyze claim for fraud

## License
MIT