import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Wallet, Gavel, CheckCircle2, ShoppingBag, Store, Wrench, Bell } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatINR } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';
import BidTable from '../components/BidTable';
import CropCard from '../components/CropCard';

export default function BuyerDashboard() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get('/buyers/dashboard')
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.error || 'Failed to load buyer dashboard.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="card">Loading Buyer Dashboard...</div>;
  if (!data) return <div className="alert alert-error">{error}</div>;

  const { buyer, stats, bids, transactions = [], recommended_crops, notifications } = data;
  const bp = buyer.profile || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
        <div>
          <span className="badge badge-green" style={{ marginBottom: 6 }}>
            Verified Buyer • {bp.buyer_type || 'Trader'}
          </span>
          <h1>
            {t('welcome')}, {buyer.name}
          </h1>
          <div style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
            {bp.business_name} • {bp.location}
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
          <Link to="/marketplace" className="btn btn-primary">
            <Store size={16} /> {t('browseCrops')}
          </Link>
          <Link to="/wallet" className="btn btn-gold">
            <Wallet size={16} /> {t('addWalletFunds')}
          </Link>
          <Link to="/transactions" className="btn btn-secondary">
            {t('transactions')}
          </Link>
          <Link to="/equipment" className="btn btn-secondary">
            <Wrench size={16} /> {t('equipmentStore')}
          </Link>
        </div>
      </div>

      {stats.low_balance_warning && (
        <div className="disclaimer-banner">
          Low Demo Wallet Balance ({formatINR(stats.wallet_balance)}). Top up in{' '}
          <Link to="/wallet" style={{ color: 'var(--accent-primary)', fontWeight: 700 }}>
            Buyer Wallet
          </Link>{' '}
          when ready to settle accepted bids.
        </div>
      )}

      <div className="grid-4">
        <StatCard
          title={t('walletBalance')}
          value={formatINR(stats.wallet_balance)}
          subtitle={t('walletTitle')}
          icon={Wallet}
          highlight
        />
        <StatCard
          title={t('activeCompetingBids')}
          value={stats.active_bids_count}
          subtitle={t('liveBidding')}
          icon={Gavel}
        />
        <StatCard
          title={t('acceptedBids')}
          value={stats.accepted_bids_count}
          subtitle={t('completedDeals')}
          icon={CheckCircle2}
        />
        <StatCard
          title={t('purchasesOrders')}
          value={stats.purchase_count}
          subtitle={t('transactions')}
          icon={ShoppingBag}
        />
      </div>

      <div className="card">
        <h2 style={{ marginBottom: 12 }}>{t('myRecentBids')}</h2>
        <BidTable bids={bids} showCrop />
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 8 }}>
          <h2 style={{ margin: 0 }}>{t('purchaseHistoryTitle')}</h2>
          <Link to="/transactions" className="btn btn-secondary btn-sm">
            {t('openFullTransactions')}
          </Link>
        </div>
        {!transactions.length ? (
          <div className="surface-box">{t('noTransactionsYet')}</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{t('referenceCol')}</th>
                  <th>{t('cropCol')}</th>
                  <th>{t('farmerCol')}</th>
                  <th>{t('totalCol')}</th>
                  <th>{t('paymentCol')}</th>
                  <th>{t('actionsCol')}</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((txn) => (
                  <tr key={txn.id}>
                    <td style={{ fontWeight: 700 }}>{txn.reference_code}</td>
                    <td>
                      {txn.crop_name} ({txn.quantity} {txn.unit})
                    </td>
                    <td>{txn.farmer_name}</td>
                    <td style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>
                      {formatINR(txn.total_amount)}
                    </td>
                    <td>
                      <span className={`badge ${txn.payment_status === 'paid' ? 'badge-green' : 'badge-gold'}`}>
                        {txn.payment_status}
                      </span>
                    </td>
                    <td>
                      <Link to="/transactions" className="btn btn-primary btn-sm">
                        {txn.payment_status === 'pending' ? t('payViaWalletBtn') : t('receiptBtn')}
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <h2 style={{ margin: 0 }}>{t('recommendedCrops')}</h2>
          <Link to="/marketplace" className="btn btn-secondary btn-sm">
            {t('exploreFullMarketplace')}
          </Link>
        </div>
        <div className="grid-2">
          {recommended_crops.map((listing) => (
            <CropCard key={listing.id} listing={listing} />
          ))}
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
          <Bell size={17} color="var(--accent-primary)" />
          <h3 style={{ margin: 0 }}>Recent Notifications</h3>
        </div>
        {!notifications.length ? (
          <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>No recent notifications.</div>
        ) : (
          <div className="grid-2">
            {notifications.slice(0, 4).map((n) => (
              <div key={n.id} className="surface-box" style={{ padding: 12 }}>
                <div style={{ fontWeight: 700, fontSize: 13 }}>{n.title}</div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{n.message}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
