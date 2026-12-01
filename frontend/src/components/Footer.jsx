import React from 'react';
import { Link } from 'react-router-dom';
import { Sprout } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function Footer() {
  const { t } = useLanguage();

  return (
    <footer
      style={{
        backgroundColor: 'var(--forest-green)',
        color: '#EAF2EC',
        padding: '36px 0 24px',
        marginTop: 48,
      }}
    >
      <div className="container">
        <div className="grid-3" style={{ gap: 28 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <Sprout size={22} color="#79C391" />
              <strong style={{ fontSize: 18, color: '#FFFFFF' }}>{t('brandName')}</strong>
            </div>
            <p style={{ fontSize: 13, color: '#C8DFD0', margin: 0 }}>
              {t('tagline')}
            </p>
            <p style={{ fontSize: 12, color: '#9FC2AD', marginTop: 10 }}>
              Hackathon Prototype built for direct farmer-to-buyer agricultural trading, transparent
              live bidding, and AI market intelligence.
            </p>
          </div>

          <div>
            <h4 style={{ color: '#FFFFFF', marginBottom: 10 }}>{t('platformCapabilities')}</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6, fontSize: 13 }}>
              <Link to="/marketplace">{t('marketplace')}</Link>
              <Link to="/intelligence">{t('marketIntelligence')}</Link>
              <Link to="/assistant">{t('aiAssistant')}</Link>
              <Link to="/equipment">{t('equipmentStore')}</Link>
            </div>
          </div>

          <div>
            <h4 style={{ color: '#FFFFFF', marginBottom: 10 }}>{t('demoDataNotice')}</h4>
            <p style={{ fontSize: 12, color: '#C8DFD0', margin: 0 }}>
              {t('freeFarmerNote')}
            </p>
          </div>
        </div>

        <div
          style={{
            borderTop: '1px solid rgba(255,255,255,0.16)',
            marginTop: 24,
            paddingTop: 14,
            fontSize: 12,
            color: '#9FC2AD',
            display: 'flex',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 10,
          }}
        >
          <span>© 2026 AgriConnect AI — Direct Agricultural Marketplace Prototype</span>
          <span>Modern Green Theme • 22 Scheduled Indian Languages</span>
        </div>
      </div>
    </footer>
  );
}
