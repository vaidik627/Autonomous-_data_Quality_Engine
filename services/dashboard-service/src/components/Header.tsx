import './Header.css'

interface HeaderProps {
    onMenuClick: () => void
}

const Header = ({ onMenuClick }: HeaderProps) => {
    return (
        <header className="header">
            <div className="header-left">
                <button className="menu-btn" onClick={onMenuClick}>
                    <span className="menu-icon">☰</span>
                </button>
                <h1 className="page-title">Autonomous Data Quality Engine</h1>
            </div>

            <div className="header-right">
                <div className="search-box">
                    <span className="search-icon">🔍</span>
                    <input type="text" placeholder="Search datasets, rules..." />
                </div>

                <button className="icon-btn">
                    <span className="notification-icon">🔔</span>
                    <span className="notification-badge">3</span>
                </button>

                <div className="user-menu">
                    <div className="user-avatar">
                        <span>👤</span>
                    </div>
                    <div className="user-info">
                        <div className="user-name">Admin User</div>
                        <div className="user-role">Data Engineer</div>
                    </div>
                </div>
            </div>
        </header>
    )
}

export default Header
