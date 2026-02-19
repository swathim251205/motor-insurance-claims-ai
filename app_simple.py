#!/usr/bin/env python3
"""Simple Insurance Claims API"""
from fastapi import FastAPI
import json

app = FastAPI(title="Insurance Claims API", version="1.0")

# Load synthetic data
with open("data/raw/synthetic_claims.json") as f:
    claims_db = {c["claim_id"]: c for c in json.load(f)}

@app.get("/health")
def health():
    return {"status": "healthy", "claims_loaded": len(claims_db)}

@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    if claim_id not in claims_db:
        return {"error": "Claim not found"}
    return claims_db[claim_id]

@app.get("/claims")
def list_claims(limit: int = 10):
    claims = list(claims_db.values())[:limit]
    return {"total": len(claims_db), "returned": len(claims), "claims": claims}

@app.post("/analyze/{claim_id}")
def analyze_claim(claim_id: str):
    if claim_id not in claims_db:
        return {"error": "Claim not found"}
    
    claim = claims_db[claim_id]
    fraud_score = 0
    if claim["previous_claims"] > 3:
        fraud_score += 30
    if not claim["clean_driving_record"]:
        fraud_score += 20
    if claim["claim_amount"] > 20000:
        fraud_score += 15
    
    risk = "HIGH" if fraud_score > 50 else "MEDIUM" if fraud_score > 25 else "LOW"
    
    return {
        "claim_id": claim_id,
        "fraud_risk": risk,
        "fraud_score": fraud_score,
        "recommendation": "APPROVE" if risk == "LOW" else "REVIEW"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)