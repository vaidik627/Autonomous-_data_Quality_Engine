"""
Drift Detector
Detects statistical drift between baseline and current data distributions
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class DriftDetector:
    """
    Detects data drift using statistical tests:
    - Kolmogorov-Smirnov test (distribution change)
    - T-test (mean shift)
    - F-test (variance change)
    - Chi-square test (categorical drift)
    """
    
    def __init__(self):
        """Initialize Drift detector"""
        pass
    
    def detect_drift(self,
                     baseline_data: List[Dict[str, Any]],
                     current_data: List[Dict[str, Any]],
                     column_name: str,
                     threshold: float = 0.05) -> Dict[str, Any]:
        """
        Detect drift between baseline and current data
        
        Args:
            baseline_data: Historical/baseline data
            current_data: Current/new data
            column_name: Column to check for drift
            threshold: P-value threshold for significance
            
        Returns:
            Dictionary with drift detection results
        """
        try:
            logger.info(f"Detecting drift for column: {column_name}")
            
            # Convert to DataFrames
            baseline_df = pd.DataFrame(baseline_data)
            current_df = pd.DataFrame(current_data)
            
            if column_name not in baseline_df.columns:
                raise ValueError(f"Column {column_name} not found in baseline data")
            if column_name not in current_df.columns:
                raise ValueError(f"Column {column_name} not found in current data")
            
            baseline_col = baseline_df[column_name].dropna()
            current_col = current_df[column_name].dropna()
            
            # Determine if numeric or categorical
            if pd.api.types.is_numeric_dtype(baseline_col):
                result = self._detect_numerical_drift(
                    baseline_col, current_col, threshold
                )
            else:
                result = self._detect_categorical_drift(
                    baseline_col, current_col, threshold
                )
            
            # Add recommendation
            result['recommendation'] = self._generate_recommendation(result)
            
            logger.info(f"Drift detected: {result['drift_detected']}, "
                       f"Score: {result['drift_score']:.4f}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error detecting drift: {str(e)}")
            raise
    
    def _detect_numerical_drift(self,
                                baseline: pd.Series,
                                current: pd.Series,
                                threshold: float) -> Dict[str, Any]:
        """
        Detect drift in numerical data
        
        Uses multiple tests:
        1. KS test for distribution change
        2. T-test for mean shift
        3. Levene test for variance change
        """
        # Kolmogorov-Smirnov test (distribution)
        ks_statistic, ks_pvalue = stats.ks_2samp(baseline, current)
        
        # T-test (mean shift)
        t_statistic, t_pvalue = stats.ttest_ind(baseline, current)
        
        # Levene test (variance change)
        levene_statistic, levene_pvalue = stats.levene(baseline, current)
        
        # Determine drift type
        drift_detected = False
        drift_type = "no_drift"
        drift_score = 0.0
        p_value = 1.0
        
        if ks_pvalue < threshold:
            drift_detected = True
            drift_type = "distribution_change"
            drift_score = ks_statistic
            p_value = ks_pvalue
        elif t_pvalue < threshold:
            drift_detected = True
            drift_type = "mean_shift"
            drift_score = abs(t_statistic)
            p_value = t_pvalue
        elif levene_pvalue < threshold:
            drift_detected = True
            drift_type = "variance_change"
            drift_score = levene_statistic
            p_value = levene_pvalue
        
        # Calculate additional statistics
        baseline_mean = float(baseline.mean())
        current_mean = float(current.mean())
        mean_change_pct = ((current_mean - baseline_mean) / baseline_mean * 100 
                          if baseline_mean != 0 else 0)
        
        baseline_std = float(baseline.std())
        current_std = float(current.std())
        std_change_pct = ((current_std - baseline_std) / baseline_std * 100 
                         if baseline_std != 0 else 0)
        
        return {
            'drift_detected': drift_detected,
            'drift_type': drift_type,
            'drift_score': float(drift_score),
            'p_value': float(p_value),
            'ks_statistic': float(ks_statistic),
            'ks_pvalue': float(ks_pvalue),
            't_statistic': float(t_statistic),
            't_pvalue': float(t_pvalue),
            'levene_statistic': float(levene_statistic),
            'levene_pvalue': float(levene_pvalue),
            'baseline_mean': baseline_mean,
            'current_mean': current_mean,
            'mean_change_pct': float(mean_change_pct),
            'baseline_std': baseline_std,
            'current_std': current_std,
            'std_change_pct': float(std_change_pct)
        }
    
    def _detect_categorical_drift(self,
                                   baseline: pd.Series,
                                   current: pd.Series,
                                   threshold: float) -> Dict[str, Any]:
        """
        Detect drift in categorical data
        
        Uses Chi-square test for distribution change
        """
        # Get value counts
        baseline_counts = baseline.value_counts()
        current_counts = current.value_counts()
        
        # Align categories
        all_categories = set(baseline_counts.index) | set(current_counts.index)
        baseline_freq = [baseline_counts.get(cat, 0) for cat in all_categories]
        current_freq = [current_counts.get(cat, 0) for cat in all_categories]
        
        # Chi-square test
        chi2_statistic, chi2_pvalue = stats.chisquare(
            f_obs=current_freq,
            f_exp=baseline_freq
        )
        
        drift_detected = chi2_pvalue < threshold
        
        # Calculate distribution changes
        baseline_dist = baseline.value_counts(normalize=True).to_dict()
        current_dist = current.value_counts(normalize=True).to_dict()
        
        return {
            'drift_detected': drift_detected,
            'drift_type': 'distribution_change' if drift_detected else 'no_drift',
            'drift_score': float(chi2_statistic),
            'p_value': float(chi2_pvalue),
            'chi2_statistic': float(chi2_statistic),
            'chi2_pvalue': float(chi2_pvalue),
            'baseline_distribution': baseline_dist,
            'current_distribution': current_dist,
            'new_categories': list(set(current_counts.index) - set(baseline_counts.index)),
            'missing_categories': list(set(baseline_counts.index) - set(current_counts.index))
        }
    
    def _generate_recommendation(self, drift_result: Dict[str, Any]) -> str:
        """
        Generate actionable recommendation based on drift detection
        """
        if not drift_result['drift_detected']:
            return "No significant drift detected. Data distribution is stable."
        
        drift_type = drift_result['drift_type']
        
        if drift_type == "mean_shift":
            return ("Mean shift detected. Consider retraining models or "
                   "investigating data source changes.")
        elif drift_type == "variance_change":
            return ("Variance change detected. Review data collection process "
                   "for consistency issues.")
        elif drift_type == "distribution_change":
            return ("Distribution change detected. Validate data pipeline and "
                   "consider model retraining.")
        else:
            return "Drift detected. Investigate data quality and pipeline changes."
