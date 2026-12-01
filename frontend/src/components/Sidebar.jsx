import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Store,
  PlusCircle,
  Gavel,
  Receipt,
  TrendingUp,
  Bot,
  Award,
  Wrench,
  Wallet,
  User,
  ShieldCheck,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function Sidebar({ open, onClose }) {
  const { user } = useAuth();
  const { t } = useLanguage();

  const items = [];
  if (user?.role === 'farmer') {
    items.push(
      { to: '/farmer/dashboard', label: t('dashboard'), icon: LayoutDashboard },
      { to: '/farmer/create-listing', label: t('createListing'), icon: PlusCircle },
      { to: '/marketplace', label: t('marketplace'), icon: Store },
      { to: '/transactions', label: t('transactions'), icon: Receipt },
      { to: '/intelligence', label: t('marketIntelligence'), icon: TrendingUp },
      { to: '/assistant', label: t('aiAssistant'), icon: Bot },
      { to: '/rewards', label: t('rewards'), icon: Award },
      { to: '/equipment', label: t('equipmentStore'), icon: Wrench },
      { to: '/profile', label: t('profile'), icon: User }
    );
  } else if (user?.role === 'buyer') {
    items.push(
      { to: '/buyer/dashboard', label: t('dashboard'), icon: LayoutDashboard },
      { to: '/marketplace', label: t('marketplace'), icon: Store },
      { to: '/wallet', label: t('wallet'), icon: Wallet },
      { to: '/transactions', label: t('transactions'), icon: Receipt },
      { to: '/intelligence', label: t('marketIntelligence'), icon: TrendingUp },
      { to: '/assistant', label: t('aiAssistant'), icon: Bot },
      { to: '/equipment', label: t('equipmentStore'), icon: Wrench },
      { to: '/profile', label: t('profile'), icon: User }
    );
  } else if (user?.role === 'admin') {
    items.push(
      { to: '/admin', label: t('adminPanel'), icon: ShieldCheck },
      { to: '/marketplace', label: t('marketplace'), icon: Store },
      { to: '/transactions', label: t('transactions'), icon: Receipt },
      { to: '/intelligence', label: t('marketIntelligence'), icon: TrendingUp },
      { to: '/equipment', label: t('equipmentStore'), icon: Wrench },
      { to: '/assistant', label: t('aiAssistant'), icon: Bot },
      { to: '/profile', label: t('profile'), icon: User }
    );
  } else {
    items.push(
      { to: '/marketplace', label: t('marketplace'), icon: Store },
      { to: '/intelligence', label: t('marketIntelligence'), icon: TrendingUp },
      { to: '/equipment', label: t('equipmentStore'), icon: Wrench },
      { to: '/assistant', label: t('aiAssistant'), icon: Bot }
    );
  }

  return (
    <aside className={`sidebar ${open ? 'open' : ''}`}>
      {user && (
        <div
          className="surface-box"
          style={{ marginBottom: 12, padding: 12 }}
        >
          <div style={{ fontSize: 12, color: 'var(--text-secondary)', textTransform: 'uppercase', fontWeight: 700 }}>
            {user.role} Account
          </div>
          <div style={{ fontWeight: 700, fontSize: 14, marginTop: 2 }}>{user.name}</div>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{user.mobile}</div>
        </div>
      )}

      {items.map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={onClose}
            className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
          >
            <Icon size={17} />
            <span>{item.label}</span>
          </NavLink>
        );
      })}

      <div style={{ marginTop: 'auto', padding: 10, fontSize: 11, color: 'var(--text-secondary)' }}>
        <Gavel size={13} style={{ display: 'inline', marginRight: 5 }} />
        {t('sidebarTagline')}
      </div>
    </aside>
  );
}
