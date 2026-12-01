import React, { useState } from 'react';
import { User, Save } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const { languages, setLanguage, t } = useLanguage();

  const profile = user?.profile || {};
  const [form, setForm] = useState({
    name: user?.name || '',
    preferred_language: user?.preferred_language || 'en',
    state: profile.state || '',
    district: profile.district || '',
    village: profile.village || '',
    main_crops: profile.main_crops || '',
    farmer_type: profile.farmer_type || 'Smallholder',
    business_name: profile.business_name || '',
    buyer_type: profile.buyer_type || 'Wholesaler',
    location: profile.location || '',
  });
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    setMsg('');
    setError('');
    setSaving(true);
    try {
      await api.put('/auth/profile', form);
      setLanguage(form.preferred_language);
      await refreshUser();
      setMsg('Profile updated successfully.');
    } catch (err) {
      setError(err.response?.data?.error || 'Could not update profile.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div style={{ maxWidth: 680, margin: '0 auto' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 14 }}>
          <User size={22} color="var(--accent-primary)" />
          <div>
            <h1 style={{ margin: 0 }}>{t('profileTitle')}</h1>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              Role: <strong style={{ textTransform: 'capitalize' }}>{user?.role}</strong> • {t('mobileNumber')}: {user?.mobile}
            </div>
          </div>
        </div>

        {msg && <div className="alert alert-success">{msg}</div>}
        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={handleSave}>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">{t('fullName')}</label>
              <input
                type="text"
                className="form-input"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">{t('preferredLangLabel')}</label>
              <select
                className="form-select"
                value={form.preferred_language}
                onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}
              >
                {languages.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.name} ({l.nativeName})
                  </option>
                ))}
              </select>
            </div>
          </div>

          {user?.role === 'farmer' && (
            <>
              <div className="grid-3">
                <div className="form-group">
                  <label className="form-label">State</label>
                  <input
                    type="text"
                    className="form-input"
                    value={form.state}
                    onChange={(e) => setForm({ ...form, state: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">District</label>
                  <input
                    type="text"
                    className="form-input"
                    value={form.district}
                    onChange={(e) => setForm({ ...form, district: e.target.value })}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Village</label>
                  <input
                    type="text"
                    className="form-input"
                    value={form.village}
                    onChange={(e) => setForm({ ...form, village: e.target.value })}
                  />
                </div>
              </div>
              <div className="form-group">
                <label className="form-label">Main Crops</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.main_crops}
                  onChange={(e) => setForm({ ...form, main_crops: e.target.value })}
                />
              </div>
            </>
          )}

          {user?.role === 'buyer' && (
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Business / Company Name</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.business_name}
                  onChange={(e) => setForm({ ...form, business_name: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label className="form-label">Location</label>
                <input
                  type="text"
                  className="form-input"
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                />
              </div>
            </div>
          )}

          <button type="submit" className="btn btn-primary" disabled={saving}>
            <Save size={16} /> {saving ? t('loadingText') : t('saveChangesBtn')}
          </button>
        </form>
      </div>
    </div>
  );
}
