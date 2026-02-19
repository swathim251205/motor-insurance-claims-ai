"""
Clean and preprocess data for machine learning.
Handles missing values, outliers, and formatting.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class DataCleaner:
    """Clean and preprocess insurance claims data"""
    
    def __init__(self):
        """Initialize cleaner"""
        self.logger = logger
        self.cleaning_report = {}
    
    def handle_missing_values(self, df: pd.DataFrame, strategy: str = 'drop') -> pd.DataFrame:
        """
        Handle missing values in dataset.
        
        Strategies:
        1. 'drop' - Remove rows with missing values
        2. 'mean' - Fill with average (numeric columns)
        3. 'forward_fill' - Use previous value
        4. 'custom' - Use specified values
        
        Args:
            df (pd.DataFrame): Data with missing values
            strategy (str): How to handle missing values
        
        Returns:
            pd.DataFrame: Cleaned data
        """
        before_rows = len(df)
        
        if strategy == 'drop':
            df = df.dropna()
            self.logger.info(f"Dropped {before_rows - len(df)} rows with missing values")
        
        elif strategy == 'mean':
            # Fill numeric columns with mean
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
            
            # Fill categorical with mode
            categorical_cols = df.select_dtypes(include=['object']).columns
            df[categorical_cols] = df[categorical_cols].fillna(df[categorical_cols].mode()[0])
            
            self.logger.info("Filled missing values with mean/mode")
        
        elif strategy == 'forward_fill':
            df = df.fillna(method='ffill')
            self.logger.info("Forward filled missing values")
        
        return df
    
    def remove_outliers(self, df: pd.DataFrame, column: str, threshold: float = 3.0) -> pd.DataFrame:
        """
        Remove outliers using Z-score method.
        
        Why Z-score?
        - Statistical approach
        - Measures how many standard deviations away from mean
        - Threshold 3 = 99.7% of data
        
        Args:
            df (pd.DataFrame): Data potentially containing outliers
            column (str): Column to check for outliers
            threshold (float): Z-score threshold (default 3)
        
        Returns:
            pd.DataFrame: Data without outliers
        """
        if column not in df.columns:
            self.logger.warning(f"Column {column} not found")
            return df
        
        before_rows = len(df)
        
        # Calculate Z-scores
        z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
        
        # Keep rows with Z-score below threshold
        df = df[z_scores < threshold]
        
        self.logger.info(f"Removed {before_rows - len(df)} outliers from {column}")
        return df
    
    def normalize_column(self, df: pd.DataFrame, column: str, method: str = 'minmax') -> pd.DataFrame:
        """
        Normalize (scale) numeric columns.
        
        Methods:
        1. 'minmax' - Scale to [0, 1]
        2. 'zscore' - Standard normalization (mean=0, std=1)
        
        Why normalize?
        - ML models work better with similar scales
        - Prevents large numbers from dominating
        - Speeds up training
        
        Args:
            df (pd.DataFrame): Data to normalize
            column (str): Column to normalize
            method (str): Normalization method
        
        Returns:
            pd.DataFrame: Data with normalized column
        """
        if method == 'minmax':
            min_val = df[column].min()
            max_val = df[column].max()
            df[f"{column}_normalized"] = (df[column] - min_val) / (max_val - min_val)
            self.logger.info(f"Min-Max normalized {column}")
        
        elif method == 'zscore':
            mean = df[column].mean()
            std = df[column].std()
            df[f"{column}_normalized"] = (df[column] - mean) / std
            self.logger.info(f"Z-score normalized {column}")
        
        return df
    
    def encode_categorical(self, df: pd.DataFrame, column: str, method: str = 'label') -> pd.DataFrame:
        """
        Convert categorical text to numbers.
        
        Why encode?
        - ML models work with numbers, not text
        - Two main approaches:
          1. Label encoding: A=0, B=1, C=2 (for ordinal data)
          2. One-hot encoding: A=(1,0,0), B=(0,1,0) (for nominal)
        
        Args:
            df (pd.DataFrame): Data with categorical column
            column (str): Column to encode
            method (str): 'label' or 'onehot'
        
        Returns:
            pd.DataFrame: Data with encoded column
        """
        if method == 'label':
            # Label encoding (A→0, B→1, etc.)
            unique_values = df[column].unique()
            mapping = {val: idx for idx, val in enumerate(unique_values)}
            df[f"{column}_encoded"] = df[column].map(mapping)
            self.logger.info(f"Label encoded {column}: {mapping}")
        
        elif method == 'onehot':
            # One-hot encoding
            encoded = pd.get_dummies(df[column], prefix=column)
            df = pd.concat([df, encoded], axis=1)
            self.logger.info(f"One-hot encoded {column}")
        
        return df
    
    def validate_data(self, df: pd.DataFrame) -> Dict:
        """
        Validate data quality and return report.
        
        Checks:
        - Data types correct?
        - Value ranges reasonable?
        - Missing values?
        - Duplicates?
        
        Args:
            df (pd.DataFrame): Data to validate
        
        Returns:
            Dict: Validation report
        """
        report = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "missing_values": df.isnull().sum().sum(),
            "duplicates": df.duplicated().sum(),
            "memory_usage_mb": df.memory_usage(deep=True).sum() / (1024**2),
            "column_details": {}
        }
        
        # Check each column
        for column in df.columns:
            col_report = {
                "dtype": str(df[column].dtype),
                "non_null": df[column].notna().sum(),
                "null_count": df[column].isna().sum(),
                "unique_values": df[column].nunique(),
            }
            
            # For numeric columns, add stats
            if df[column].dtype in ['int64', 'float64']:
                col_report.update({
                    "mean": df[column].mean(),
                    "std": df[column].std(),
                    "min": df[column].min(),
                    "max": df[column].max(),
                })
            
            report["column_details"][column] = col_report
        
        return report
    
    def clean_pipeline(self, df: pd.DataFrame, config: Dict = None) -> Tuple[pd.DataFrame, Dict]:
        """
        Complete cleaning pipeline.
        Applies multiple cleaning steps in sequence.
        
        Args:
            df (pd.DataFrame): Raw data
            config (Dict): Configuration for cleaning steps
        
        Returns:
            Tuple[pd.DataFrame, Dict]: Cleaned data and report
        """
        self.logger.info(f"Starting cleaning pipeline on {len(df)} rows")
        
        # Default configuration
        if config is None:
            config = {
                'missing_value_strategy': 'drop',
                'remove_outliers': True,
                'normalize_numeric': ['claim_amount', 'vehicle_year'],
                'encode_categorical': ['claim_status', 'incident_cause']
            }
        
        # Step 1: Handle missing values
        df = self.handle_missing_values(df, strategy=config.get('missing_value_strategy', 'drop'))
        
        # Step 2: Remove outliers
        if config.get('remove_outliers', False):
            for column in df.select_dtypes(include=[np.number]).columns:
                df = self.remove_outliers(df, column)
        
        # Step 3: Normalize numeric columns
        for column in config.get('normalize_numeric', []):
            if column in df.columns:
                df = self.normalize_column(df, column, method='minmax')
        
        # Step 4: Encode categorical columns
        for column in config.get('encode_categorical', []):
            if column in df.columns:
                df = self.encode_categorical(df, column, method='label')
        
        # Step 5: Validate final data
        validation_report = self.validate_data(df)
        
        self.logger.info(f"Cleaning complete! Final dataset: {len(df)} rows, {len(df.columns)} columns")
        
        return df, validation_report

# Practical usage
if __name__ == "__main__":
    # Load synthetic data
    df = pd.read_csv("data/raw/synthetic_claims.csv")
    
    # Create cleaner
    cleaner = DataCleaner()
    
    # Clean data
    clean_df, report = cleaner.clean_pipeline(df)
    
    # Save cleaned data
    clean_df.to_csv("data/processed/claims_cleaned.csv", index=False)
    
    # Print report
    import json
    print(json.dumps(report, indent=2, default=str))