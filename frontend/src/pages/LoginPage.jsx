import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { LogIn, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function LoginPage() {
  const { login } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await login(identifier, password);
      if (user.role === 'farmer') navigate('/farmer/dashboard');
      else if (user.role === 'buyer') navigate('/buyer/dashboard');
      else navigate('/admin');
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed. Please verify your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (idVal, pwVal) => {
    setIdentifier(idVal);
    setPassword(pwVal);
    setError('');
  };

  return (
    <div className="container" style={{ maxWidth: 480, padding: '44px 20px' }}>
      <div className="card">
        <div style={{ textAlign: 'center', marginBottom: 20 }}>
          <div
            style={{
              width: 46,
              height: 46,
              borderRadius: 12,
              backgroundColor: 'var(--bg-surface)',
              color: 'var(--accent-primary)',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              marginBottom: 10,
            }}
          >
            <LogIn size={22} />
          </div>
          <h2>{t('signInTitle')}</h2>
          <p style={{ fontSize: 14, color: 'var(--text-secondary)', margin: 0 }}>
            {t('signInSubtitle')}
          </p>
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">{t('mobileOrEmail')}</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. 9845011111"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">{t('password')}</label>
            <input
              type="password"
              className="form-input"
              placeholder="Enter password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={loading}>
            {loading ? t('signingIn') : t('signInBtn')}
          </button>
        </form>

        <div className="surface-box" style={{ marginTop: 20, padding: 14 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, fontWeight: 700, marginBottom: 8 }}>
            <ShieldCheck size={15} color="var(--accent-primary)" />
            <span>{t('demoAccountsTitle')}</span>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo('9845011111', 'Farmer@123')}
            >
              Demo Farmer (Ravi)
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo('9880011111', 'Buyer@123')}
            >
              Demo Buyer (Arjun)
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => fillDemo('9900099000', 'Admin@123')}
            >
              Demo Admin
            </button>
          </div>
        </div>

        <p style={{ textAlign: 'center', fontSize: 14, marginTop: 18, marginBottom: 0 }}>
          {t('newToPlatform')}{' '}
          <Link to="/register" style={{ color: 'var(--accent-primary)', fontWeight: 600 }}>
            {t('registerFreeLink')}
          </Link>
        </p>
      </div>
    </div>
  );
}
