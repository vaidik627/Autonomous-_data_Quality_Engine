import { useState } from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Header from './components/Header'
import { NotificationToaster } from './components/Notification'
import Dashboard from './pages/Dashboard'
import Datasets from './pages/Datasets'
import Anomalies from './pages/Anomalies'
import Rules from './pages/Rules'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

function App() {
    const [sidebarOpen, setSidebarOpen] = useState(true)

    return (
        <Router>
            <NotificationToaster />
            <div className="app-container" style={{ display: 'flex', minHeight: '100vh' }}>
                <Sidebar isOpen={sidebarOpen} onToggle={() => setSidebarOpen(!sidebarOpen)} />

                <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                    <Header onMenuClick={() => setSidebarOpen(!sidebarOpen)} />

                    <main style={{ flex: 1, padding: 'var(--spacing-lg)', overflow: 'auto' }}>
                        <Routes>
                            <Route path="/" element={<Dashboard />} />
                            <Route path="/datasets" element={<Datasets />} />
                            <Route path="/anomalies" element={<Anomalies />} />
                            <Route path="/rules" element={<Rules />} />
                            <Route path="/reports" element={<Reports />} />
                            <Route path="/settings" element={<Settings />} />
                        </Routes>
                    </main>
                </div>
            </div>
        </Router>
    )
}

export default App
