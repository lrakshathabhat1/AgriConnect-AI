import React, { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { UserPlus, CheckCircle2 } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function RegisterPage() {
  const [searchParams] = useSearchParams();
  const initialRole = searchParams.get('role') === 'buyer' ? 'buyer' : 'farmer';

  const { register } = useAuth();
  const { languages, setLanguage, t } = useLanguage();
  const navigate = useNavigate();

  const [role, setRole] = useState(initialRole);
  const [form, setForm] = useState({
    name: '',
    mobile: '',
    email: '',
    password: '',
    preferred_language: 'en',
    state: 'Karnataka',
    district: '',
    village: '',
    main_crops: '',
    farmer_type: 'Smallholder',
    business_name: '',
    buyer_type: 'Wholesaler',
    location: '',
  });
  const [demoOtp, setDemoOtp] = useState('');
  const [enteredOtp, setEnteredOtp] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const requestDemoOtp = async () => {
    setError('');
    try {
      const res = await api.post('/auth/demo-otp', { mobile: form.mobile });
      setDemoOtp(res.data.demo_otp);
      setEnteredOtp(res.data.demo_otp);
    } catch (err) {
      setError(err.response?.data?.error || 'Enter a valid 10-digit mobile number first.');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (demoOtp && enteredOtp.trim() !== demoOtp) {
      setError('Simulated Demo OTP does not match. Enter 123456.');
      return;
    }
    setLoading(true);
    try {
      const user = await register({ ...form, role });
      setLanguage(form.preferred_language);
      navigate(user.role === 'farmer' ? '/farmer/dashboard' : '/buyer/dashboard');
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed. Please check all required fields.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container" style={{ maxWidth: 660, padding: '36px 20px' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
          <UserPlus size={22} color="var(--accent-primary)" />
          <h2 style={{ margin: 0 }}>{t('createAccountTitle')}</h2>
        </div>
        <p style={{ fontSize: 14, color: 'var(--text-secondary)', marginBottom: 16 }}>
          {t('freeFarmerNote')}
        </p>

        {/* Role Selector */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 18 }}>
          <button
            type="button"
            className={`btn ${role === 'farmer' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setRole('farmer')}
          >
            {t('farmerRoleBtn')}
          </button>
          <button
            type="button"
            className={`btn ${role === 'buyer' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setRole('buyer')}
          >
            {t('buyerRoleBtn')}
          </button>
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">{t('fullName')} *</label>
              <input
                type="text"
                className="form-input"
                value={form.name}
                onChange={(e) => handleChange('name', e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">{t('mobileNumber')} *</label>
              <div style={{ display: 'flex', gap: 8 }}>
                <input
                  type="tel"
                  className="form-input"
                  placeholder="98450XXXXX"
                  value={form.mobile}
                  onChange={(e) => handleChange('mobile', e.target.value)}
                  required
                />
                <button type="button" className="btn btn-secondary btn-sm" onClick={requestDemoOtp}>
                  {t('demoOtpBtn')}
                </button>
              </div>
            </div>
          </div>

          {demoOtp && (
            <div className="alert alert-info" style={{ fontSize: 13 }}>
              <CheckCircle2 size={14} style={{ display: 'inline', marginRight: 6 }} />
              <strong>Simulated Demo OTP:</strong> <code>{demoOtp}</code> (prototype demo — no real SMS sent)
              <input
                type="text"
                className="form-input"
                style={{ marginTop: 8, maxWidth: 160 }}
                placeholder="Enter Demo OTP"
                value={enteredOtp}
                onChange={(e) => setEnteredOtp(e.target.value)}
              />
            </div>
          )}

          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">
                {t('emailLabel')} {role === 'buyer' ? '*' : `(${t('optionalLabel')})`}
              </label>
              <input
                type="email"
                className="form-input"
                value={form.email}
                onChange={(e) => handleChange('email', e.target.value)}
                required={role === 'buyer'}
              />
            </div>

            <div className="form-group">
              <label className="form-label">{t('password')} *</label>
              <input
                type="password"
                className="form-input"
                value={form.password}
                onChange={(e) => handleChange('password', e.target.value)}
                minLength={6}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">{t('preferredLangLabel')}</label>
            <select
              className="form-select"
              value={form.preferred_language}
              onChange={(e) => handleChange('preferred_language', e.target.value)}
            >
              {languages.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name} ({lang.nativeName})
                </option>
              ))}
            </select>
          </div>

          {role === 'farmer' ? (
            <>
              <div className="grid-3">
                <div className="form-group">
                  <label className="form-label">State *</label>
                  <input
                    type="text"
                    className="form-input"
                    value={form.state}
                    onChange={(e) => handleChange('state', e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">District *</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Shivamogga"
                    value={form.district}
                    onChange={(e) => handleChange('district', e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Village / Town</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Tirthahalli"
                    value={form.village}
                    onChange={(e) => handleChange('village', e.target.value)}
                  />
                </div>
              </div>

              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Main Crops</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Rice, Tomato, Onion"
                    value={form.main_crops}
                    onChange={(e) => handleChange('main_crops', e.target.value)}
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Farmer Type</label>
                  <select
                    className="form-select"
                    value={form.farmer_type}
                    onChange={(e) => handleChange('farmer_type', e.target.value)}
                  >
                    <option value="Smallholder">Smallholder</option>
                    <option value="Marginal">Marginal Farmer</option>
                    <option value="Medium Farmer">Medium Farmer</option>
                    <option value="Organic Certified">Organic Certified</option>
                    <option value="FPO Member">FPO Member</option>
                  </select>
                </div>
              </div>
            </>
          ) : (
            <>
              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label">Business / Company Name *</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="e.g. Kaveri Fresh Mart"
                    value={form.business_name}
                    onChange={(e) => handleChange('business_name', e.target.value)}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Buyer Type</label>
                  <select
                    className="form-select"
                    value={form.buyer_type}
                    onChange={(e) => handleChange('buyer_type', e.target.value)}
                  >
                    <option value="Wholesaler">Wholesaler</option>
                    <option value="Retailer">Retailer</option>
                    <option value="Agri Company">Agricultural Company</option>
                    <option value="Consumer">Direct Consumer</option>
                  </select>
                </div>
              </div>
              <div className="form-group">
                <label className="form-label">Location (City / District, State) *</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="e.g. Bengaluru, Karnataka"
                  value={form.location}
                  onChange={(e) => handleChange('location', e.target.value)}
                  required
                />
              </div>
            </>
          )}

          <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: 8 }} disabled={loading}>
            {loading ? t('creatingAccount') : role === 'farmer' ? t('createAccountBtnFarmer') : t('createAccountBtnBuyer')}
          </button>
        </form>

        <p style={{ textAlign: 'center', fontSize: 14, marginTop: 16, marginBottom: 0 }}>
          {t('alreadyHaveAccount')}{' '}
          <Link to="/login" style={{ color: 'var(--accent-primary)', fontWeight: 600 }}>
            {t('signInBtn')}
          </Link>
        </p>
      </div>
    </div>
  );
}
