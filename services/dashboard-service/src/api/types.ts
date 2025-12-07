/**
 * TypeScript interfaces for ML Service API
 */

// Request Types
export interface AnomalyDetectionRequest {
    dataset_id: string
    data: Record<string, any>[]
    column_name?: string
    detection_method: 'isolation_forest' | 'statistical' | 'all'
    sensitivity?: number
}

export interface DriftDetectionRequest {
    dataset_id: string
    baseline_data: Record<string, any>[]
    current_data: Record<string, any>[]
    column_name: string
    drift_threshold?: number
}

export interface HealthScoreRequest {
    dataset_id: string
    data: Record<string, any>[]
    features?: Record<string, any>
}

export interface TrainModelRequest {
    model_name: 'isolation_forest' | 'autoencoder'
    training_data: Record<string, any>[]
}

// Response Types
export interface AnomalyDetectionResponse {
    dataset_id: string
    total_records: number
    anomaly_count: number
    anomaly_percentage: number
    anomaly_indices: number[]
    anomaly_scores: number[]
    method_used: string
    timestamp: string
}

export interface DriftDetectionResponse {
    dataset_id: string
    column_name: string
    drift_detected: boolean
    drift_score: number
    drift_type: string
    p_value: number
    recommendation: string
    timestamp: string
}

export interface HealthScoreResponse {
    dataset_id: string
    overall_score: number
    ml_confidence: number
    predicted_issues: string[]
    feature_importance: Record<string, number>
    timestamp: string
}

export interface HealthCheckResponse {
    status: string
    service: string
    version: string
    models_loaded: {
        isolation_forest: boolean
        autoencoder: boolean
        autoencoder_available: boolean
        statistical: boolean
        drift_detector: boolean
    }
    timestamp: string
}

export interface TrainModelResponse {
    status: string
    model: string
    training_samples: number
    timestamp: string
}

// Dashboard Data Types
export interface DashboardStats {
    totalDatasets: number
    activeValidations: number
    anomaliesDetected: number
    driftDetections: number
}

export interface HealthTrendData {
    time: string
    score: number
}

export interface QualityMetric {
    name: string
    value: number
    color: string
}

export interface AnomalyByDataset {
    dataset: string
    count: number
}

export interface RecentIssue {
    id: number
    dataset: string
    type: string
    severity: 'high' | 'medium' | 'low'
    time: string
}
