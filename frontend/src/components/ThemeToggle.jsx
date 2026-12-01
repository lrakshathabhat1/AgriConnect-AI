import React from 'react';
import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { useLanguage } from '../context/LanguageContext';

export default function ThemeToggle() {
  const { theme, toggleTheme } = useTheme();
  const { t } = useLanguage();

  return (
    <button
      type="button"
      onClick={toggleTheme}
      aria-label={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
      title={theme === 'light' ? 'Switch to Dark Mode' : 'Switch to Light Mode'}
      className="btn btn-sm"
      style={{
        backgroundColor: 'rgba(255,255,255,0.14)',
        color: '#FFFFFF',
        border: '1px solid rgba(255,255,255,0.22)',
        padding: '7px 10px',
      }}
    >
      {theme === 'light' ? <Moon size={16} /> : <Sun size={16} color="#F0B95D" />}
      <span className="hide-mobile" style={{ fontSize: 12 }}>
        {theme === 'light' ? t('darkMode') : t('lightMode')}
      </span>
    </button>
  );
}
