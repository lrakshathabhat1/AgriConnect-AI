import React from 'react';

export default function StatCard({ title, value, subtitle, icon: Icon, highlight = false }) {
  return (
    <div
      className="card"
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: 8,
        borderLeft: highlight ? '4px solid var(--accent-gold)' : '4px solid var(--accent-primary)',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
        <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-secondary)' }}>{title}</span>
        {Icon && (
          <div
            style={{
              width: 34,
              height: 34,
              borderRadius: 10,
              backgroundColor: 'var(--bg-surface)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: highlight ? 'var(--accent-gold)' : 'var(--accent-primary)',
            }}
          >
            <Icon size={18} />
          </div>
        )}
      </div>
      <div style={{ fontSize: 24, fontWeight: 800, color: 'var(--text-primary)' }}>{value}</div>
      {subtitle && (
        <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{subtitle}</div>
      )}
    </div>
  );
}
