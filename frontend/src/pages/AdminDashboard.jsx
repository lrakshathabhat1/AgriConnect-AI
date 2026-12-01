import React, { useEffect, useState, useCallback } from 'react';
import { ShieldCheck, Users, Package, Gavel, Receipt, PlusCircle } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatINR, formatDateTime } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';

export default function AdminDashboard() {
  const { t } = useLanguage();
  const [overview, setOverview] = useState(null);
  const [users, setUsers] = useState([]);
  const [equipment, setEquipment] = useState([]);
  const [tab, setTab] = useState('users');
  const [newEq, setNewEq] = useState({
    name: '',
    category: 'Farming Tools',
    price: '',
    discount_percent: '10',
    sponsor_label: 'Sample Partner Offer (Demo)',
    stock: '25',
  });
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const loadAdmin = useCallback(async () => {
    try {
      const [ovRes, usrRes, eqRes] = await Promise.all([
        api.get('/admin/overview'),
        api.get('/admin/users'),
        api.get('/admin/equipment'),
      ]);
      setOverview(ovRes.data);
      setUsers(usrRes.data.users || []);
      setEquipment(eqRes.data.equipment || []);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to load admin console.');
    }
  }, []);

  useEffect(() => {
    loadAdmin();
  }, [loadAdmin]);

  const toggleUser = async (userId) => {
    setMsg('');
    setError('');
    try {
      const res = await api.patch(`/admin/users/${userId}/toggle`);
      setMsg(res.data.message);
      loadAdmin();
    } catch (err) {
      setError(err.response?.data?.error || 'Action failed.');
    }
  };

  const handleAddEquipment = async (e) => {
    e.preventDefault();
    setMsg('');
    setError('');
    try {
      const res = await api.post('/admin/equipment', {
        ...newEq,
        price: Number(newEq.price),
        discount_percent: Number(newEq.discount_percent),
        stock: Number(newEq.stock),
      });
      setMsg(res.data.message);
      setNewEq({
        name: '',
        category: 'Farming Tools',
        price: '',
        discount_percent: '10',
        sponsor_label: 'Sample Partner Offer (Demo)',
        stock: '25',
      });
      loadAdmin();
    } catch (err) {
      setError(err.response?.data?.error || 'Could not add equipment.');
    }
  };

  if (!overview) {
    return error ? <div className="alert alert-error">{error}</div> : <div className="card">Loading Admin Console...</div>;
  }

  const { stats, recent_listings, recent_bids, recent_transactions } = overview;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <ShieldCheck size={24} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('adminTitle')}</h1>
        </div>
        <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
          {t('adminSubtitle')}
        </p>
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-4">
        <StatCard title={t('totalFarmers')} value={stats.total_farmers} icon={Users} />
        <StatCard title={t('totalBuyers')} value={stats.total_buyers} icon={Users} />
        <StatCard
          title={t('activeListings')}
          value={stats.active_listings}
          subtitle={`${stats.total_listings} total listings`}
          icon={Package}
        />
        <StatCard
          title="Total Bids / Deals"
          value={`${stats.total_bids} / ${stats.completed_transactions}`}
          subtitle={`Trade Volume: ${formatINR(stats.total_trade_value)}`}
          icon={Gavel}
          highlight
        />
      </div>

      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {[
          ['users', t('userManagement')],
          ['listings', t('cropListingsTab')],
          ['bids', t('bidMonitorTab')],
          ['transactions', t('transactions')],
          ['equipment', t('equipmentManagerTab')],
        ].map(([key, label]) => (
          <button
            key={key}
            type="button"
            className={`btn btn-sm ${tab === key ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setTab(key)}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'users' && (
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>Registered Platform Users</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Role</th>
                  <th>Mobile</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td style={{ fontWeight: 600 }}>{u.name}</td>
                    <td>
                      <span className="badge badge-neutral" style={{ textTransform: 'capitalize' }}>
                        {u.role}
                      </span>
                    </td>
                    <td>{u.mobile}</td>
                    <td>
                      <span className={`badge ${u.is_active ? 'badge-green' : 'badge-red'}`}>
                        {u.is_active ? 'Active' : 'Deactivated'}
                      </span>
                    </td>
                    <td>
                      {u.role !== 'admin' && (
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => toggleUser(u.id)}
                        >
                          {u.is_active ? 'Deactivate' : 'Activate'}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'listings' && (
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>Marketplace Listings</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Crop</th>
                  <th>Farmer</th>
                  <th>Qty</th>
                  <th>Min Price</th>
                  <th>Highest Bid</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {recent_listings.map((l) => (
                  <tr key={l.id}>
                    <td>#{l.id}</td>
                    <td style={{ fontWeight: 700 }}>{l.crop_name}</td>
                    <td>{l.farmer?.name}</td>
                    <td>
                      {l.quantity} {l.unit}
                    </td>
                    <td>{formatINR(l.min_price)}</td>
                    <td>{formatINR(l.current_highest_bid)}</td>
                    <td>
                      <span className={`badge ${l.status === 'open' ? 'badge-green' : 'badge-neutral'}`}>
                        {l.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'bids' && (
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>Recent Platform Bids</h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Crop</th>
                  <th>Buyer</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {recent_bids.map((b) => (
                  <tr key={b.id}>
                    <td style={{ fontWeight: 600 }}>{b.crop_name}</td>
                    <td>{b.buyer?.business_name || b.buyer?.name}</td>
                    <td style={{ fontWeight: 700 }}>{formatINR(b.amount)}</td>
                    <td>
                      <span className="badge badge-neutral">{b.status}</span>
                    </td>
                    <td style={{ fontSize: 12 }}>{formatDateTime(b.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'transactions' && (
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>
            <Receipt size={17} style={{ display: 'inline', marginRight: 6 }} />
            Platform Transactions
          </h3>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Reference</th>
                  <th>Crop</th>
                  <th>Farmer</th>
                  <th>Buyer</th>
                  <th>Total</th>
                  <th>Payment</th>
                </tr>
              </thead>
              <tbody>
                {recent_transactions.map((t) => (
                  <tr key={t.id}>
                    <td style={{ fontWeight: 700 }}>{t.reference_code}</td>
                    <td>{t.crop_name}</td>
                    <td>{t.farmer_name}</td>
                    <td>{t.buyer_business}</td>
                    <td style={{ fontWeight: 700 }}>{formatINR(t.total_amount)}</td>
                    <td>
                      <span className={`badge ${t.payment_status === 'paid' ? 'badge-green' : 'badge-gold'}`}>
                        {t.payment_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'equipment' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div className="card">
            <h3 style={{ marginBottom: 12 }}>
              <PlusCircle size={17} style={{ display: 'inline', marginRight: 6 }} />
              Add Equipment Product
            </h3>
            <form onSubmit={handleAddEquipment} className="grid-3" style={{ alignItems: 'end' }}>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Product Name</label>
                <input
                  type="text"
                  className="form-input"
                  value={newEq.name}
                  onChange={(e) => setNewEq({ ...newEq, name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Category</label>
                <select
                  className="form-select"
                  value={newEq.category}
                  onChange={(e) => setNewEq({ ...newEq, category: e.target.value })}
                >
                  <option value="Seeds">Seeds</option>
                  <option value="Fertilizers">Fertilizers</option>
                  <option value="Farming Tools">Farming Tools</option>
                  <option value="Irrigation Equipment">Irrigation Equipment</option>
                  <option value="Sprayers">Sprayers</option>
                  <option value="Tractors & Accessories">Tractors & Accessories</option>
                  <option value="Harvesting Equipment">Harvesting Equipment</option>
                </select>
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Price (₹)</label>
                <input
                  type="number"
                  className="form-input"
                  value={newEq.price}
                  onChange={(e) => setNewEq({ ...newEq, price: e.target.value })}
                  required
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Discount %</label>
                <input
                  type="number"
                  className="form-input"
                  value={newEq.discount_percent}
                  onChange={(e) => setNewEq({ ...newEq, discount_percent: e.target.value })}
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Stock</label>
                <input
                  type="number"
                  className="form-input"
                  value={newEq.stock}
                  onChange={(e) => setNewEq({ ...newEq, stock: e.target.value })}
                />
              </div>
              <button type="submit" className="btn btn-primary">
                Add Equipment
              </button>
            </form>
          </div>

          <div className="card">
            <h3 style={{ marginBottom: 12 }}>Equipment Catalog ({equipment.length})</h3>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Category</th>
                    <th>Price</th>
                    <th>Discount</th>
                    <th>Stock</th>
                  </tr>
                </thead>
                <tbody>
                  {equipment.map((e) => (
                    <tr key={e.id}>
                      <td style={{ fontWeight: 600 }}>{e.name}</td>
                      <td>{e.category}</td>
                      <td>{formatINR(e.price)}</td>
                      <td>{e.discount_percent}%</td>
                      <td>{e.stock}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
