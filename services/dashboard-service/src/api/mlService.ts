/**
 * ML Service API Endpoints
 */

import { mlClient, handleApiError } from './client'
import type {
    AnomalyDetectionRequest,
    AnomalyDetectionResponse,
    DriftDetectionRequest,
    DriftDetectionResponse,
    HealthScoreRequest,
    HealthScoreResponse,
    HealthCheckResponse,
    TrainModelRequest,
    TrainModelResponse,
} from './types'

/**
 * ML Service API
 */
export const mlService = {
    /**
     * Check ML service health
     */
    async getHealth(): Promise<HealthCheckResponse> {
        try {
            const response = await mlClient.get<HealthCheckResponse>('/health')
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },

    /**
     * Detect anomalies in dataset
     */
    async detectAnomalies(
        request: AnomalyDetectionRequest
    ): Promise<AnomalyDetectionResponse> {
        try {
            const response = await mlClient.post<AnomalyDetectionResponse>(
                '/detect/anomalies',
                request
            )
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },

    /**
     * Detect data drift
     */
    async detectDrift(
        request: DriftDetectionRequest
    ): Promise<DriftDetectionResponse> {
        try {
            const response = await mlClient.post<DriftDetectionResponse>(
                '/detect/drift',
                request
            )
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },

    /**
     * Calculate ML-based health score
     */
    async calculateHealthScore(
        request: HealthScoreRequest
    ): Promise<HealthScoreResponse> {
        try {
            const response = await mlClient.post<HealthScoreResponse>(
                '/calculate/health-score',
                request
            )
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },

    /**
     * Train ML model
     */
    async trainModel(
        modelName: string,
        request: TrainModelRequest
    ): Promise<TrainModelResponse> {
        try {
            const response = await mlClient.post<TrainModelResponse>(
                `/train/${modelName}`,
                request.training_data
            )
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },

    /**
     * Get Prometheus metrics
     */
    async getMetrics(): Promise<string> {
        try {
            const response = await mlClient.get<string>('/metrics')
            return response.data
        } catch (error) {
            throw new Error(handleApiError(error))
        }
    },
}

export default mlService
