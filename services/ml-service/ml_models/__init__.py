"""
Initialize ML models package
"""

from .isolation_forest_detector import IsolationForestDetector
from .statistical_detector import StatisticalDetector
from .drift_detector import DriftDetector

# Autoencoder is optional (requires TensorFlow)
__all__ = [
    'IsolationForestDetector',
    'StatisticalDetector',
    'DriftDetector'
]
