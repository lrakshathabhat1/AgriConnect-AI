import React, { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { Search, PlusCircle, Filter } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import CropCard from '../components/CropCard';

export default function Marketplace() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [listings, setListings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    search: '',
    category: 'all',
    location: '',
    quality: 'all',
    status: 'open',
    sort: 'newest',
    max_price: '',
  });

  const fetchListings = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      Object.entries(filters).forEach(([k, v]) => {
        if (v && v !== 'all') params.set(k, v);
      });
      if (filters.status === 'all') params.set('status', 'all');
      const res = await api.get(`/products?${params.toString()}`);
      setListings(res.data.listings || []);
    } catch {
      setListings([]);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchListings();
  }, [fetchListings]);

  const updateFilter = (key, value) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div
        className="card"
        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}
      >
        <div>
          <h1 style={{ margin: 0 }}>{t('marketplaceTitle')}</h1>
          <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
            {t('marketplaceSubtitle')}
          </p>
        </div>
        {user?.role === 'farmer' && (
          <Link to="/farmer/create-listing" className="btn btn-primary">
            <PlusCircle size={16} /> {t('listNewCrop')}
          </Link>
        )}
      </div>

      {/* Filters */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12, fontWeight: 700, fontSize: 14 }}>
          <Filter size={16} color="var(--accent-primary)" /> {t('searchFilterProduce')}
        </div>
        <div className="grid-4">
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('searchCropDistrict')}</label>
            <div style={{ position: 'relative' }}>
              <input
                type="text"
                className="form-input"
                placeholder="e.g. Tomato, Rice, Shivamogga"
                value={filters.search}
                onChange={(e) => updateFilter('search', e.target.value)}
              />
            </div>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('categoryLabel')}</label>
            <select
              className="form-select"
              value={filters.category}
              onChange={(e) => updateFilter('category', e.target.value)}
            >
              <option value="all">{t('allCategories')}</option>
              <option value="Vegetables">Vegetables</option>
              <option value="Grains">Grains</option>
              <option value="Cash Crops">Cash Crops</option>
              <option value="Oilseeds">Oilseeds</option>
              <option value="Spices">Spices</option>
            </select>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('locationFilterLabel')}</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g. Mysuru, Hubballi"
              value={filters.location}
              onChange={(e) => updateFilter('location', e.target.value)}
            />
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('qualityGradeLabel')}</label>
            <select
              className="form-select"
              value={filters.quality}
              onChange={(e) => updateFilter('quality', e.target.value)}
            >
              <option value="all">{t('allGrades')}</option>
              <option value="Grade A+">Grade A+</option>
              <option value="Grade A">Grade A</option>
              <option value="Grade B">Grade B</option>
              <option value="Organic">Organic</option>
            </select>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('maxMinPriceLabel')}</label>
            <input
              type="number"
              className="form-input"
              placeholder="e.g. 5000"
              value={filters.max_price}
              onChange={(e) => updateFilter('max_price', e.target.value)}
            />
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('listingStatusLabel')}</label>
            <select
              className="form-select"
              value={filters.status}
              onChange={(e) => updateFilter('status', e.target.value)}
            >
              <option value="open">{t('openForBidding')}</option>
              <option value="closed">{t('closedSold')}</option>
              <option value="all">{t('allStatuses')}</option>
            </select>
          </div>

          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('sortByLabel')}</label>
            <select
              className="form-select"
              value={filters.sort}
              onChange={(e) => updateFilter('sort', e.target.value)}
            >
              <option value="newest">{t('newestFirst')}</option>
              <option value="highest_bid">{t('highestActiveBid')}</option>
              <option value="price_asc">{t('lowestMinPrice')}</option>
              <option value="price_desc">{t('highestMinPrice')}</option>
            </select>
          </div>

          <div style={{ display: 'flex', alignItems: 'flex-end' }}>
            <button
              type="button"
              onClick={fetchListings}
              className="btn btn-primary"
              style={{ width: '100%' }}
            >
              <Search size={16} /> {t('refreshResults')}
            </button>
          </div>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="card">{t('loadingMarketplace')}</div>
      ) : !listings.length ? (
        <div className="card" style={{ textAlign: 'center', padding: 32 }}>
          {t('noListingsMatched')}
        </div>
      ) : (
        <div className="grid-3">
          {listings.map((item) => (
            <CropCard key={item.id} listing={item} />
          ))}
        </div>
      )}
    </div>
  );
}
