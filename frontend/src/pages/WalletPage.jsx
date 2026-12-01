import React, { useEffect, useState, useCallback } from 'react';
import { Wallet, PlusCircle, AlertTriangle } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatINR, formatDateTime } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';

export default function WalletPage() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [amount, setAmount] = useState('10000');
  const [method, setMethod] = useState('Simulated UPI Sandbox');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const loadWallet = useCallback(async () => {
    try {
      const res = await api.get('/wallet');
      setData(res.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Could not load buyer wallet.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadWallet();
  }, [loadWallet]);

  const handleAddFunds = async (e) => {
    e.preventDefault();
    setError('');
    setMsg('');
    setSubmitting(true);
    try {
      const res = await api.post('/wallet/add-funds', {
        amount: Number(amount),
        payment_method: method,
        idempotency_key: `topup_${Date.now()}_${amount}`,
      });
      setMsg(res.data.message);
      loadWallet();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to add demo funds.');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="card">Loading Buyer Wallet...</div>;
  if (!data) return <div className="alert alert-error">{error}</div>;

  const { wallet, low_balance, transactions, disclaimer } = data;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Wallet size={24} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('walletTitle')}</h1>
        </div>
        <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
          {disclaimer}
        </p>
      </div>

      {low_balance && (
        <div className="disclaimer-banner" style={{ marginBottom: 0 }}>
          <AlertTriangle size={15} style={{ display: 'inline', marginRight: 6 }} />
          Low wallet balance ({formatINR(wallet.balance)}). Add demo funds before settling accepted bids.
        </div>
      )}

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-2">
        <StatCard
          title={t('availableDemoBalance')}
          value={formatINR(wallet.balance)}
          subtitle="Currency: INR • Simulated Sandbox Wallet"
          icon={Wallet}
          highlight
        />

        <div className="card">
          <h3 style={{ marginBottom: 12 }}>
            <PlusCircle size={17} style={{ display: 'inline', marginRight: 6 }} />
            {t('addSimulatedFunds')}
          </h3>
          <form onSubmit={handleAddFunds} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div className="grid-2">
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Amount (₹100 – ₹5,00,000)</label>
                <input
                  type="number"
                  min="100"
                  max="500000"
                  className="form-input"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  required
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Sandbox Payment Method</label>
                <select
                  className="form-select"
                  value={method}
                  onChange={(e) => setMethod(e.target.value)}
                >
                  <option value="Simulated UPI Sandbox">Simulated UPI Sandbox</option>
                  <option value="Simulated NetBanking Sandbox">Simulated NetBanking Sandbox</option>
                  <option value="Simulated RuPay/Card Sandbox">Simulated Card Sandbox</option>
                </select>
              </div>
            </div>
            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? t('loadingText') : t('addDemoFundsBtn')}
            </button>
          </form>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: 12 }}>{t('walletLedgerTitle')}</h3>
        {!transactions.length ? (
          <div className="surface-box">No wallet transactions recorded yet.</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Reference</th>
                  <th>Type</th>
                  <th>Amount</th>
                  <th>Balance After</th>
                  <th>Method</th>
                  <th>Description</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((tx) => (
                  <tr key={tx.id}>
                    <td style={{ fontWeight: 700 }}>{tx.reference_code}</td>
                    <td>
                      <span
                        className={`badge ${
                          tx.tx_type === 'credit'
                            ? 'badge-green'
                            : tx.tx_type === 'refund'
                              ? 'badge-gold'
                              : 'badge-red'
                        }`}
                      >
                        {tx.tx_type.toUpperCase()}
                      </span>
                    </td>
                    <td style={{ fontWeight: 700 }}>
                      {tx.tx_type === 'debit' ? '-' : '+'}
                      {formatINR(tx.amount)}
                    </td>
                    <td>{formatINR(tx.balance_after)}</td>
                    <td style={{ fontSize: 12 }}>{tx.payment_method}</td>
                    <td>{tx.description}</td>
                    <td style={{ fontSize: 12 }}>{formatDateTime(tx.created_at)}</td>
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
