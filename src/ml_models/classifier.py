"""
Classify insurance claims for decision support.
Predicts: Approve / Review / Deny
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class ClaimClassifier:
    """
    ML classifier for insurance claim decisions.
    Predicts: Approve, Review, or Deny.
    """
    
    def __init__(self):
        """Initialize classifier components"""
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
    
    def prepare_features(self, claim: Dict) -> np.ndarray:
        """
        Convert claim data to ML features.
        
        Args:
            claim (Dict): Claim data
        
        Returns:
            np.ndarray: Feature vector
        """
        # Extract numeric features
        features = np.array([
            claim.get("claim_amount", 0),
            claim.get("vehicle_year", 2020),
            claim.get("previous_claims", 0),
            claim.get("years_as_customer", 1),
            1.0 if claim.get("clean_driving_record", True) else 0.0,
            claim.get("injuries", {}).get("number_injured", 0),
            claim.get("damage", {}).get("estimated_repair_cost", 0),
        ])
        
        self.feature_names = [
            "claim_amount", "vehicle_year", "previous_claims",
            "years_as_customer", "clean_driving_record",
            "number_injured", "repair_cost"
        ]
        
        return features.reshape(1, -1)
    
    def train(self, claims: List[Dict], labels: List[int]):
        """
        Train classifier on historical claims.
        
        Args:
            claims (List[Dict]): Historical claim data
            labels (List[int]): Outcomes (0=Deny, 1=Review, 2=Approve)
        """
        print("Training classifier...")
        
        # Prepare features
        X = np.array([self.prepare_features(c)[0] for c in claims])
        y = np.array(labels)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        print(f"✓ Model trained on {len(claims)} examples")
        print(f"  Feature importance:")
        for fname, importance in zip(self.feature_names, self.model.feature_importances_):
            print(f"    {fname}: {importance:.3f}")
    
    def predict(self, claim: Dict) -> Dict:
        """
        Predict claim outcome.
        
        Args:
            claim (Dict): Claim to classify
        
        Returns:
            Dict: Prediction with confidence
        """
        if not self.is_trained:
            return {"error": "Model not trained"}
        
        # Prepare features
        X = self.prepare_features(claim)
        X_scaled = self.scaler.transform(X)
        
        # Predict
        prediction = self.model.predict(X_scaled)[0]
        probabilities = self.model.predict_proba(X_scaled)[0]
        
        # Map to decision
        decisions = {0: "DENY", 1: "REVIEW", 2: "APPROVE"}
        decision = decisions[prediction]
        
        # Confidence is probability of predicted class
        confidence = probabilities[prediction]
        
        return {
            "decision": decision,
            "confidence": float(confidence),
            "probabilities": {
                decisions[i]: float(p) for i, p in enumerate(probabilities)
            }
        }
    
    def save(self, filepath: str):
        """Save trained model"""
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)
        logger.info(f"Saved model to {filepath}")
    
    def load(self, filepath: str):
        """Load trained model"""
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]
        self.is_trained = True
        logger.info(f"Loaded model from {filepath}")

# Example usage
if __name__ == "__main__":
    classifier = ClaimClassifier()
    
    # Training data (in real world, from historical claims)
    training_claims = [
        {
            "claim_amount": 3000,
            "vehicle_year": 2020,
            "previous_claims": 0,
            "years_as_customer": 5,
            "clean_driving_record": True,
            "injuries": {"number_injured": 0},
            "damage": {"estimated_repair_cost": 3000}
        },
        # ... more claims
    ]
    training_labels = [2, 2, 1, 0, 2]  # 2=Approve, 1=Review, 0=Deny
    
    # Train
    classifier.train(training_claims[:2], [2, 1])
    
    # Test
    test_claim = {
        "claim_amount": 15000,
        "vehicle_year": 2018,
        "previous_claims": 3,
        "years_as_customer": 2,
        "clean_driving_record": False,
        "injuries": {"number_injured": 2},
        "damage": {"estimated_repair_cost": 5000}
    }
    
    result = classifier.predict(test_claim)
    print(f"\nPrediction: {result['decision']}")
    print(f"Confidence: {result['confidence']:.1%}")