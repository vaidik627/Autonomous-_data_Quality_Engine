"""
ML Anomaly Detection Service
Main FastAPI application for machine learning-based data quality detection
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import uvicorn
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ML Anomaly Detection Service",
    description="Machine learning-based data quality anomaly detection",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import ML modules
from ml_models.isolation_forest_detector import IsolationForestDetector
from ml_models.statistical_detector import StatisticalDetector
from ml_models.drift_detector import DriftDetector
from services.health_score_ml import HealthScoreMLCalculator
from services.feature_engineer import FeatureEngineer

# Try to import autoencoder (requires TensorFlow)
try:
    from ml_models.autoencoder_detector import AutoencoderDetector
    autoencoder_available = True
except ImportError:
    autoencoder_available = False
    logger.warning("TensorFlow not installed - Autoencoder detector disabled")

# Initialize ML models
isolation_forest = IsolationForestDetector()
autoencoder = AutoencoderDetector() if autoencoder_available else None
statistical_detector = StatisticalDetector()
drift_detector = DriftDetector()
health_score_calculator = HealthScoreMLCalculator()
feature_engineer = FeatureEngineer()

# Request/Response Models
class AnomalyDetectionRequest(BaseModel):
    dataset_id: str
    data: List[Dict[str, Any]]
    column_name: Optional[str] = None
    detection_method: str = "isolation_forest"  # isolation_forest, autoencoder, statistical, all
    sensitivity: float = 0.1  # 0.0 to 1.0

class AnomalyDetectionResponse(BaseModel):
    dataset_id: str
    total_records: int
    anomaly_count: int
    anomaly_percentage: float
    anomaly_indices: List[int]
    anomaly_scores: List[float]
    anomalous_rows: List[Dict[str, Any]] = []  # Exact anomalous rows
    method_used: str
    timestamp: str

class DriftDetectionRequest(BaseModel):
    dataset_id: str
    baseline_data: List[Dict[str, Any]]
    current_data: List[Dict[str, Any]]
    column_name: str
    drift_threshold: float = 0.05

class DriftDetectionResponse(BaseModel):
    dataset_id: str
    column_name: str
    drift_detected: bool
    drift_score: float
    drift_type: str  # mean_shift, variance_change, distribution_change
    p_value: float
    recommendation: str
    timestamp: str

class HealthScoreRequest(BaseModel):
    dataset_id: str
    data: List[Dict[str, Any]]
    features: Optional[Dict[str, Any]] = None

class HealthScoreResponse(BaseModel):
    dataset_id: str
    overall_score: float
    ml_confidence: float
    predicted_issues: List[str]
    feature_importance: Dict[str, float]
    timestamp: str

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "ml-anomaly-detection",
        "version": "1.0.0",
        "models_loaded": {
            "isolation_forest": isolation_forest.is_trained,
            "autoencoder": autoencoder.is_trained if autoencoder else False,
            "autoencoder_available": autoencoder_available,
            "statistical": True,
            "drift_detector": True
        },
        "timestamp": datetime.now().isoformat()
    }

# Anomaly detection endpoint
@app.post("/detect/anomalies", response_model=AnomalyDetectionResponse)
async def detect_anomalies(request: AnomalyDetectionRequest):
    """
    Detect anomalies in dataset using ML models
    """
    try:
        logger.info(f"Anomaly detection request for dataset: {request.dataset_id}")
        
        if request.detection_method == "isolation_forest":
            result = isolation_forest.detect(
                request.data, 
                request.column_name,
                contamination=request.sensitivity
            )
        elif request.detection_method == "autoencoder":
            if not autoencoder_available:
                raise HTTPException(status_code=400, detail="Autoencoder not available - TensorFlow not installed")
            result = autoencoder.detect(
                request.data,
                request.column_name,
                threshold=request.sensitivity
            )
        elif request.detection_method == "statistical":
            result = statistical_detector.detect(
                request.data,
                request.column_name,
                z_threshold=3.0
            )
        elif request.detection_method == "all":
            # Ensemble: combine all methods
            results = []
            results.append(isolation_forest.detect(request.data, request.column_name))
            if autoencoder_available:
                results.append(autoencoder.detect(request.data, request.column_name))
            results.append(statistical_detector.detect(request.data, request.column_name))
            
            # Combine results (voting)
            result = _ensemble_anomalies(results)
        else:
            raise HTTPException(status_code=400, detail="Invalid detection method")
        
        return AnomalyDetectionResponse(
            dataset_id=request.dataset_id,
            total_records=len(request.data),
            anomaly_count=result['anomaly_count'],
            anomaly_percentage=result['anomaly_percentage'],
            anomaly_indices=result['anomaly_indices'],
            anomaly_scores=result['anomaly_scores'],
            anomalous_rows=[request.data[idx] for idx in result['anomaly_indices']],
            method_used=request.detection_method,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error in anomaly detection: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Drift detection endpoint
@app.post("/detect/drift", response_model=DriftDetectionResponse)
async def detect_drift(request: DriftDetectionRequest):
    """
    Detect statistical drift between baseline and current data
    """
    try:
        logger.info(f"Drift detection request for dataset: {request.dataset_id}, column: {request.column_name}")
        
        result = drift_detector.detect_drift(
            request.baseline_data,
            request.current_data,
            request.column_name,
            threshold=request.drift_threshold
        )
        
        return DriftDetectionResponse(
            dataset_id=request.dataset_id,
            column_name=request.column_name,
            drift_detected=result['drift_detected'],
            drift_score=result['drift_score'],
            drift_type=result['drift_type'],
            p_value=result['p_value'],
            recommendation=result['recommendation'],
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error in drift detection: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ML-based health score endpoint
@app.post("/calculate/health-score", response_model=HealthScoreResponse)
async def calculate_health_score(request: HealthScoreRequest):
    """
    Calculate ML-based data health score
    """
    try:
        logger.info(f"Health score calculation for dataset: {request.dataset_id}")
        
        # Extract features if not provided
        if request.features is None:
            features = feature_engineer.extract_features(request.data)
        else:
            features = request.features
        
        # Calculate ML-based health score
        result = health_score_calculator.calculate(features, request.data)
        
        return HealthScoreResponse(
            dataset_id=request.dataset_id,
            overall_score=result['overall_score'],
            ml_confidence=result['confidence'],
            predicted_issues=result['predicted_issues'],
            feature_importance=result['feature_importance'],
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error in health score calculation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Train model endpoint
@app.post("/train/{model_name}")
async def train_model(model_name: str, training_data: List[Dict[str, Any]]):
    """
    Train or retrain ML models
    """
    try:
        logger.info(f"Training model: {model_name}")
        
        if model_name == "isolation_forest":
            isolation_forest.train(training_data)
        elif model_name == "autoencoder":
            if not autoencoder_available:
                raise HTTPException(status_code=400, detail="Autoencoder not available - TensorFlow not installed")
            autoencoder.train(training_data)
        else:
            raise HTTPException(status_code=400, detail="Invalid model name")
        
        return {
            "status": "success",
            "model": model_name,
            "training_samples": len(training_data),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error training model: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Metrics endpoint (Prometheus format)
@app.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint
    """
    metrics_text = f"""
# HELP ml_anomaly_detections_total Total number of anomaly detections
# TYPE ml_anomaly_detections_total counter
ml_anomaly_detections_total 0

# HELP ml_drift_detections_total Total number of drift detections
# TYPE ml_drift_detections_total counter
ml_drift_detections_total 0

# HELP ml_model_inference_duration_seconds Time spent on model inference
# TYPE ml_model_inference_duration_seconds histogram
ml_model_inference_duration_seconds_bucket{{le="0.1"}} 0
ml_model_inference_duration_seconds_bucket{{le="0.5"}} 0
ml_model_inference_duration_seconds_bucket{{le="1.0"}} 0
ml_model_inference_duration_seconds_bucket{{le="+Inf"}} 0
ml_model_inference_duration_seconds_sum 0
ml_model_inference_duration_seconds_count 0
"""
    return metrics_text

def _ensemble_anomalies(results: List[Dict]) -> Dict:
    """
    Combine multiple anomaly detection results using voting
    """
    # Simple majority voting
    all_indices = set()
    for result in results:
        all_indices.update(result['anomaly_indices'])
    
    # Count votes for each index
    vote_counts = {}
    for idx in all_indices:
        vote_counts[idx] = sum(1 for r in results if idx in r['anomaly_indices'])
    
    # Keep indices with at least 2 votes
    final_indices = [idx for idx, count in vote_counts.items() if count >= 2]
    
    return {
        'anomaly_count': len(final_indices),
        'anomaly_percentage': len(final_indices) / len(results[0]['anomaly_indices']) * 100 if results else 0,
        'anomaly_indices': sorted(final_indices),
        'anomaly_scores': [1.0] * len(final_indices)  # Simplified
    }

if __name__ == "__main__":
    logger.info("Starting ML Anomaly Detection Service...")
    uvicorn.run(app, host="0.0.0.0", port=8081)
