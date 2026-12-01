import React, { useEffect, useState, useCallback } from 'react';
import { Wrench, ShoppingCart, Award, Scale, CheckCircle2, Trash2 } from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatINR, formatDateTime } from '../utils/formatCurrency';

const CATEGORIES = [
  'All',
  'Seeds',
  'Fertilizers',
  'Farming Tools',
  'Irrigation Equipment',
  'Sprayers',
  'Tractors & Accessories',
  'Harvesting Equipment',
];

export default function EquipmentMarketplace() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [items, setItems] = useState([]);
  const [orders, setOrders] = useState([]);
  const [availablePoints, setAvailablePoints] = useState(0);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('All');
  const [compareList, setCompareList] = useState([]);
  const [cart, setCart] = useState([]);
  const [pointsToUse, setPointsToUse] = useState(0);
  const [shippingAddress, setShippingAddress] = useState('');
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const loadData = useCallback(async () => {
    try {
      const params = new URLSearchParams();
      if (search) params.set('search', search);
      if (category !== 'All') params.set('category', category);
      const eqRes = await api.get(`/equipment?${params.toString()}`);
      setItems(eqRes.data.equipment || []);

      if (user) {
        const ordRes = await api.get('/equipment/orders');
        setOrders(ordRes.data.orders || []);
        if (user.role === 'farmer') {
          const rwRes = await api.get('/rewards');
          setAvailablePoints(rwRes.data.account?.available_points || 0);
        }
      }
    } catch {
      // ignore
    }
  }, [search, category, user]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const addToCart = (eq) => {
    setCart((prev) => {
      const existing = prev.find((c) => c.equipment.id === eq.id);
      if (existing) {
        return prev.map((c) => (c.equipment.id === eq.id ? { ...c, qty: c.qty + 1 } : c));
      }
      return [...prev, { equipment: eq, qty: 1 }];
    });
    setMsg(`Added "${eq.name}" to cart.`);
  };

  const removeFromCart = (eqId) => {
    setCart((prev) => prev.filter((c) => c.equipment.id !== eqId));
  };

  const toggleCompare = (eq) => {
    setCompareList((prev) => {
      if (prev.some((p) => p.id === eq.id)) return prev.filter((p) => p.id !== eq.id);
      if (prev.length >= 3) return [...prev.slice(1), eq];
      return [...prev, eq];
    });
  };

  const cartSubtotal = cart.reduce((acc, c) => acc + c.equipment.discounted_price * c.qty, 0);
  const maxCartPoints = cart.reduce(
    (acc, c) => acc + (c.equipment.reward_eligible ? c.equipment.max_reward_discount_points * c.qty : 0),
    0
  );
  const usablePoints = Math.min(availablePoints, maxCartPoints, Number(pointsToUse || 0));
  const finalCheckoutTotal = Math.max(0, cartSubtotal - usablePoints);

  const handleCheckout = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    try {
      const res = await api.post('/equipment/orders', {
        items: cart.map((c) => ({ equipment_id: c.equipment.id, qty: c.qty })),
        reward_points_used: user?.role === 'farmer' ? usablePoints : 0,
        shipping_address: shippingAddress,
      });
      setMsg(res.data.message);
      setCart([]);
      setPointsToUse(0);
      loadData();
    } catch (err) {
      setError(err.response?.data?.error || 'Could not place equipment order.');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Wrench size={22} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('equipmentTitle')}</h1>
        </div>
        <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
          {t('equipmentSubtitle')}
        </p>
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {/* Search & Category Filter */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        <div className="grid-2">
          <input
            type="text"
            className="form-input"
            placeholder="Search equipment, seeds, fertilizers..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            className="form-select"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Product Comparison Table */}
      {compareList.length > 0 && (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <h3 style={{ margin: 0 }}>
              <Scale size={17} style={{ display: 'inline', marginRight: 6 }} />
              Product Comparison ({compareList.length}/3)
            </h3>
            <button type="button" className="btn btn-secondary btn-sm" onClick={() => setCompareList([])}>
              Clear Comparison
            </button>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Category</th>
                  <th>MRP</th>
                  <th>Offer Price</th>
                  <th>Max Reward Pts</th>
                  <th>Stock</th>
                </tr>
              </thead>
              <tbody>
                {compareList.map((item) => (
                  <tr key={item.id}>
                    <td style={{ fontWeight: 700 }}>{item.name}</td>
                    <td>{item.category}</td>
                    <td>{formatINR(item.price)}</td>
                    <td style={{ color: 'var(--accent-primary)', fontWeight: 700 }}>
                      {formatINR(item.discounted_price)} ({item.discount_percent}% off)
                    </td>
                    <td>{item.reward_eligible ? `${item.max_reward_discount_points} pts` : 'No'}</td>
                    <td>{item.stock} units</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Product Grid */}
      <div className="grid-3">
        {items.map((eq) => (
          <div key={eq.id} className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: 12 }}>
            <div>
              <img
                src={eq.image_url || '/images/eq-tools.svg'}
                alt={eq.name}
                style={{ width: '100%', height: 150, objectFit: 'cover', borderRadius: 10, marginBottom: 12 }}
              />
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 6, flexWrap: 'wrap', marginBottom: 6 }}>
                <span className="badge badge-neutral">{eq.category}</span>
                {eq.discount_percent > 0 && (
                  <span className="badge badge-gold">{eq.discount_percent}% Demo Offer</span>
                )}
              </div>
              <h3 style={{ marginBottom: 4 }}>{eq.name}</h3>
              <div style={{ fontSize: 12, color: 'var(--accent-primary)', fontWeight: 600, marginBottom: 6 }}>
                {eq.sponsor_label}
              </div>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', margin: '0 0 10px' }}>
                {eq.description}
              </p>
            </div>

            <div>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: 8, marginBottom: 8 }}>
                <span style={{ fontSize: 20, fontWeight: 800, color: 'var(--accent-primary)' }}>
                  {formatINR(eq.discounted_price)}
                </span>
                {eq.discount_percent > 0 && (
                  <span style={{ fontSize: 13, textDecoration: 'line-through', color: 'var(--text-secondary)' }}>
                    {formatINR(eq.price)}
                  </span>
                )}
              </div>
              {eq.reward_eligible && (
                <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 10 }}>
                  <Award size={13} style={{ display: 'inline', marginRight: 4 }} color="var(--accent-gold)" />
                  Redeem up to {eq.max_reward_discount_points} farmer points
                </div>
              )}
              <div style={{ display: 'flex', gap: 8 }}>
                <button type="button" className="btn btn-primary btn-sm" onClick={() => addToCart(eq)} style={{ flex: 1 }}>
                  <ShoppingCart size={14} /> {t('addToCart')}
                </button>
                <button type="button" className="btn btn-secondary btn-sm" onClick={() => toggleCompare(eq)}>
                  {t('compareBtn')}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Cart & Checkout */}
      {cart.length > 0 && (
        <div className="card">
          <h2 style={{ marginBottom: 12 }}>Order Summary & Simulated Checkout</h2>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 16 }}>
            {cart.map((c) => (
              <div
                key={c.equipment.id}
                className="surface-box"
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
              >
                <div>
                  <strong>{c.equipment.name}</strong> × {c.qty}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <strong>{formatINR(c.equipment.discounted_price * c.qty)}</strong>
                  <button
                    type="button"
                    className="btn btn-secondary btn-sm"
                    onClick={() => removeFromCart(c.equipment.id)}
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={handleCheckout} className="grid-2">
            <div>
              {user?.role === 'farmer' && (
                <div className="form-group">
                  <label className="form-label">
                    Redeem Reward Points (Available: {availablePoints} pts • Cart Cap: {maxCartPoints} pts)
                  </label>
                  <input
                    type="number"
                    min="0"
                    max={Math.min(availablePoints, maxCartPoints)}
                    className="form-input"
                    value={pointsToUse}
                    onChange={(e) => setPointsToUse(e.target.value)}
                  />
                </div>
              )}
              <div className="form-group">
                <label className="form-label">Delivery Address</label>
                <input
                  type="text"
                  className="form-input"
                  placeholder="Village / District / State (defaults to profile address)"
                  value={shippingAddress}
                  onChange={(e) => setShippingAddress(e.target.value)}
                />
              </div>
            </div>

            <div className="surface-box" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
              <div style={{ display: 'grid', gap: 6, fontSize: 14 }}>
                <div>Offer Subtotal: {formatINR(cartSubtotal)}</div>
                <div>Reward Discount: -{formatINR(usablePoints)}</div>
                <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)' }}>
                  Payable Total (Demo): {formatINR(finalCheckoutTotal)}
                </div>
              </div>
              <button type="submit" className="btn btn-primary" style={{ marginTop: 12 }} disabled={!user}>
                <CheckCircle2 size={16} /> {user ? 'Place Demo Equipment Order' : 'Sign In to Checkout'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Order History & Tracking */}
      {user && (
        <div className="card">
          <h3 style={{ marginBottom: 12 }}>My Equipment Orders & Tracking</h3>
          {!orders.length ? (
            <div className="surface-box">No equipment orders placed yet.</div>
          ) : (
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Order Code</th>
                    <th>Items</th>
                    <th>Points Redeemed</th>
                    <th>Final Amount</th>
                    <th>Status</th>
                    <th>Date</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((ord) => (
                    <tr key={ord.id}>
                      <td style={{ fontWeight: 700 }}>{ord.order_code}</td>
                      <td>{ord.items.map((i) => `${i.name} (×${i.qty})`).join(', ')}</td>
                      <td>{ord.reward_points_used} pts</td>
                      <td style={{ fontWeight: 700 }}>{formatINR(ord.final_amount)}</td>
                      <td>
                        <span className="badge badge-green">{ord.status}</span>
                      </td>
                      <td style={{ fontSize: 12 }}>{formatDateTime(ord.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
