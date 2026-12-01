import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sprout, Menu, LogOut, User as UserIcon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import ThemeToggle from './ThemeToggle';
import LanguageSelector from './LanguageSelector';
import NotificationPanel from './NotificationPanel';

export default function Navbar({ onToggleSidebar, showSidebarToggle = false }) {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const dashboardPath =
    user?.role === 'farmer'
      ? '/farmer/dashboard'
      : user?.role === 'buyer'
        ? '/buyer/dashboard'
        : '/admin';

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="navbar">
      <div
        className="container"
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          {showSidebarToggle && (
            <button
              type="button"
              onClick={onToggleSidebar}
              aria-label="Toggle Menu"
              className="btn btn-sm"
              style={{
                backgroundColor: 'rgba(255,255,255,0.12)',
                color: '#FFFFFF',
                padding: '7px 9px',
              }}
            >
              <Menu size={18} />
            </button>
          )}
          <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 10,
                backgroundColor: '#79C391',
                color: '#174D35',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <Sprout size={22} />
            </div>
            <div>
              <div style={{ fontWeight: 800, fontSize: 16, letterSpacing: '-0.02em', color: '#FFFFFF' }}>
                {t('brandName')}
              </div>
              <div className="hide-mobile" style={{ fontSize: 11, color: '#D3E8DA' }}>
                {t('brandSub')}
              </div>
            </div>
          </Link>
        </div>

        <nav className="hide-mobile" style={{ display: 'flex', alignItems: 'center', gap: 18, fontSize: 14, fontWeight: 500 }}>
          <Link to="/marketplace">{t('marketplace')}</Link>
          <Link to="/intelligence">{t('marketIntelligence')}</Link>
          <Link to="/equipment">{t('equipmentStore')}</Link>
          <Link to="/assistant">{t('aiAssistant')}</Link>
          {user && <Link to={dashboardPath}>{t('dashboard')}</Link>}
        </nav>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <LanguageSelector />
          <ThemeToggle />
          {user ? (
            <>
              <NotificationPanel />
              <Link
                to="/profile"
                className="btn btn-sm hide-mobile"
                style={{
                  backgroundColor: 'rgba(255,255,255,0.14)',
                  color: '#FFFFFF',
                  border: '1px solid rgba(255,255,255,0.22)',
                }}
              >
                <UserIcon size={14} />
                <span>{user.name.split(' ')[0]}</span>
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="btn btn-sm"
                style={{
                  backgroundColor: 'rgba(233, 162, 59, 0.2)',
                  color: '#F0B95D',
                  border: '1px solid rgba(240, 185, 93, 0.45)',
                }}
              >
                <LogOut size={14} />
                <span className="hide-mobile">{t('logout')}</span>
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="btn btn-sm"
                style={{
                  backgroundColor: 'rgba(255,255,255,0.14)',
                  color: '#FFFFFF',
                  border: '1px solid rgba(255,255,255,0.24)',
                }}
              >
                {t('login')}
              </Link>
              <Link to="/register" className="btn btn-sm btn-gold">
                {t('register')}
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
