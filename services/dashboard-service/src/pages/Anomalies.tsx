import { useState } from 'react'
import { useAnomalyDetection } from '../hooks/useMLService'
import LoadingSpinner from '../components/LoadingSpinner'
import notify from '../components/Notification'
import './Anomalies.css'

const Anomalies = () => {
    const { data: anomalyData, loading, error, detectAnomalies } = useAnomalyDetection()

    const [formData, setFormData] = useState({
        datasetId: '',
        detectionMethod: 'statistical' as 'isolation_forest' | 'statistical' | 'all',
        sensitivity: 0.1,
        csvData: '',
        columnNames: ''  // For multi-column selection
    })

    const [parsedData, setParsedData] = useState<any[]>([])
    const [availableColumns, setAvailableColumns] = useState<string[]>([])

    const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0]
        if (!file) return

        const reader = new FileReader()
        reader.onload = (event) => {
            const csv = event.target?.result as string
            setFormData({ ...formData, csvData: csv })

            // Parse CSV
            const lines = csv.split('\n').filter(line => line.trim())
            if (lines.length < 2) {
                notify.error('CSV file must have at least a header and one data row')
                return
            }

            const headers = lines[0].split(',').map(h => h.trim())
            const data = lines.slice(1).map(line => {
                const values = line.split(',')
                const obj: any = {}
                headers.forEach((header, index) => {
                    const value = values[index]?.trim()
                    // Try to parse as number
                    obj[header] = isNaN(Number(value)) ? value : Number(value)
                })
                return obj
            })

            setParsedData(data)

            // Extract numeric columns
            if (data.length > 0) {
                const numericCols = Object.keys(data[0]).filter(k => typeof data[0][k] === 'number')
                setAvailableColumns(numericCols)
            }

            notify.success(`Loaded ${data.length} rows from ${file.name}`)
        }

        reader.readAsText(file)
    }

    const handleDetect = async () => {
        if (!formData.datasetId) {
            notify.error('Please enter a dataset ID')
            return
        }

        if (parsedData.length === 0) {
            notify.error('Please upload a CSV file first')
            return
        }

        try {
            const toastId = notify.loading('Detecting anomalies...')

            await detectAnomalies({
                dataset_id: formData.datasetId,
                data: parsedData,
                detection_method: formData.detectionMethod,
                sensitivity: formData.sensitivity,
                column_name: formData.columnNames || undefined  // Send selected columns
            })

            notify.dismiss(toastId)
            notify.success('Anomaly detection completed!')
        } catch (err) {
            notify.error(error || 'Failed to detect anomalies')
        }
    }

    const getSampleCSV = () => {
        return `temperature,humidity,pressure
22.5,45,1013
23.1,47,1012
22.8,46,1013
95.0,48,1014
22.9,45,1012
23.2,5,1013
22.7,46,1013
23.0,47,950`
    }

    const downloadSample = () => {
        const blob = new Blob([getSampleCSV()], { type: 'text/csv' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = 'sample_multicolumn_data.csv'
        a.click()
        URL.revokeObjectURL(url)
    }

    return (
        <div className="anomalies-page animate-fade-in">
            <div className="page-header">
                <h1>Anomaly Detection</h1>
                <p>Upload your dataset and detect anomalies using machine learning</p>
            </div>

            <div className="anomalies-grid grid grid-cols-2">
                {/* Detection Form */}
                <div className="detection-form card">
                    <h3 className="card-title">Configure Detection</h3>

                    <div className="form-group">
                        <label>Dataset ID</label>
                        <input
                            type="text"
                            className="form-input"
                            placeholder="e.g., customer_data"
                            value={formData.datasetId}
                            onChange={(e) => setFormData({ ...formData, datasetId: e.target.value })}
                        />
                    </div>

                    <div className="form-group">
                        <label>Upload CSV File</label>
                        <div className="file-upload-area">
                            <input
                                type="file"
                                accept=".csv"
                                onChange={handleFileUpload}
                                className="file-input"
                                id="csv-upload"
                            />
                            <label htmlFor="csv-upload" className="file-upload-label">
                                <span className="upload-icon">📁</span>
                                <span>Click to upload CSV</span>
                                <span className="upload-hint">or drag and drop</span>
                            </label>
                        </div>
                        <button className="btn-secondary" onClick={downloadSample} style={{ marginTop: 'var(--spacing-sm)', width: '100%' }}>
                            Download Sample CSV (Multi-Column)
                        </button>
                    </div>

                    {parsedData.length > 0 && (
                        <div className="data-preview">
                            <strong>Loaded: {parsedData.length} rows</strong>
                            <div className="preview-table">
                                <pre>{JSON.stringify(parsedData.slice(0, 3), null, 2)}</pre>
                                {parsedData.length > 3 && <div className="preview-more">... and {parsedData.length - 3} more rows</div>}
                            </div>
                        </div>
                    )}

                    {availableColumns.length > 0 && (
                        <div className="form-group">
                            <label>Select Columns for Detection (optional)</label>
                            <input
                                type="text"
                                className="form-input"
                                placeholder="e.g., temperature,humidity or leave empty for all columns"
                                value={formData.columnNames}
                                onChange={(e) => setFormData({ ...formData, columnNames: e.target.value })}
                            />
                            <div style={{
                                fontSize: 'var(--font-size-xs)',
                                color: 'var(--color-text-tertiary)',
                                marginTop: 'var(--spacing-xs)',
                                padding: 'var(--spacing-xs)',
                                background: 'rgba(99, 102, 241, 0.1)',
                                borderRadius: 'var(--radius-sm)'
                            }}>
                                <strong>Available numeric columns:</strong> {availableColumns.join(', ')}
                            </div>
                        </div>
                    )}

                    <div className="form-group">
                        <label>Detection Method</label>
                        <select
                            className="form-select"
                            value={formData.detectionMethod}
                            onChange={(e) => setFormData({ ...formData, detectionMethod: e.target.value as any })}
                        >
                            <option value="statistical">Statistical (Ensemble: Z-score + IQR + Modified)</option>
                            <option value="isolation_forest">Isolation Forest (Best for multi-column)</option>
                            <option value="all">All Methods (Highest Accuracy)</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label>Sensitivity: {formData.sensitivity}</label>
                        <input
                            type="range"
                            min="0.01"
                            max="0.5"
                            step="0.01"
                            value={formData.sensitivity}
                            onChange={(e) => setFormData({ ...formData, sensitivity: parseFloat(e.target.value) })}
                            className="form-range"
                        />
                        <div className="range-labels">
                            <span>Low</span>
                            <span>High</span>
                        </div>
                    </div>

                    <button
                        className="btn-primary"
                        onClick={handleDetect}
                        disabled={loading || parsedData.length === 0}
                        style={{ width: '100%' }}
                    >
                        {loading ? 'Detecting...' : 'Detect Anomalies'}
                    </button>
                </div>

                {/* Results */}
                <div className="detection-results card">
                    <h3 className="card-title">Detection Results</h3>

                    {loading && <LoadingSpinner message="Analyzing data..." />}

                    {error && (
                        <div className="error-message">
                            <span className="error-icon">❌</span>
                            <div>
                                <strong>Error</strong>
                                <p>{error}</p>
                            </div>
                        </div>
                    )}

                    {anomalyData && !loading && (
                        <div className="results-content">
                            <div className="results-summary">
                                <div className="summary-stat">
                                    <div className="stat-label">Total Records</div>
                                    <div className="stat-value">{anomalyData.total_records}</div>
                                </div>
                                <div className="summary-stat">
                                    <div className="stat-label">Anomalies Found</div>
                                    <div className="stat-value anomaly-count">{anomalyData.anomaly_count}</div>
                                </div>
                                <div className="summary-stat">
                                    <div className="stat-label">Anomaly Rate</div>
                                    <div className="stat-value">{anomalyData.anomaly_percentage.toFixed(2)}%</div>
                                </div>
                            </div>

                            <div className="method-used">
                                <strong>Method:</strong> {anomalyData.method_used}
                            </div>

                            <div className="anomaly-indices">
                                <h4>Anomaly Indices</h4>
                                <div className="indices-list">
                                    {anomalyData.anomaly_indices.map((idx, i) => (
                                        <span key={i} className="index-badge">
                                            Row {idx} (Score: {anomalyData.anomaly_scores[i]?.toFixed(2) || 'N/A'})
                                        </span>
                                    ))}
                                </div>
                            </div>

                            {anomalyData.anomalous_rows && anomalyData.anomalous_rows.length > 0 && (
                                <div className="anomaly-data">
                                    <h4>Exact Anomalous Records</h4>
                                    <div className="anomaly-records">
                                        {anomalyData.anomalous_rows.map((row, idx) => (
                                            <div key={idx} className="anomaly-record">
                                                <div className="record-index">Row {anomalyData.anomaly_indices[idx]}</div>
                                                <pre>{JSON.stringify(row, null, 2)}</pre>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            <div className="timestamp">
                                Detected at: {new Date(anomalyData.timestamp).toLocaleString()}
                            </div>
                        </div>
                    )}

                    {!anomalyData && !loading && !error && (
                        <div className="empty-state">
                            <span className="empty-icon">🔍</span>
                            <p>Upload a dataset and click "Detect Anomalies" to see results</p>
                            <div style={{ marginTop: 'var(--spacing-md)', fontSize: 'var(--font-size-sm)', color: 'var(--color-text-tertiary)' }}>
                                <strong>Tips:</strong>
                                <ul style={{ textAlign: 'left', marginTop: 'var(--spacing-xs)' }}>
                                    <li>Use multi-column CSV for best results</li>
                                    <li>Select specific columns or detect across all</li>
                                    <li>Try different methods for comparison</li>
                                </ul>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}

export default Anomalies
