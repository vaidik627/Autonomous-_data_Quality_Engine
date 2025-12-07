"""
ML-based Health Score Calculator
Uses machine learning features to predict data health score
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class HealthScoreMLCalculator:
    """
    Calculate data health score using ML-derived features
    """
    
    def __init__(self):
        """Initialize ML Health Score Calculator"""
        self.weights = {
            'null_ratio': 0.20,
            'duplicate_ratio': 0.15,
            'outlier_ratio': 0.25,
            'pattern_compliance': 0.15,
            'distribution_stability': 0.15,
            'correlation_health': 0.10
        }
    
    def calculate(self, features: Dict[str, Any], data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculate ML-based health score
        
        Args:
            features: Extracted features from data
            data: Raw data for additional analysis
            
        Returns:
            Dictionary with health score and insights
        """
        try:
            logger.info("Calculating ML-based health score...")
            
            # Calculate individual component scores
            null_score = self._calculate_null_score(features)
            duplicate_score = self._calculate_duplicate_score(features)
            outlier_score = self._calculate_outlier_score(features)
            pattern_score = self._calculate_pattern_score(features)
            distribution_score = self._calculate_distribution_score(features)
            correlation_score = self._calculate_correlation_score(features)
            
            # Weighted overall score
            overall_score = (
                null_score * self.weights['null_ratio'] +
                duplicate_score * self.weights['duplicate_ratio'] +
                outlier_score * self.weights['outlier_ratio'] +
                pattern_score * self.weights['pattern_compliance'] +
                distribution_score * self.weights['distribution_stability'] +
                correlation_score * self.weights['correlation_health']
            )
            
            # Calculate confidence based on data size and completeness
            confidence = self._calculate_confidence(features, len(data))
            
            # Predict potential issues
            predicted_issues = self._predict_issues(
                null_score, duplicate_score, outlier_score,
                pattern_score, distribution_score, correlation_score
            )
            
            # Feature importance
            feature_importance = {
                'null_ratio': null_score * self.weights['null_ratio'],
                'duplicate_ratio': duplicate_score * self.weights['duplicate_ratio'],
                'outlier_ratio': outlier_score * self.weights['outlier_ratio'],
                'pattern_compliance': pattern_score * self.weights['pattern_compliance'],
                'distribution_stability': distribution_score * self.weights['distribution_stability'],
                'correlation_health': correlation_score * self.weights['correlation_health']
            }
            
            logger.info(f"Overall health score: {overall_score:.2f}, Confidence: {confidence:.2f}")
            
            return {
                'overall_score': round(overall_score, 2),
                'confidence': round(confidence, 2),
                'component_scores': {
                    'null_score': round(null_score, 2),
                    'duplicate_score': round(duplicate_score, 2),
                    'outlier_score': round(outlier_score, 2),
                    'pattern_score': round(pattern_score, 2),
                    'distribution_score': round(distribution_score, 2),
                    'correlation_score': round(correlation_score, 2)
                },
                'predicted_issues': predicted_issues,
                'feature_importance': feature_importance
            }
            
        except Exception as e:
            logger.error(f"Error calculating health score: {str(e)}")
            raise
    
    def _calculate_null_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on null values"""
        null_ratio = features.get('null_ratio', 0.0)
        return max(0, 100 * (1 - null_ratio))
    
    def _calculate_duplicate_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on duplicates"""
        duplicate_ratio = features.get('duplicate_ratio', 0.0)
        return max(0, 100 * (1 - duplicate_ratio))
    
    def _calculate_outlier_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on outliers"""
        outlier_ratio = features.get('outlier_ratio', 0.0)
        # Outliers up to 5% are acceptable
        if outlier_ratio <= 0.05:
            return 100
        else:
            return max(0, 100 * (1 - (outlier_ratio - 0.05) / 0.95))
    
    def _calculate_pattern_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on pattern compliance"""
        pattern_compliance = features.get('pattern_compliance_ratio', 1.0)
        return pattern_compliance * 100
    
    def _calculate_distribution_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on distribution stability"""
        skewness = abs(features.get('skewness', 0.0))
        kurtosis = abs(features.get('kurtosis', 0.0))
        
        # Penalize extreme skewness and kurtosis
        skew_penalty = min(skewness / 2.0, 1.0) * 20  # Max 20 point penalty
        kurt_penalty = min(kurtosis / 5.0, 1.0) * 20  # Max 20 point penalty
        
        return max(0, 100 - skew_penalty - kurt_penalty)
    
    def _calculate_correlation_score(self, features: Dict[str, Any]) -> float:
        """Calculate score based on feature correlations"""
        # Check for multicollinearity or unexpected correlations
        high_correlation_count = features.get('high_correlation_count', 0)
        
        if high_correlation_count == 0:
            return 100
        else:
            return max(0, 100 - high_correlation_count * 10)
    
    def _calculate_confidence(self, features: Dict[str, Any], data_size: int) -> float:
        """
        Calculate confidence in the health score
        Based on data size and completeness
        """
        # Size factor (more data = higher confidence)
        if data_size < 100:
            size_factor = 0.5
        elif data_size < 1000:
            size_factor = 0.7
        elif data_size < 10000:
            size_factor = 0.85
        else:
            size_factor = 0.95
        
        # Completeness factor
        null_ratio = features.get('null_ratio', 0.0)
        completeness_factor = 1 - null_ratio
        
        # Combined confidence
        confidence = (size_factor * 0.6 + completeness_factor * 0.4) * 100
        
        return min(confidence, 99.0)  # Cap at 99%
    
    def _predict_issues(self, null_score, duplicate_score, outlier_score,
                       pattern_score, distribution_score, correlation_score) -> List[str]:
        """
        Predict potential data quality issues based on scores
        """
        issues = []
        
        if null_score < 80:
            issues.append("High null value ratio - consider data collection improvements")
        
        if duplicate_score < 85:
            issues.append("Duplicate records detected - implement deduplication")
        
        if outlier_score < 75:
            issues.append("Excessive outliers - validate data sources")
        
        if pattern_score < 80:
            issues.append("Pattern compliance issues - standardize data formats")
        
        if distribution_score < 70:
            issues.append("Distribution anomalies - investigate data generation process")
        
        if correlation_score < 80:
            issues.append("Unexpected correlations - review feature engineering")
        
        if not issues:
            issues.append("No significant issues detected - data quality is good")
        
        return issues
