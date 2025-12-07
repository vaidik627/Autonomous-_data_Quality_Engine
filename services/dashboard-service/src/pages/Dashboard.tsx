import { useState, useEffect } from 'react'
import { AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { useHealthCheck } from '../hooks/useMLService'
import LoadingSpinner from '../components/LoadingSpinner'
import notify from '../components/Notification'
import './Dashboard.css'

const Dashboard = () => {
    // Use ML service health check with 30s polling
    const { data: healthData, loading: healthLoading, error: healthError } = useHealthCheck(30000)

    const [stats] = useState({
        totalDatasets: 0,
        activeValidations: 0,
        anomaliesDetected: 0,
        driftDetections: 0
    })

    // Mock data for charts (will be replaced with real data)
    const healthTrendData = [
        { time: '00:00', score: 92 },
        { time: '04:00', score: 89 },
        { time: '08:00', score: 91 },
        { time: '12:00', score: 88 },
        { time: '16:00', score: 87 },
        { time: '20:00', score: 90 },
        { time: '24:00', score: 88 }
    ]

    const qualityMetrics = [
        { name: 'Completeness', value: 92, color: '#10b981' },
        { name: 'Consistency', value: 88, color: '#3b82f6' },
        { name: 'Accuracy', value: 85, color: '#f59e0b' },
        { name: 'Timeliness', value: 95, color: '#8b5cf6' },
        { name: 'Uniqueness', value: 90, color: '#ec4899' },
        { name: 'Validity', value: 87, color: '#6366f1' }
    ]

    const anomalyData = [
        { dataset: 'Users', count: 5 },
        { dataset: 'Orders', count: 3 },
        { dataset: 'Products', count: 2 },
        { dataset: 'Transactions', count: 2 }
    ]

    const recentIssues = [
        { id: 1, dataset: 'customer_data', type: 'Null Values', severity: 'high', time: '5 min ago' },
        { id: 2, dataset: 'sales_records', type: 'Duplicates', severity: 'medium', time: '12 min ago' },
        { id: 3, dataset: 'inventory', type: 'Outliers', severity: 'low', time: '25 min ago' },
        { id: 4, dataset: 'user_events', type: 'Schema Drift', severity: 'high', time: '1 hour ago' }
    ]

    // Show notification when ML service status changes
    useEffect(() => {
        if (healthError) {
            notify.error('ML Service is offline. Some features may be unavailable.')
        } else if (healthData && healthData.status === 'healthy') {
            // Service is healthy - no notification needed on every poll
        }
    }, [healthError, healthData])

    const getScoreColor = (score: number) => {
        if (score >= 90) return 'var(--color-success)'
        if (score >= 70) return 'var(--color-warning)'
        return 'var(--color-error)'
    }

    const getSeverityBadge = (severity: string) => {
        const classes = {
            high: 'badge-error',
            medium: 'badge-warning',
            low: 'badge-info'
        }
        return classes[severity as keyof typeof classes] || 'badge-info'
    }

    // Calculate health score (using mock data for now, will integrate ML service)
    const healthScore = 87.5

    if (healthLoading && !healthData) {
        return (
            <div className="dashboard">
                <LoadingSpinner size="large" message="Connecting to ML service..." />
            </div>
        )
    }

    return (
        <div className="dashboard animate-fade-in">
            {/* Service Status Banner */}
            {healthData && (
                <div className="service-status-banner" style={{
                    background: healthData.status === 'healthy' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(239, 68, 68, 0.1)',
                    border: `1px solid ${healthData.status === 'healthy' ? 'var(--color-success)' : 'var(--color-error)'}`,
                    padding: 'var(--spacing-md)',
                    borderRadius: 'var(--radius-md)',
                    marginBottom: 'var(--spacing-lg)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 'var(--spacing-md)'
                }}>
                    <span style={{ fontSize: '1.5rem' }}>{healthData.status === 'healthy' ? '✅' : '❌'}</span>
                    <div>
                        <strong>ML Service Status: {healthData.status}</strong>
                        <div style={{ fontSize: 'var(--font-size-sm)', color: 'var(--color-text-tertiary)' }}>
                            Isolation Forest: {healthData.models_loaded.isolation_forest ? '✓' : '✗'} |
                            Statistical: {healthData.models_loaded.statistical ? '✓' : '✗'} |
                            Drift Detector: {healthData.models_loaded.drift_detector ? '✓' : '✗'}
                            {!healthData.models_loaded.autoencoder_available && ' | Autoencoder: Not Available (TensorFlow not installed)'}
                        </div>
                    </div>
                </div>
            )}

            {/* Header Stats */}
            <div className="stats-grid grid grid-cols-4">
                <div className="stat-card card">
                    <div className="stat-icon" style={{ background: 'rgba(99, 102, 241, 0.2)' }}>
                        📊
                    </div>
                    <div className="stat-content">
                        <div className="stat-label">Total Datasets</div>
                        <div className="stat-value">{stats.totalDatasets}</div>
                        <div className="stat-change positive">+2 this week</div>
                    </div>
                </div>

                <div className="stat-card card">
                    <div className="stat-icon" style={{ background: 'rgba(16, 185, 129, 0.2)' }}>
                        ✓
                    </div>
                    <div className="stat-content">
                        <div className="stat-label">Active Validations</div>
                        <div className="stat-value">{stats.activeValidations}</div>
                        <div className="stat-change positive">+12 today</div>
                    </div>
                </div>

                <div className="stat-card card">
                    <div className="stat-icon" style={{ background: 'rgba(245, 158, 11, 0.2)' }}>
                        ⚠️
                    </div>
                    <div className="stat-content">
                        <div className="stat-label">Anomalies Detected</div>
                        <div className="stat-value">{stats.anomaliesDetected}</div>
                        <div className="stat-change negative">+3 today</div>
                    </div>
                </div>

                <div className="stat-card card">
                    <div className="stat-icon" style={{ background: 'rgba(239, 68, 68, 0.2)' }}>
                        🔄
                    </div>
                    <div className="stat-content">
                        <div className="stat-label">Drift Detections</div>
                        <div className="stat-value">{stats.driftDetections}</div>
                        <div className="stat-change">Last 24h</div>
                    </div>
                </div>
            </div>

            {/* Main Content Grid */}
            <div className="dashboard-grid grid grid-cols-3">
                {/* Health Score Card */}
                <div className="health-score-card glass-card">
                    <h3 className="card-title">Overall Health Score</h3>
                    <div className="health-score-display">
                        <div className="score-circle" style={{
                            background: `conic-gradient(${getScoreColor(healthScore)} ${healthScore * 3.6}deg, var(--color-bg-tertiary) 0deg)`
                        }}>
                            <div className="score-inner">
                                <div className="score-value">{healthScore}</div>
                                <div className="score-label">/ 100</div>
                            </div>
                        </div>
                    </div>
                    <div className="score-status">
                        <span className={`badge ${healthScore >= 90 ? 'badge-success' : healthScore >= 70 ? 'badge-warning' : 'badge-error'}`}>
                            {healthScore >= 90 ? 'Excellent' : healthScore >= 70 ? 'Good' : 'Needs Attention'}
                        </span>
                    </div>
                    {healthData && (
                        <div style={{ marginTop: 'var(--spacing-md)', fontSize: 'var(--font-size-xs)', color: 'var(--color-text-tertiary)', textAlign: 'center' }}>
                            Last updated: {new Date(healthData.timestamp).toLocaleTimeString()}
                        </div>
                    )}
                </div>

                {/* Health Trend Chart */}
                <div className="chart-card card" style={{ gridColumn: 'span 2' }}>
                    <h3 className="card-title">Health Score Trend (24h)</h3>
                    <ResponsiveContainer width="100%" height={200}>
                        <AreaChart data={healthTrendData}>
                            <defs>
                                <linearGradient id="colorScore" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                            <XAxis dataKey="time" stroke="var(--color-text-tertiary)" />
                            <YAxis stroke="var(--color-text-tertiary)" domain={[0, 100]} />
                            <Tooltip
                                contentStyle={{
                                    background: 'var(--color-bg-tertiary)',
                                    border: '1px solid var(--color-border)',
                                    borderRadius: 'var(--radius-md)'
                                }}
                            />
                            <Area type="monotone" dataKey="score" stroke="#6366f1" fillOpacity={1} fill="url(#colorScore)" />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>

                {/* Quality Metrics */}
                <div className="chart-card card" style={{ gridColumn: 'span 2' }}>
                    <h3 className="card-title">Quality Dimensions</h3>
                    <ResponsiveContainer width="100%" height={250}>
                        <BarChart data={qualityMetrics} layout="vertical">
                            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                            <XAxis type="number" domain={[0, 100]} stroke="var(--color-text-tertiary)" />
                            <YAxis dataKey="name" type="category" stroke="var(--color-text-tertiary)" width={100} />
                            <Tooltip
                                contentStyle={{
                                    background: 'var(--color-bg-tertiary)',
                                    border: '1px solid var(--color-border)',
                                    borderRadius: 'var(--radius-md)'
                                }}
                            />
                            <Bar dataKey="value" radius={[0, 8, 8, 0]}>
                                {qualityMetrics.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.color} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>

                {/* Anomalies by Dataset */}
                <div className="chart-card card">
                    <h3 className="card-title">Anomalies by Dataset</h3>
                    <ResponsiveContainer width="100%" height={250}>
                        <PieChart>
                            <Pie
                                data={anomalyData}
                                cx="50%"
                                cy="50%"
                                innerRadius={60}
                                outerRadius={90}
                                paddingAngle={5}
                                dataKey="count"
                                label
                            >
                                {anomalyData.map((_entry, index) => (
                                    <Cell key={`cell-${index}`} fill={['#6366f1', '#8b5cf6', '#ec4899', '#f59e0b'][index % 4]} />
                                ))}
                            </Pie>
                            <Tooltip />
                        </PieChart>
                    </ResponsiveContainer>
                </div>

                {/* Recent Issues */}
                <div className="issues-card card" style={{ gridColumn: 'span 3' }}>
                    <h3 className="card-title">Recent Issues</h3>
                    <div className="issues-list">
                        {recentIssues.map(issue => (
                            <div key={issue.id} className="issue-item">
                                <div className="issue-info">
                                    <div className="issue-dataset">{issue.dataset}</div>
                                    <div className="issue-type">{issue.type}</div>
                                </div>
                                <div className="issue-meta">
                                    <span className={`badge ${getSeverityBadge(issue.severity)}`}>
                                        {issue.severity}
                                    </span>
                                    <span className="issue-time">{issue.time}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    )
}

export default Dashboard
