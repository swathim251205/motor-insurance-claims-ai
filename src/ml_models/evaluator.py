"""
Evaluate and benchmark ML models.
Calculate accuracy, precision, recall, F1 score, etc.
"""

import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, classification_report,
    roc_auc_score, roc_curve
)
import logging

logger = logging.getLogger(__name__)

class ModelEvaluator:
    """Evaluate classification model performance"""
    
    def __init__(self, model):
        """
        Initialize evaluator.
        
        Args:
            model: Trained sklearn model
        """
        self.model = model
        self.results = {}
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Comprehensive model evaluation.
        
        Args:
            X_test (np.ndarray): Test features
            y_test (np.ndarray): Test labels
        
        Returns:
            Dict: All evaluation metrics
        """
        # Get predictions
        y_pred = self.model.predict(X_test)
        
        # Calculate metrics
        self.results = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred, average='weighted', zero_division=0),
            "recall": recall_score(y_test, y_pred, average='weighted', zero_division=0),
            "f1": f1_score(y_test, y_pred, average='weighted', zero_division=0),
            "confusion_matrix": confusion_matrix(y_test, y_pred),
            "classification_report": classification_report(y_test, y_pred),
        }
        
        logger.info("Model evaluation complete")
        return self.results
    
    def print_report(self):
        """Pretty print evaluation report"""
        if not self.results:
            print("No results to print. Run evaluate() first.")
            return
        
        print("\n" + "="*60)
        print("MODEL EVALUATION REPORT")
        print("="*60)
        
        print(f"\nAccuracy:  {self.results['accuracy']:.3f}")
        print(f"Precision: {self.results['precision']:.3f}")
        print(f"Recall:    {self.results['recall']:.3f}")
        print(f"F1 Score:  {self.results['f1']:.3f}")
        
        print("\nConfusion Matrix:")
        print(self.results['confusion_matrix'])
        
        print("\nClassification Report:")
        print(self.results['classification_report'])