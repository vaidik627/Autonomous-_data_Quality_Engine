"""
Enhanced Isolation Forest Anomaly Detector
FIXED: Now properly detects ONLY on specified columns
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler
from typing import List, Dict, Any, Optional
import joblib
import logging

logger = logging.getLogger(__name__)

class IsolationForestDetector:
    """
    Enhanced Isolation Forest-based anomaly detector
    - Properly respects column selection
    - Retrains when column selection changes
    - Better multi-column support
    """
    
    def __init__(self, contamination: float = 0.1, random_state: int = 42):
        """
        Initialize Enhanced Isolation Forest detector
        
        Args:
            contamination: Expected proportion of outliers (0.0 to 0.5)
            random_state: Random seed for reproducibility
        """
        self.contamination = contamination
        self.random_state = random_state
        self.model = None
        self.scaler = RobustScaler()  # Better for outliers
        self.is_trained = False
        self.model_trained = False  # Alias for compatibility
        self.feature_names = []
        
    def train(self, data: List[Dict[str, Any]], column_names: Optional[List[str]] = None):
        """
        Train Isolation Forest model - supports multiple columns
        
        Args:
            data: Training data (list of dictionaries)
            column_names: List of columns to train on (None for all numeric)
        """
        try:
            logger.info("Training Enhanced Isolation Forest model...")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Select columns
            if column_names:
                # Support both single string and list
                if isinstance(column_names, str):
                    column_names = [column_names]
                
                missing = [col for col in column_names if col not in df.columns]
                if missing:
                    raise ValueError(f"Columns not found: {missing}")
                
                X = df[column_names].select_dtypes(include=[np.number])
            else:
                X = df.select_dtypes(include=[np.number])
            
            if X.empty:
                raise ValueError("No numeric columns found for training")
            
            self.feature_names = X.columns.tolist()
            
            # Handle missing values with median (more robust)
            X = X.fillna(X.median())
            
            # Scale features using RobustScaler (better for outliers)
            X_scaled = self.scaler.fit_transform(X)
            
            # Train Isolation Forest with optimized parameters
            self.model = IsolationForest(
                contamination=self.contamination,
                random_state=self.random_state,
                n_estimators=200,  # Increased for better accuracy
                max_samples=min(256, len(X)),  # Optimized
                max_features=1.0,  # Use all features
                bootstrap=False,
                n_jobs=-1,
                warm_start=False
            )
            
            self.model.fit(X_scaled)
            self.is_trained = True
            self.model_trained = True
            
            logger.info(f"Isolation Forest trained: {len(X)} samples, {len(self.feature_names)} features: {self.feature_names}")
            
        except Exception as e:
            logger.error(f"Error training Isolation Forest: {str(e)}")
            raise
    
    def detect(self, 
               data: List[Dict[str, Any]], 
               column_name: Optional[str] = None,
               contamination: Optional[float] = None) -> Dict[str, Any]:
        """
        Detect anomalies in data - ONLY on specified columns
        
        Args:
            data: Data to check for anomalies
            column_name: Specific column(s) to check (can be comma-separated)
            contamination: Override contamination parameter
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            # Parse column names (support comma-separated)
            column_names = None
            if column_name:
                if ',' in column_name:
                    column_names = [c.strip() for c in column_name.split(',')]
                else:
                    column_names = [column_name.strip()]
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Determine which columns to use
            if column_names:
                missing = [col for col in column_names if col not in df.columns]
                if missing:
                    raise ValueError(f"Columns not found: {missing}")
                X = df[column_names].select_dtypes(include=[np.number])
                selected_features = X.columns.tolist()
            else:
                X = df.select_dtypes(include=[np.number])
                selected_features = X.columns.tolist()
            
            if X.empty:
                raise ValueError("No numeric columns found for detection")
            
            # CRITICAL FIX: Check if we need to retrain
            need_retrain = False
            
            if not self.is_trained:
                need_retrain = True
                logger.info(f"Model not trained, will train on columns: {selected_features}")
            elif set(selected_features) != set(self.feature_names):
                need_retrain = True
                logger.info(f"Column selection changed from {self.feature_names} to {selected_features}")
                logger.info(f"Retraining model to use ONLY: {selected_features}")
            
            # Retrain if needed with ONLY the selected columns
            if need_retrain:
                self.train(data, column_names)
            
            # Now select data using ONLY the trained features
            X = df[self.feature_names].select_dtypes(include=[np.number])
            
            # Handle missing values
            X = X.fillna(X.median())
            
            # Scale features
            X_scaled = self.scaler.transform(X)
            
            # Predict anomalies (-1 for anomalies, 1 for normal)
            predictions = self.model.predict(X_scaled)
            
            # Get anomaly scores (lower/more negative is more anomalous)
            scores = self.model.score_samples(X_scaled)
            
            # Find anomaly indices
            anomaly_indices = np.where(predictions == -1)[0].tolist()
            
            # Get scores for anomalies (convert to positive for easier interpretation)
            anomaly_scores = np.abs(scores[anomaly_indices]).tolist()
            
            # Calculate statistics
            anomaly_count = len(anomaly_indices)
            anomaly_percentage = (anomaly_count / len(data)) * 100 if len(data) > 0 else 0
            
            logger.info(f"Detected {anomaly_count} anomalies ({anomaly_percentage:.2f}%) using ONLY features: {self.feature_names}")
            
            return {
                'anomaly_count': anomaly_count,
                'anomaly_percentage': anomaly_percentage,
                'anomaly_indices': anomaly_indices,
                'anomaly_scores': anomaly_scores,
                'all_scores': scores.tolist(),
                'features_used': self.feature_names,  # Return which columns were actually used
                'threshold': scores[predictions == -1].max() if anomaly_count > 0 else 0.0
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    @property
    def model_trained(self):
        """Compatibility property"""
        return self.is_trained
    
    @model_trained.setter
    def model_trained(self, value):
        """Compatibility property setter"""
        self.is_trained = value
    
    def save_model(self, filepath: str):
        """Save trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model not trained yet")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'contamination': self.contamination
        }
        
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model from disk"""
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.contamination = model_data['contamination']
        self.is_trained = True
        
        logger.info(f"Model loaded from {filepath}")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        if not self.is_trained:
            return {}
        
        # Equal importance for all features
        importance = {name: 1.0 / len(self.feature_names) 
                     for name in self.feature_names}
        
        return importance
