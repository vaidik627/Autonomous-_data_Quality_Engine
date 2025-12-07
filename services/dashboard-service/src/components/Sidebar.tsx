import { Link, useLocation } from 'react-router-dom'
import './Sidebar.css'

interface SidebarProps {
    isOpen: boolean
    onToggle: () => void
}

const Sidebar = ({ isOpen }: SidebarProps) => {
    const location = useLocation()

    const menuItems = [
        { path: '/', icon: '📊', label: 'Dashboard' },
        { path: '/datasets', icon: '🗂️', label: 'Datasets' },
        { path: '/anomalies', icon: '⚠️', label: 'Anomalies' },
        { path: '/rules', icon: '📋', label: 'Rules' },
        { path: '/reports', icon: '📈', label: 'Reports' },
        { path: '/settings', icon: '⚙️', label: 'Settings' },
    ]

    return (
        <aside className={`sidebar ${isOpen ? 'open' : 'closed'}`}>
            <div className="sidebar-header">
                <div className="logo">
                    <span className="logo-icon">🎯</span>
                    {isOpen && <span className="logo-text">Data Quality</span>}
                </div>
            </div>

            <nav className="sidebar-nav">
                {menuItems.map((item) => (
                    <Link
                        key={item.path}
                        to={item.path}
                        className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
                    >
                        <span className="nav-icon">{item.icon}</span>
                        {isOpen && <span className="nav-label">{item.label}</span>}
                    </Link>
                ))}
            </nav>

            <div className="sidebar-footer">
                <div className="status-indicator">
                    <span className="status-dot"></span>
                    {isOpen && <span className="status-text">All Systems Operational</span>}
                </div>
            </div>
        </aside>
    )
}

export default Sidebar
