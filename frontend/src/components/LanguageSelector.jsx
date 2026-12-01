import React from 'react';
import { Globe } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function LanguageSelector({ compact = false }) {
  const { language, setLanguage, languages } = useLanguage();

  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
      {!compact && <Globe size={15} color="#FFFFFF" className="hide-mobile" />}
      <select
        aria-label="Select Interface Language"
        value={language}
        onChange={(e) => setLanguage(e.target.value)}
        style={{
          backgroundColor: compact ? 'var(--bg-card)' : 'rgba(255,255,255,0.14)',
          color: compact ? 'var(--text-primary)' : '#FFFFFF',
          border: compact ? '1px solid var(--border-color)' : '1px solid rgba(255,255,255,0.24)',
          borderRadius: 8,
          padding: '6px 8px',
          fontSize: 12,
          fontWeight: 600,
          cursor: 'pointer',
          maxWidth: 148,
        }}
      >
        {languages.map((lang) => (
          <option
            key={lang.code}
            value={lang.code}
            style={{ color: '#13251b', backgroundColor: '#ffffff' }}
          >
            {lang.name} ({lang.nativeName})
          </option>
        ))}
      </select>
    </div>
  );
}
