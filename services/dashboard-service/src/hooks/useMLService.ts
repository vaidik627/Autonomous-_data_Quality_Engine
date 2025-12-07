/**
 * Custom React Hooks for ML Service Integration
 */

import { useState, useEffect, useCallback } from 'react'
import { mlService } from '../api/mlService'
import type {
    HealthCheckResponse,
    AnomalyDetectionRequest,
    AnomalyDetectionResponse,
    DriftDetectionRequest,
    DriftDetectionResponse,
    HealthScoreRequest,
    HealthScoreResponse,
} from '../api/types'

/**
 * Hook for ML service health check
 */
export const useHealthCheck = (pollInterval?: number) => {
    const [data, setData] = useState<HealthCheckResponse | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)

    const fetchHealth = useCallback(async () => {
        try {
            setLoading(true)
            const response = await mlService.getHealth()
            setData(response)
            setError(null)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to fetch health status')
        } finally {
            setLoading(false)
        }
    }, [])

    useEffect(() => {
        fetchHealth()

        if (pollInterval) {
            const interval = setInterval(fetchHealth, pollInterval)
            return () => clearInterval(interval)
        }
    }, [fetchHealth, pollInterval])

    return { data, loading, error, refetch: fetchHealth }
}

/**
 * Hook for anomaly detection
 */
export const useAnomalyDetection = () => {
    const [data, setData] = useState<AnomalyDetectionResponse | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const detectAnomalies = useCallback(async (request: AnomalyDetectionRequest) => {
        try {
            setLoading(true)
            setError(null)
            const response = await mlService.detectAnomalies(request)
            setData(response)
            return response
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to detect anomalies'
            setError(errorMessage)
            throw err
        } finally {
            setLoading(false)
        }
    }, [])

    return { data, loading, error, detectAnomalies }
}

/**
 * Hook for drift detection
 */
export const useDriftDetection = () => {
    const [data, setData] = useState<DriftDetectionResponse | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const detectDrift = useCallback(async (request: DriftDetectionRequest) => {
        try {
            setLoading(true)
            setError(null)
            const response = await mlService.detectDrift(request)
            setData(response)
            return response
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to detect drift'
            setError(errorMessage)
            throw err
        } finally {
            setLoading(false)
        }
    }, [])

    return { data, loading, error, detectDrift }
}

/**
 * Hook for health score calculation
 */
export const useHealthScore = () => {
    const [data, setData] = useState<HealthScoreResponse | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const calculateScore = useCallback(async (request: HealthScoreRequest) => {
        try {
            setLoading(true)
            setError(null)
            const response = await mlService.calculateHealthScore(request)
            setData(response)
            return response
        } catch (err) {
            const errorMessage = err instanceof Error ? err.message : 'Failed to calculate health score'
            setError(errorMessage)
            throw err
        } finally {
            setLoading(false)
        }
    }, [])

    return { data, loading, error, calculateScore }
}

/**
 * Hook for real-time data with polling
 */
export const useRealTimeData = <T,>(
    fetchFn: () => Promise<T>,
    pollInterval: number = 30000 // 30 seconds default
) => {
    const [data, setData] = useState<T | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string | null>(null)
    const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

    const fetchData = useCallback(async () => {
        try {
            setLoading(true)
            const response = await fetchFn()
            setData(response)
            setLastUpdated(new Date())
            setError(null)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to fetch data')
        } finally {
            setLoading(false)
        }
    }, [fetchFn])

    useEffect(() => {
        fetchData()
        const interval = setInterval(fetchData, pollInterval)
        return () => clearInterval(interval)
    }, [fetchData, pollInterval])

    return { data, loading, error, lastUpdated, refetch: fetchData }
}
