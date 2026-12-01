import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Award, ShoppingBag, ShieldCheck } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatDateTime } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';

export default function RewardsPage() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get('/rewards')
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.error || 'Could not load reward points.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="card">Loading Farmer Rewards...</div>;
  if (error || !data) return <div className="alert alert-error">{error}</div>;

  const { account, rules, history } = data;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div
        className="card"
        style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12, alignItems: 'center' }}
      >
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Award size={24} color="var(--accent-gold)" />
            <h1 style={{ margin: 0 }}>{t('rewardsTitle')}</h1>
          </div>
          <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
            {account.credit_note}
          </p>
        </div>
        <Link to="/equipment" className="btn btn-primary">
          <ShoppingBag size={16} /> {t('redeemInStore')}
        </Link>
      </div>

      <div className="grid-3">
        <StatCard
          title={t('availablePoints')}
          value={`${account.available_points} pts`}
          subtitle={`Worth up to ₹${account.available_points * (rules.point_value_inr || 1)} in equipment discounts`}
          icon={Award}
          highlight
        />
        <StatCard
          title={t('totalEarned')}
          value={`${account.total_earned} pts`}
          subtitle="Auto-credited on verified platform actions"
          icon={ShieldCheck}
        />
        <StatCard
          title={t('totalRedeemed')}
          value={`${account.total_redeemed} pts`}
          subtitle="Applied on agricultural tools & inputs"
          icon={ShoppingBag}
        />
      </div>

      <div className="card">
        <h3 style={{ marginBottom: 10 }}>Prototype Reward Earning Rules</h3>
        <div className="grid-3">
          <div className="surface-box">
            <strong>Complete Registration & Profile</strong>
            <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)', marginTop: 4 }}>
              +{rules.profile_complete} pts
            </div>
          </div>
          <div className="surface-box">
            <strong>Publish Valid Crop Listing</strong>
            <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)', marginTop: 4 }}>
              +{rules.create_listing} pts
            </div>
          </div>
          <div className="surface-box">
            <strong>Complete Direct Trade</strong>
            <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)', marginTop: 4 }}>
              +{rules.completed_transaction} pts
            </div>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: 12 }}>{t('rewardLedger')}</h3>
        {!history.length ? (
          <div className="surface-box">No reward transactions yet.</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Points</th>
                  <th>Reason</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {history.map((tx) => (
                  <tr key={tx.id}>
                    <td>
                      <span className={`badge ${tx.tx_type === 'earn' ? 'badge-green' : 'badge-gold'}`}>
                        {tx.tx_type.toUpperCase()}
                      </span>
                    </td>
                    <td style={{ fontWeight: 700 }}>
                      {tx.tx_type === 'earn' ? `+${tx.points}` : `-${tx.points}`} pts
                    </td>
                    <td>{tx.reason}</td>
                    <td style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      {formatDateTime(tx.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
