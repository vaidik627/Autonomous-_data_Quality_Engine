"""
Feature Engineer
Extracts ML features from raw data for anomaly detection and health scoring
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any
from scipy import stats
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """
    Extract statistical and ML features from datasets
    """
    
    def __init__(self):
        """Initialize Feature Engineer"""
        pass
    
    def extract_features(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract comprehensive features from dataset
        
        Args:
            data: Raw data as list of dictionaries
            
        Returns:
            Dictionary of extracted features
        """
        try:
            logger.info("Extracting features from dataset...")
            
            df = pd.DataFrame(data)
            
            features = {}
            
            # Basic statistics
            features.update(self._extract_basic_stats(df))
            
            # Null/missing value features
            features.update(self._extract_null_features(df))
            
            # Duplicate features
            features.update(self._extract_duplicate_features(df))
            
            # Numerical features
            features.update(self._extract_numerical_features(df))
            
            # Categorical features
            features.update(self._extract_categorical_features(df))
            
            # Correlation features
            features.update(self._extract_correlation_features(df))
            
            # Distribution features
            features.update(self._extract_distribution_features(df))
            
            logger.info(f"Extracted {len(features)} features")
            
            return features
            
        except Exception as e:
            logger.error(f"Error extracting features: {str(e)}")
            raise
    
    def _extract_basic_stats(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract basic dataset statistics"""
        return {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
            'categorical_columns': len(df.select_dtypes(include=['object']).columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024)
        }
    
    def _extract_null_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract features related to missing values"""
        total_cells = df.size
        null_cells = df.isnull().sum().sum()
        
        return {
            'null_count': int(null_cells),
            'null_ratio': float(null_cells / total_cells) if total_cells > 0 else 0.0,
            'columns_with_nulls': int((df.isnull().sum() > 0).sum()),
            'max_null_ratio_per_column': float(df.isnull().sum().max() / len(df)) if len(df) > 0 else 0.0
        }
    
    def _extract_duplicate_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract features related to duplicates"""
        duplicate_count = df.duplicated().sum()
        
        return {
            'duplicate_count': int(duplicate_count),
            'duplicate_ratio': float(duplicate_count / len(df)) if len(df) > 0 else 0.0,
            'unique_row_ratio': float(len(df.drop_duplicates()) / len(df)) if len(df) > 0 else 0.0
        }
    
    def _extract_numerical_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract features from numerical columns"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            return {
                'mean_of_means': 0.0,
                'mean_of_stds': 0.0,
                'outlier_ratio': 0.0
            }
        
        # Calculate outliers using IQR method
        outlier_count = 0
        total_numeric_cells = numeric_df.size
        
        for col in numeric_df.columns:
            Q1 = numeric_df[col].quantile(0.25)
            Q3 = numeric_df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = ((numeric_df[col] < (Q1 - 1.5 * IQR)) | 
                       (numeric_df[col] > (Q3 + 1.5 * IQR))).sum()
            outlier_count += outliers
        
        return {
            'mean_of_means': float(numeric_df.mean().mean()),
            'mean_of_stds': float(numeric_df.std().mean()),
            'mean_of_medians': float(numeric_df.median().mean()),
            'outlier_ratio': float(outlier_count / total_numeric_cells) if total_numeric_cells > 0 else 0.0,
            'skewness': float(numeric_df.skew().mean()),
            'kurtosis': float(numeric_df.kurtosis().mean())
        }
    
    def _extract_categorical_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract features from categorical columns"""
        categorical_df = df.select_dtypes(include=['object'])
        
        if categorical_df.empty:
            return {
                'mean_cardinality': 0.0,
                'high_cardinality_columns': 0
            }
        
        cardinalities = [categorical_df[col].nunique() for col in categorical_df.columns]
        
        # High cardinality: more than 50% unique values
        high_cardinality = sum(1 for col in categorical_df.columns 
                              if categorical_df[col].nunique() / len(df) > 0.5)
        
        return {
            'mean_cardinality': float(np.mean(cardinalities)) if cardinalities else 0.0,
            'max_cardinality': int(max(cardinalities)) if cardinalities else 0,
            'high_cardinality_columns': int(high_cardinality),
            'pattern_compliance_ratio': 1.0  # Placeholder - would need pattern definitions
        }
    
    def _extract_correlation_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract correlation-based features"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.shape[1] < 2:
            return {
                'mean_correlation': 0.0,
                'max_correlation': 0.0,
                'high_correlation_count': 0
            }
        
        # Calculate correlation matrix
        corr_matrix = numeric_df.corr().abs()
        
        # Get upper triangle (excluding diagonal)
        upper_triangle = corr_matrix.where(
            np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)
        )
        
        # Find high correlations (> 0.8)
        high_corr_count = (upper_triangle > 0.8).sum().sum()
        
        return {
            'mean_correlation': float(upper_triangle.mean().mean()),
            'max_correlation': float(upper_triangle.max().max()),
            'high_correlation_count': int(high_corr_count)
        }
    
    def _extract_distribution_features(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract distribution-related features"""
        numeric_df = df.select_dtypes(include=[np.number])
        
        if numeric_df.empty:
            return {
                'normality_score': 0.0
            }
        
        # Test normality using Shapiro-Wilk test (sample if too large)
        normality_scores = []
        
        for col in numeric_df.columns:
            col_data = numeric_df[col].dropna()
            
            if len(col_data) > 5000:
                col_data = col_data.sample(5000, random_state=42)
            
            if len(col_data) >= 3:
                try:
                    _, p_value = stats.shapiro(col_data)
                    normality_scores.append(p_value)
                except:
                    pass
        
        return {
            'normality_score': float(np.mean(normality_scores)) if normality_scores else 0.0,
            'columns_likely_normal': int(sum(1 for p in normality_scores if p > 0.05))
        }
    
    def extract_column_features(self, data: List[Dict[str, Any]], column_name: str) -> Dict[str, Any]:
        """
        Extract features for a specific column
        
        Args:
            data: Raw data
            column_name: Column to extract features from
            
        Returns:
            Dictionary of column-specific features
        """
        df = pd.DataFrame(data)
        
        if column_name not in df.columns:
            raise ValueError(f"Column {column_name} not found in data")
        
        col_data = df[column_name]
        
        features = {
            'column_name': column_name,
            'data_type': str(col_data.dtype),
            'null_count': int(col_data.isnull().sum()),
            'null_ratio': float(col_data.isnull().sum() / len(col_data)),
            'unique_count': int(col_data.nunique()),
            'unique_ratio': float(col_data.nunique() / len(col_data))
        }
        
        # Add numerical features if applicable
        if pd.api.types.is_numeric_dtype(col_data):
            features.update({
                'mean': float(col_data.mean()),
                'median': float(col_data.median()),
                'std': float(col_data.std()),
                'min': float(col_data.min()),
                'max': float(col_data.max()),
                'skewness': float(col_data.skew()),
                'kurtosis': float(col_data.kurtosis())
            })
        
        return features
