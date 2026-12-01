import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PlusCircle, Upload } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function CreateListing() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const fp = user?.profile || {};
  const [form, setForm] = useState({
    crop_name: 'Tomato',
    category: 'Vegetables',
    quantity: '',
    unit: 'quintal',
    quality_grade: 'Grade A',
    harvest_date: '2026-12-01',
    min_price: '',
    expected_price: '',
    state: fp.state || 'Karnataka',
    district: fp.district || 'Shivamogga',
    delivery_info: 'Farm gate pickup or local APMC delivery',
    description: '',
  });
  const [imageFile, setImageFile] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (field, val) => setForm((prev) => ({ ...prev, [field]: val }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const fd = new FormData();
      Object.entries(form).forEach(([k, v]) => fd.append(k, v));
      if (imageFile) {
        fd.append('image', imageFile);
      }

      const res = await api.post('/products', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      navigate(`/bidding/${res.data.listing.id}`);
    } catch (err) {
      setError(err.response?.data?.error || 'Could not publish crop listing.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 760, margin: '0 auto' }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6 }}>
          <PlusCircle size={22} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('createListingTitle')}</h1>
        </div>
        <p style={{ fontSize: 14, color: 'var(--text-secondary)', marginBottom: 18 }}>
          {t('createListingSubtitle')}
        </p>

        {error && <div className="alert alert-error">{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">{t('cropNameLabel')} *</label>
              <input
                type="text"
                className="form-input"
                list="common-crops"
                value={form.crop_name}
                onChange={(e) => handleChange('crop_name', e.target.value)}
                required
              />
              <datalist id="common-crops">
                <option value="Tomato" />
                <option value="Onion" />
                <option value="Rice" />
                <option value="Wheat" />
                <option value="Cotton" />
                <option value="Sugarcane" />
                <option value="Maize" />
                <option value="Potato" />
                <option value="Groundnut" />
                <option value="Chilli" />
              </datalist>
            </div>

            <div className="form-group">
              <label className="form-label">Category *</label>
              <select
                className="form-select"
                value={form.category}
                onChange={(e) => handleChange('category', e.target.value)}
              >
                <option value="Vegetables">Vegetables</option>
                <option value="Grains">Grains</option>
                <option value="Cash Crops">Cash Crops</option>
                <option value="Oilseeds">Oilseeds</option>
                <option value="Spices">Spices</option>
                <option value="Pulses">Pulses</option>
                <option value="Fruits">Fruits</option>
              </select>
            </div>
          </div>

          <div className="grid-3">
            <div className="form-group">
              <label className="form-label">Available Quantity *</label>
              <input
                type="number"
                step="0.1"
                min="0.1"
                className="form-input"
                placeholder="e.g. 25"
                value={form.quantity}
                onChange={(e) => handleChange('quantity', e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Unit *</label>
              <select
                className="form-select"
                value={form.unit}
                onChange={(e) => handleChange('unit', e.target.value)}
              >
                <option value="quintal">Quintal (100 kg)</option>
                <option value="kg">Kilogram (kg)</option>
                <option value="tonne">Tonne (1000 kg)</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Quality Grade *</label>
              <select
                className="form-select"
                value={form.quality_grade}
                onChange={(e) => handleChange('quality_grade', e.target.value)}
              >
                <option value="Grade A+">Grade A+</option>
                <option value="Grade A">Grade A</option>
                <option value="Grade B">Grade B</option>
                <option value="Organic">Organic</option>
              </select>
            </div>
          </div>

          <div className="grid-3">
            <div className="form-group">
              <label className="form-label">Minimum Acceptable Price (₹/unit) *</label>
              <input
                type="number"
                step="1"
                min="1"
                className="form-input"
                placeholder="e.g. 2000"
                value={form.min_price}
                onChange={(e) => handleChange('min_price', e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Expected Price (₹/unit) *</label>
              <input
                type="number"
                step="1"
                min="1"
                className="form-input"
                placeholder="e.g. 2400"
                value={form.expected_price}
                onChange={(e) => handleChange('expected_price', e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">Harvest Date *</label>
              <input
                type="date"
                className="form-input"
                value={form.harvest_date}
                onChange={(e) => handleChange('harvest_date', e.target.value)}
                required
              />
            </div>
          </div>

          <div className="grid-2">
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
                value={form.district}
                onChange={(e) => handleChange('district', e.target.value)}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Delivery Information</label>
            <input
              type="text"
              className="form-input"
              value={form.delivery_info}
              onChange={(e) => handleChange('delivery_info', e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">Crop Description</label>
            <textarea
              rows={3}
              className="form-textarea"
              placeholder="Describe moisture level, packaging, harvest freshness..."
              value={form.description}
              onChange={(e) => handleChange('description', e.target.value)}
            />
          </div>

          <div className="form-group">
            <label className="form-label">
              <Upload size={14} style={{ display: 'inline', marginRight: 6 }} />
              Product Image (Optional — defaults to clean crop illustration if omitted)
            </label>
            <input
              type="file"
              accept=".png,.jpg,.jpeg,.webp"
              className="form-input"
              onChange={(e) => setImageFile(e.target.files?.[0] || null)}
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? t('publishingListing') : t('publishListingBtn')}
          </button>
        </form>
      </div>
    </div>
  );
}
