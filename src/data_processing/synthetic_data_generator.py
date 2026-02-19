"""
Generate synthetic insurance claim documents for training.
Creates realistic but artificial claim data.
"""

import random
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict
import pandas as pd

class SyntheticClaimGenerator:
    """Generate realistic synthetic insurance claims"""
    
    def __init__(self):
        """Initialize generator with data samples"""
        
        # Common accident causes
        self.causes = [
            "rear-end collision",
            "side impact collision",
            "front-end collision",
            "single-vehicle accident",
            "hit-and-run",
            "parking lot incident",
            "animal strike",
            "weather-related incident",
            "mechanical failure",
            "driver error"
        ]
        
        # Injury severity levels
        self.injury_levels = [
            "no injury",
            "minor injury",
            "moderate injury",
            "severe injury",
            "critical injury"
        ]
        
        # Vehicle types
        self.vehicles = [
            "sedan",
            "SUV",
            "van",
            "truck",
            "motorcycle",
            "coupe",
            "hatchback"
        ]
        
        # Locations in UK (realistic for insurance)
        self.uk_locations = [
            "London, Greater London",
            "Manchester, Greater Manchester",
            "Birmingham, West Midlands",
            "Leeds, West Yorkshire",
            "Glasgow, Scotland",
            "Sheffield, South Yorkshire",
            "Bristol, Somerset",
            "Edinburgh, Scotland",
            "Liverpool, Merseyside",
            "Newcastle, Tyne and Wear"
        ]
        
        # Fraud indicators (realistic patterns)
        self.fraud_indicators = [
            "multiple recent claims",
            "conflicting witness statements",
            "injuries inconsistent with damage",
            "delayed claim reporting",
            "missing supporting documentation",
            "inconsistent medical records"
        ]
    
    def generate_claim_id(self) -> str:
        """
        Generate realistic claim ID.
        Format: CLM-YYYY-XXXXX
        """
        year = datetime.now().year
        sequence = random.randint(10000, 99999)
        return f"CLM-{year}-{sequence}"
    
    def generate_policy_number(self) -> str:
        """
        Generate realistic policy number.
        Format: POL1234567890
        """
        return f"POL{random.randint(1000000000, 9999999999)}"
    
    def generate_incident_date(self) -> str:
        """Generate incident date (within last 90 days)"""
        days_back = random.randint(1, 90)
        incident_date = datetime.now() - timedelta(days=days_back)
        return incident_date.strftime("%Y-%m-%d")
    
    def generate_claim_amount(self) -> float:
        """
        Generate realistic claim amount.
        Motor insurance claims: £500 - £50,000
        """
        # Most claims are in the £2,000 - £10,000 range
        if random.random() < 0.7:  # 70% of claims
            amount = random.uniform(2000, 10000)
        else:  # 30% high-value claims
            amount = random.uniform(10000, 50000)
        
        return round(amount, 2)
    
    def generate_injury_report(self) -> Dict:
        """Generate injury details"""
        severity = random.choice(self.injury_levels)
        
        return {
            "severity": severity,
            "number_injured": random.randint(0, 3) if severity != "no injury" else 0,
            "hospitalization_required": severity in ["severe injury", "critical injury"],
            "medical_treatment_cost": random.uniform(0, 5000) if severity != "no injury" else 0
        }
    
    def generate_damage_report(self) -> Dict:
        """Generate vehicle damage details"""
        damage_types = ["windscreen", "bumper", "bodywork", "mechanical", "interior", "frame"]
        damaged_components = random.sample(damage_types, k=random.randint(1, 4))
        
        return {
            "vehicle_damage": damaged_components,
            "estimated_repair_cost": random.uniform(1000, 30000),
            "vehicle_total_loss": random.random() < 0.05  # 5% are write-offs
        }
    
    def assess_fraud_risk(self) -> Dict:
        """Assess fraud risk level"""
        num_indicators = random.randint(0, 3)
        fraud_flags = random.sample(self.fraud_indicators, k=num_indicators)
        
        # Risk level based on number of indicators
        if len(fraud_flags) == 0:
            risk_level = "low"
            confidence = 0.95
        elif len(fraud_flags) == 1:
            risk_level = "medium"
            confidence = 0.70
        else:
            risk_level = "high"
            confidence = random.uniform(0.75, 0.95)
        
        return {
            "risk_level": risk_level,
            "fraud_indicators_found": fraud_flags,
            "confidence_score": round(confidence, 3),
            "recommendation": "APPROVE" if risk_level == "low" else "REVIEW" if risk_level == "medium" else "DENY"
        }
    
    def generate_single_claim(self) -> Dict:
        """Generate a complete synthetic claim record"""
        
        # Generate basic info
        claim = {
            "claim_id": self.generate_claim_id(),
            "policy_number": self.generate_policy_number(),
            "incident_date": self.generate_incident_date(),
            "claim_amount": self.generate_claim_amount(),
            "claim_status": random.choice(["pending", "approved", "rejected", "under_review"]),
            
            # Incident details
            "incident_location": random.choice(self.uk_locations),
            "incident_cause": random.choice(self.causes),
            "incident_time": f"{random.randint(0, 23):02d}:{random.randint(0, 59):02d}",
            
            # Vehicle information
            "vehicle_type": random.choice(self.vehicles),
            "vehicle_year": random.randint(2010, 2024),
            "vehicle_mileage": random.randint(5000, 150000),
            
            # Claim details
            "claimant_age": random.randint(18, 80),
            "years_as_customer": random.randint(1, 30),
            "previous_claims": random.randint(0, 5),
            "clean_driving_record": random.random() < 0.7,  # 70% have clean records
        }
        
        # Add injury and damage reports
        claim["injuries"] = self.generate_injury_report()
        claim["damage"] = self.generate_damage_report()
        
        # Add fraud assessment
        claim["fraud_assessment"] = self.assess_fraud_risk()
        
        return claim
    
    def generate_batch(self, num_claims: int = 100) -> List[Dict]:
        """
        Generate a batch of claims.
        
        Args:
            num_claims (int): Number of claims to generate
        
        Returns:
            List[Dict]: List of claim records
        """
        print(f"Generating {num_claims} synthetic claims...")
        claims = []
        
        for i in range(num_claims):
            claim = self.generate_single_claim()
            claims.append(claim)
            
            # Progress indicator
            if (i + 1) % 10 == 0:
                print(f"  Generated {i + 1}/{num_claims} claims")
        
        print(f"✓ Generated {num_claims} claims successfully!")
        return claims
    
    def save_as_json(self, claims: List[Dict], filepath: str):
        """
        Save claims as JSON (for API testing).
        
        Args:
            claims (List[Dict]): List of claim records
            filepath (str): Where to save the file
        """
        with open(filepath, 'w') as f:
            json.dump(claims, f, indent=2)
        print(f"✓ Saved {len(claims)} claims to {filepath}")
    
    def save_as_csv(self, claims: List[Dict], filepath: str):
        """
        Save claims as CSV (for data analysis).
        
        Args:
            claims (List[Dict]): List of claim records
            filepath (str): Where to save the file
        """
        # Flatten nested dictionaries for CSV
        flattened = []
        for claim in claims:
            flat_claim = claim.copy()
            
            # Flatten injuries
            flat_claim.update({
                f"injuries_{k}": v for k, v in claim["injuries"].items()
            })
            
            # Flatten damage
            flat_claim.update({
                f"damage_{k}": str(v) for k, v in claim["damage"].items()
            })
            
            # Flatten fraud assessment
            flat_claim.update({
                f"fraud_{k}": str(v) for k, v in claim["fraud_assessment"].items()
            })
            
            # Remove original nested dicts
            del flat_claim["injuries"]
            del flat_claim["damage"]
            del flat_claim["fraud_assessment"]
            
            flattened.append(flat_claim)
        
        df = pd.DataFrame(flattened)
        df.to_csv(filepath, index=False)
        print(f"✓ Saved {len(claims)} claims to {filepath}")

# Usage example
if __name__ == "__main__":
    # Create generator
    generator = SyntheticClaimGenerator()
    
    # Generate 100 claims
    claims = generator.generate_batch(100)
    
    # Show first claim
    print("\n" + "="*60)
    print("Example Generated Claim:")
    print("="*60)
    print(json.dumps(claims[0], indent=2))
    
    # Save to files
    generator.save_as_json(claims, "data/raw/synthetic_claims.json")
    generator.save_as_csv(claims, "data/raw/synthetic_claims.csv")