import React, { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import { TrendingUp, MapPin, AlertCircle } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatINR } from '../utils/formatCurrency';

export default function MarketIntelligence() {
  const { t } = useLanguage();
  const [overview, setOverview] = useState(null);
  const [selectedCrop, setSelectedCrop] = useState('Tomato');
  const [districtFilter, setDistrictFilter] = useState('');
  const [cropDetail, setCropDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/intelligence/overview')
      .then((res) => setOverview(res.data))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const qs = districtFilter ? `?district=${encodeURIComponent(districtFilter)}` : '';
    api
      .get(`/intelligence/crop/${encodeURIComponent(selectedCrop)}${qs}`)
      .then((res) => setCropDetail(res.data))
      .catch(() => {});
  }, [selectedCrop, districtFilter]);

  if (loading || !overview) {
    return <div className="card">Loading AI Market Intelligence...</div>;
  }

  const forecast = cropDetail?.forecast;
  const topMarket = cropDetail?.recommendation?.top_market;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <TrendingUp size={22} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('intelligenceTitle')}</h1>
        </div>
        <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
          {t('intelligenceSubtitle')}
        </p>
      </div>

      <div className="disclaimer-banner" style={{ marginBottom: 0 }}>
        <AlertCircle size={15} style={{ display: 'inline', marginRight: 6 }} />
        <strong>{t('demoDataNotice')}</strong> {overview.disclaimer}
      </div>

      {/* Controls */}
      <div className="card grid-2" style={{ alignItems: 'end' }}>
        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">{t('selectCropLabel')}</label>
          <select
            className="form-select"
            value={selectedCrop}
            onChange={(e) => setSelectedCrop(e.target.value)}
          >
            {(overview.crops || []).map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
        <div className="form-group" style={{ marginBottom: 0 }}>
          <label className="form-label">{t('yourDistrictLabel')}</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. Shivamogga, Mysuru, Hubballi"
            value={districtFilter}
            onChange={(e) => setDistrictFilter(e.target.value)}
          />
        </div>
      </div>

      {/* Forecast & Top Market Recommendation */}
      {forecast && (
        <div className="grid-2">
          <div className="card">
            <span className="badge badge-gold" style={{ marginBottom: 8 }}>
              Local OLS Trend Model (Sample Data)
            </span>
            <h3>{selectedCrop} Price Forecast</h3>
            <div className="grid-3" style={{ marginTop: 10 }}>
              <div className="surface-box" style={{ padding: 12 }}>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Current Sample</div>
                <div style={{ fontSize: 18, fontWeight: 800 }}>
                  {formatINR(forecast.current_price)}
                </div>
              </div>
              <div className="surface-box" style={{ padding: 12 }}>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>7-Day Projected</div>
                <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)' }}>
                  {formatINR(forecast.predicted_price_7d)}
                </div>
              </div>
              <div className="surface-box" style={{ padding: 12 }}>
                <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Trend</div>
                <div style={{ fontSize: 16, fontWeight: 800, textTransform: 'capitalize' }}>
                  {forecast.trend_direction} ({forecast.change_percent >= 0 ? '+' : ''}
                  {forecast.change_percent}%)
                </div>
              </div>
            </div>
            <p style={{ fontSize: 14, marginTop: 12, marginBottom: 6 }}>{forecast.recommendation}</p>
            <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
              <strong>Confidence:</strong> {forecast.confidence} • {forecast.limitations}
            </div>
          </div>

          <div className="card">
            <span className="badge badge-green" style={{ marginBottom: 8 }}>
              <MapPin size={13} /> Recommended Selling Market
            </span>
            <h3>
              {topMarket ? `${topMarket.market_name} (${topMarket.district})` : 'Regional Comparison'}
            </h3>
            {topMarket && (
              <>
                <div style={{ fontSize: 24, fontWeight: 800, color: 'var(--accent-primary)', margin: '8px 0' }}>
                  {formatINR(topMarket.modal_price)}/{topMarket.unit}
                </div>
                <div style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
                  Demand Index: <strong>{topMarket.demand_index}/100</strong> • Range:{' '}
                  {formatINR(topMarket.min_price)} – {formatINR(topMarket.max_price)}
                </div>
                <div className="surface-box" style={{ marginTop: 12, fontSize: 13 }}>
                  Ranked #1 among sample regional mandis by combining modal price and buyer demand index.
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {/* Charts */}
      <div className="grid-2">
        <div className="card">
          <h3 style={{ marginBottom: 14 }}>Crop Price Comparison (Sample Average ₹)</h3>
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <BarChart data={overview.comparisons.slice(0, 7)}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
                <XAxis dataKey="crop_name" stroke="var(--text-secondary)" fontSize={12} />
                <YAxis stroke="var(--text-secondary)" fontSize={12} />
                <Tooltip />
                <Bar dataKey="average_price" name="Avg Modal Price (₹)" fill="#26734D" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 style={{ marginBottom: 14 }}>{selectedCrop} Historical Price Trend (Sample)</h3>
          <div style={{ width: '100%', height: 280 }}>
            <ResponsiveContainer>
              <LineChart data={cropDetail?.historical_series || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
                <XAxis dataKey="date" stroke="var(--text-secondary)" fontSize={11} />
                <YAxis stroke="var(--text-secondary)" fontSize={12} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="modal_price"
                  name="Modal Price (₹)"
                  stroke="#26734D"
                  strokeWidth={3}
                />
                <Line
                  type="monotone"
                  dataKey="max_price"
                  name="Max Price (₹)"
                  stroke="#E9A23B"
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Demand Trend Visualization */}
      <div className="card">
        <h3 style={{ marginBottom: 14 }}>Demand Index Comparison Across Crops (0–100 Sample Scale)</h3>
        <div style={{ width: '100%', height: 240 }}>
          <ResponsiveContainer>
            <AreaChart data={overview.comparisons}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis dataKey="crop_name" stroke="var(--text-secondary)" fontSize={12} />
              <YAxis domain={[0, 100]} stroke="var(--text-secondary)" fontSize={12} />
              <Tooltip />
              <Area
                type="monotone"
                dataKey="demand_index"
                name="Demand Index"
                stroke="#174D35"
                fill="#79C391"
                fillOpacity={0.4}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Market-wise Table */}
      <div className="card">
        <h3 style={{ marginBottom: 12 }}>Market-Wise Price Table — {selectedCrop} (Sample Data)</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Market Name</th>
                <th>District / State</th>
                <th>Min Price</th>
                <th>Modal Price</th>
                <th>Max Price</th>
                <th>Demand Index</th>
                <th>Date</th>
              </tr>
            </thead>
            <tbody>
              {(cropDetail?.market_table || []).map((m) => (
                <tr key={m.id}>
                  <td style={{ fontWeight: 600 }}>{m.market_name}</td>
                  <td>
                    {m.district}, {m.state}
                  </td>
                  <td>{formatINR(m.min_price)}</td>
                  <td style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>
                    {formatINR(m.modal_price)}/{m.unit}
                  </td>
                  <td>{formatINR(m.max_price)}</td>
                  <td>
                    <span className="badge badge-green">{m.demand_index}/100</span>
                  </td>
                  <td style={{ fontSize: 12 }}>{m.recorded_date}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
