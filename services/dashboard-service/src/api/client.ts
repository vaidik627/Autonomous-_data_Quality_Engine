/**
 * Axios HTTP Client Configuration
 */

import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios'

// API Base URLs
const ML_SERVICE_URL = import.meta.env.VITE_ML_SERVICE_URL || 'http://localhost:8081'
const VALIDATION_SERVICE_URL = import.meta.env.VITE_VALIDATION_SERVICE_URL || 'http://localhost:8080'

// Create Axios instance for ML Service
export const mlClient: AxiosInstance = axios.create({
    baseURL: ML_SERVICE_URL,
    timeout: 30000, // 30 seconds
    headers: {
        'Content-Type': 'application/json',
    },
})

// Create Axios instance for Validation Service
export const validationClient: AxiosInstance = axios.create({
    baseURL: VALIDATION_SERVICE_URL,
    timeout: 30000,
    headers: {
        'Content-Type': 'application/json',
    },
})

// Request interceptor
const requestInterceptor = (config: InternalAxiosRequestConfig) => {
    // Add timestamp to requests
    config.headers['X-Request-Time'] = new Date().toISOString()

    // Add auth token if available (future enhancement)
    const token = localStorage.getItem('auth_token')
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
    }

    console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`)
    return config
}

// Response interceptor
const responseInterceptor = (response: any) => {
    console.log(`[API Response] ${response.status} ${response.config.url}`)
    return response
}

// Error interceptor
const errorInterceptor = (error: AxiosError) => {
    if (error.response) {
        // Server responded with error
        console.error(`[API Error] ${error.response.status} ${error.config?.url}`, error.response.data)
    } else if (error.request) {
        // Request made but no response
        console.error('[API Error] No response received', error.request)
    } else {
        // Error in request setup
        console.error('[API Error]', error.message)
    }

    return Promise.reject(error)
}

// Apply interceptors to ML client
mlClient.interceptors.request.use(requestInterceptor, errorInterceptor)
mlClient.interceptors.response.use(responseInterceptor, errorInterceptor)

// Apply interceptors to Validation client
validationClient.interceptors.request.use(requestInterceptor, errorInterceptor)
validationClient.interceptors.response.use(responseInterceptor, errorInterceptor)

// Helper function to handle API errors
export const handleApiError = (error: any): string => {
    if (error.response) {
        return error.response.data?.detail || error.response.data?.message || 'Server error occurred'
    } else if (error.request) {
        return 'No response from server. Please check if the service is running.'
    } else {
        return error.message || 'An unexpected error occurred'
    }
}

export default mlClient
