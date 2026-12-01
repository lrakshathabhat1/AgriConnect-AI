import React, { useState, useEffect, useCallback } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import api from '../services/api';
import { getSocket } from '../services/socket';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatDateTime } from '../utils/formatCurrency';

export default function NotificationPanel() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [open, setOpen] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);

  const loadNotifications = useCallback(async () => {
    if (!user) return;
    try {
      const res = await api.get('/auth/notifications');
      setNotifications(res.data.notifications || []);
      setUnreadCount(res.data.unread_count || 0);
    } catch {
      // ignore transient errors
    }
  }, [user]);

  useEffect(() => {
    loadNotifications();
  }, [loadNotifications]);

  useEffect(() => {
    if (!user) return;
    const socket = getSocket();
    socket.emit('join_user', { user_id: user.id });
    const handler = () => loadNotifications();
    socket.on('notification', handler);
    return () => {
      socket.off('notification', handler);
    };
  }, [user, loadNotifications]);

  const markRead = async (id) => {
    try {
      await api.post(`/auth/notifications/${id}/read`);
      loadNotifications();
    } catch {
      // ignore
    }
  };

  const markAllRead = async () => {
    try {
      await api.post('/auth/notifications/read-all');
      loadNotifications();
    } catch {
      // ignore
    }
  };

  if (!user) return null;

  return (
    <div style={{ position: 'relative' }}>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label="Notifications"
        className="btn btn-sm"
        style={{
          backgroundColor: 'rgba(255,255,255,0.14)',
          color: '#FFFFFF',
          border: '1px solid rgba(255,255,255,0.22)',
          position: 'relative',
          padding: '7px 10px',
        }}
      >
        <Bell size={16} />
        {unreadCount > 0 && (
          <span
            style={{
              position: 'absolute',
              top: -5,
              right: -5,
              backgroundColor: 'var(--harvest-gold)',
              color: '#174D35',
              borderRadius: '999px',
              fontSize: 10,
              fontWeight: 800,
              padding: '1px 5px',
              minWidth: 16,
              textAlign: 'center',
            }}
          >
            {unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div
          className="card"
          style={{
            position: 'absolute',
            right: 0,
            top: 'calc(100% + 10px)',
            width: 330,
            maxWidth: '90vw',
            maxHeight: 400,
            overflowY: 'auto',
            zIndex: 60,
            padding: 14,
            boxShadow: 'var(--shadow-md)',
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: 10,
              paddingBottom: 8,
              borderBottom: '1px solid var(--border-color)',
            }}
          >
            <strong style={{ fontSize: 14 }}>
              {t('notifications')} ({unreadCount} {t('unread')})
            </strong>
            {unreadCount > 0 && (
              <button type="button" onClick={markAllRead} className="btn btn-secondary btn-sm">
                <CheckCheck size={14} /> {t('markAll')}
              </button>
            )}
          </div>

          {!notifications.length ? (
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', padding: '12px 0' }}>
              {t('noNotifications')}
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {notifications.map((n) => (
                <div
                  key={n.id}
                  onClick={() => !n.is_read && markRead(n.id)}
                  style={{
                    padding: 10,
                    borderRadius: 8,
                    cursor: n.is_read ? 'default' : 'pointer',
                    backgroundColor: n.is_read ? 'transparent' : 'var(--bg-surface)',
                    border: '1px solid var(--border-color)',
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
                    <span style={{ fontSize: 13, fontWeight: 700, color: 'var(--text-primary)' }}>
                      {n.title}
                    </span>
                    {!n.is_read && (
                      <span
                        style={{
                          width: 8,
                          height: 8,
                          borderRadius: '50%',
                          backgroundColor: 'var(--accent-gold)',
                          flexShrink: 0,
                          marginTop: 5,
                        }}
                      />
                    )}
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 3 }}>
                    {n.message}
                  </div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>
                    {formatDateTime(n.created_at)}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
