"""
Statistical Anomaly Detector
FIXED: Now properly supports comma-separated columns
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class StatisticalDetector:
    """
    Statistical-based anomaly detector using multiple methods
    - Z-score
    - IQR (Interquartile Range)
    - Modified Z-score
    - Ensemble (combines all methods)
    """
    
    def __init__(self):
        """Initialize statistical detector"""
        pass
    
    def detect(self, 
               data: List[Dict[str, Any]], 
               column_name: Optional[str] = None,
               method: str = 'ensemble',
               z_threshold: float = 2.5,
               iqr_multiplier: float = 1.5) -> Dict[str, Any]:
        """
        Detect anomalies using statistical methods
        FIXED: Now supports comma-separated columns
        
        Args:
            data: Data to check for anomalies
            column_name: Specific column(s) to check (comma-separated for multiple)
            method: Detection method ('zscore', 'iqr', 'modified_zscore', 'ensemble')
            z_threshold: Z-score threshold for outliers (default: 2.5 for better sensitivity)
            iqr_multiplier: IQR multiplier for outlier detection
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            logger.info(f"Statistical anomaly detection using {method} method...")
            
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Parse column names (support comma-separated)
            column_names = None
            if column_name:
                if ',' in column_name:
                    column_names = [c.strip() for c in column_name.split(',')]
                    logger.info(f"Detecting on SPECIFIC columns: {column_names}")
                else:
                    column_names = [column_name.strip()]
                    logger.info(f"Detecting on SINGLE column: {column_names}")
            else:
                logger.info("Detecting on ALL numeric columns")
            
            # Select numeric columns
            if column_names:
                missing = [col for col in column_names if col not in df.columns]
                if missing:
                    raise ValueError(f"Columns not found: {missing}")
                X = df[column_names].select_dtypes(include=[np.number])
                logger.info(f"Using columns: {X.columns.tolist()}")
            else:
                X = df.select_dtypes(include=[np.number])
                logger.info(f"Using ALL numeric columns: {X.columns.tolist()}")
            
            if X.empty:
                raise ValueError("No numeric columns found for detection")
            
            # Detect anomalies based on method
            if method == 'ensemble':
                # Use multiple methods and combine results
                anomaly_mask = self._ensemble_method(X, z_threshold, iqr_multiplier)
            elif method == 'zscore':
                anomaly_mask = self._zscore_method(X, z_threshold)
            elif method == 'iqr':
                anomaly_mask = self._iqr_method(X, iqr_multiplier)
            elif method == 'modified_zscore':
                anomaly_mask = self._modified_zscore_method(X, z_threshold)
            else:
                raise ValueError(f"Unknown method: {method}")
            
            # Combine anomalies across all columns (any column is anomalous)
            combined_mask = anomaly_mask.any(axis=1)
            
            # Find anomaly indices
            anomaly_indices = np.where(combined_mask)[0].tolist()
            
            # Calculate anomaly scores (distance from normal)
            if method == 'zscore' or method == 'modified_zscore' or method == 'ensemble':
                scores = np.abs(stats.zscore(X, nan_policy='omit')).max(axis=1)
            else:  # IQR
                Q1 = X.quantile(0.25)
                Q3 = X.quantile(0.75)
                IQR = Q3 - Q1
                scores = ((X < (Q1 - iqr_multiplier * IQR)) | 
                         (X > (Q3 + iqr_multiplier * IQR))).sum(axis=1)
            
            anomaly_scores = scores[combined_mask].tolist()
            
            # Calculate statistics
            anomaly_count = len(anomaly_indices)
            anomaly_percentage = (anomaly_count / len(data)) * 100 if len(data) > 0 else 0
            
            logger.info(f"Detected {anomaly_count} anomalies ({anomaly_percentage:.2f}%) in columns: {X.columns.tolist()}")
            
            return {
                'anomaly_count': anomaly_count,
                'anomaly_percentage': anomaly_percentage,
                'anomaly_indices': anomaly_indices,
                'anomaly_scores': anomaly_scores,
                'all_scores': scores.tolist(),
                'features_used': X.columns.tolist(),  # Return which columns were used
                'method': method
            }
            
        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            raise
    
    def _zscore_method(self, X: pd.DataFrame, threshold: float = 2.5) -> pd.DataFrame:
        """
        Z-score method for anomaly detection
        
        Args:
            X: Data to check
            threshold: Z-score threshold (default: 2.5 for better sensitivity)
            
        Returns:
            Boolean DataFrame indicating anomalies
        """
        z_scores = np.abs(stats.zscore(X, nan_policy='omit'))
        return pd.DataFrame(z_scores > threshold, columns=X.columns, index=X.index)
    
    def _iqr_method(self, X: pd.DataFrame, multiplier: float = 1.5) -> pd.DataFrame:
        """
        IQR (Interquartile Range) method for anomaly detection
        
        Args:
            X: Data to check
            multiplier: IQR multiplier (default: 1.5)
            
        Returns:
            Boolean DataFrame indicating anomalies
        """
        Q1 = X.quantile(0.25)
        Q3 = X.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - multiplier * IQR
        upper_bound = Q3 + multiplier * IQR
        
        return (X < lower_bound) | (X > upper_bound)
    
    def _modified_zscore_method(self, X: pd.DataFrame, threshold: float = 2.5) -> pd.DataFrame:
        """
        Modified Z-score method using MAD (Median Absolute Deviation)
        More robust to outliers than standard Z-score
        
        Args:
            X: Data to check
            threshold: Modified Z-score threshold
            
        Returns:
            Boolean DataFrame indicating anomalies
        """
        median = X.median()
        mad = np.median(np.abs(X - median))
        
        # Avoid division by zero - use np.where for both Series and scalar
        if isinstance(mad, pd.Series):
            mad = np.where(mad == 0, 1e-10, mad)
        else:
            mad = 1e-10 if mad == 0 else mad
        
        modified_z_scores = 0.6745 * (X - median) / mad
        
        return pd.DataFrame(np.abs(modified_z_scores) > threshold, columns=X.columns, index=X.index)
    
    def _ensemble_method(self, X: pd.DataFrame, z_threshold: float = 2.5, 
                        iqr_multiplier: float = 1.5) -> pd.DataFrame:
        """
        Ensemble method combining multiple detection techniques
        An anomaly is flagged if detected by at least 2 out of 3 methods
        
        Args:
            X: Data to check
            z_threshold: Z-score threshold
            iqr_multiplier: IQR multiplier
            
        Returns:
            Boolean DataFrame indicating anomalies
        """
        # Get results from all three methods
        zscore_anomalies = self._zscore_method(X, z_threshold)
        iqr_anomalies = self._iqr_method(X, iqr_multiplier)
        modified_z_anomalies = self._modified_zscore_method(X, z_threshold)
        
        # Voting: at least 2 out of 3 methods must agree
        votes = zscore_anomalies.astype(int) + iqr_anomalies.astype(int) + modified_z_anomalies.astype(int)
        
        return votes >= 2
