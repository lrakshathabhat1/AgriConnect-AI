import React, { useEffect, useState, useCallback } from 'react';
import { Link } from 'react-router-dom';
import {
  Package,
  Gavel,
  TrendingUp,
  CheckCircle2,
  Award,
  PlusCircle,
  Bot,
  Bell,
} from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import { formatINR } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';
import BidTable from '../components/BidTable';

export default function FarmerDashboard() {
  const { t } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionMsg, setActionMsg] = useState('');
  const [error, setError] = useState('');
  const [busyBidId, setBusyBidId] = useState(null);

  const loadDashboard = useCallback(async () => {
    try {
      const res = await api.get('/farmers/dashboard');
      setData(res.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to load farmer dashboard.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const handleAcceptBid = async (bidId) => {
    setError('');
    setActionMsg('');
    setBusyBidId(bidId);
    try {
      const res = await api.post(`/bidding/${bidId}/accept`);
      setActionMsg(res.data.message);
      loadDashboard();
    } catch (err) {
      setError(err.response?.data?.error || 'Could not accept bid.');
    } finally {
      setBusyBidId(null);
    }
  };

  const handleRejectBid = async (bidId) => {
    setError('');
    setActionMsg('');
    setBusyBidId(bidId);
    try {
      const res = await api.post(`/bidding/${bidId}/reject`);
      setActionMsg(res.data.message);
      loadDashboard();
    } catch (err) {
      setError(err.response?.data?.error || 'Could not reject bid.');
    } finally {
      setBusyBidId(null);
    }
  };

  if (loading) return <div className="card">Loading Farmer Dashboard...</div>;
  if (!data) return <div className="alert alert-error">{error || 'Unable to load dashboard.'}</div>;

  const { farmer, stats, listings, recent_bids, recent_transactions = [], notifications, market_highlights } = data;
  const fp = farmer.profile || {};

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
      {/* Header */}
      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
        <div>
          <span className="badge badge-green" style={{ marginBottom: 6 }}>
            Free Farmer Account • {fp.farmer_type || 'Farmer'}
          </span>
          <h1>
            {t('welcome')}, {farmer.name}
          </h1>
          <div style={{ fontSize: 14, color: 'var(--text-secondary)' }}>
            {fp.village ? `${fp.village}, ` : ''}
            {fp.district}, {fp.state} • Main Crops: {fp.main_crops || 'Not specified'}
          </div>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
          <Link to="/farmer/create-listing" className="btn btn-primary">
            <PlusCircle size={16} /> {t('addNewCrop')}
          </Link>
          <Link to="/intelligence" className="btn btn-secondary">
            <TrendingUp size={16} /> {t('marketIntelligence')}
          </Link>
          <Link to="/assistant" className="btn btn-secondary">
            <Bot size={16} /> {t('aiAssistant')}
          </Link>
          <Link to="/rewards" className="btn btn-gold">
            <Award size={16} /> {stats.available_reward_points} Pts
          </Link>
        </div>
      </div>

      {actionMsg && <div className="alert alert-success">{actionMsg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {/* Stats */}
      <div className="grid-4">
        <StatCard
          title={t('activeListings')}
          value={stats.active_listings}
          subtitle={`${stats.total_listings} total lots listed`}
          icon={Package}
        />
        <StatCard
          title={t('bidsReceived')}
          value={stats.total_bids_received}
          subtitle="Across your crop listings"
          icon={Gavel}
        />
        <StatCard
          title={t('highestBid')}
          value={formatINR(stats.highest_current_bid)}
          subtitle="Top open offer per unit"
          icon={TrendingUp}
        />
        <StatCard
          title={t('rewardPoints')}
          value={`${stats.available_reward_points} pts`}
          subtitle={`${stats.completed_transactions} completed trade(s)`}
          icon={Award}
          highlight
        />
      </div>

      {/* Recent Bids Table */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14, flexWrap: 'wrap', gap: 10 }}>
          <div>
            <h2 style={{ margin: 0 }}>{t('recentBidsReceived')}</h2>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
              {t('farmerBidControlNote')}
            </div>
          </div>
          <Link to="/transactions" className="btn btn-secondary btn-sm">
            <CheckCircle2 size={15} /> {t('viewTransactions')}
          </Link>
        </div>
        <BidTable
          bids={recent_bids}
          showCrop
          canManage
          listingOpen
          onAccept={handleAcceptBid}
          onReject={handleRejectBid}
          busyBidId={busyBidId}
        />
      </div>

      {/* My Listings + Market Highlights & Notifications */}
      <div className="grid-2">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <h3 style={{ margin: 0 }}>{t('myCropListings')}</h3>
            <Link to="/farmer/create-listing" className="btn btn-primary btn-sm">
              {t('newLotBtn')}
            </Link>
          </div>
          {!listings.length ? (
            <div className="surface-box">{t('noListingsYet')}</div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {listings.map((item) => (
                <div
                  key={item.id}
                  className="surface-box"
                  style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}
                >
                  <div>
                    <div style={{ fontWeight: 700 }}>
                      {item.crop_name} ({item.quantity} {item.unit})
                    </div>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      Min: {formatINR(item.min_price)} • Highest: {formatINR(item.current_highest_bid)} • {item.bid_count} bids
                    </div>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                    <span className={`badge ${item.status === 'open' ? 'badge-green' : 'badge-neutral'}`}>
                      {item.status}
                    </span>
                    <Link to={`/bidding/${item.id}`} className="btn btn-secondary btn-sm">
                      Bid Room
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div className="card">
            <h3 style={{ marginBottom: 10 }}>{t('marketHighlightsTitle')}</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 8 }}>
              {market_highlights.map((m) => (
                <div key={m.crop_name} className="surface-box" style={{ padding: 10 }}>
                  <div style={{ fontWeight: 700, fontSize: 14 }}>{m.crop_name}</div>
                  <div style={{ fontSize: 15, fontWeight: 800, color: 'var(--accent-primary)' }}>
                    {formatINR(m.average_price)}/{m.unit}
                  </div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                    Top: {m.best_district} ({formatINR(m.max_market_price)})
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
              <h3 style={{ margin: 0 }}>{t('recentTransactionsTitle')}</h3>
              <Link to="/transactions" className="btn btn-secondary btn-sm">
                {t('viewBtn')}
              </Link>
            </div>
            {!recent_transactions.length ? (
              <div className="surface-box" style={{ fontSize: 13 }}>{t('noDealsYet')}</div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {recent_transactions.map((txn) => (
                  <div key={txn.id} className="surface-box" style={{ padding: 10, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: 13 }}>
                        {txn.crop_name} ({txn.reference_code})
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                        Buyer: {txn.buyer_business || txn.buyer_name} • {formatINR(txn.total_amount)}
                      </div>
                    </div>
                    <span className={`badge ${txn.payment_status === 'paid' ? 'badge-green' : 'badge-gold'}`}>
                      {txn.payment_status}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="card">
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10 }}>
              <Bell size={17} color="var(--accent-primary)" />
              <h3 style={{ margin: 0 }}>{t('recentNotificationsTitle')}</h3>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {notifications.slice(0, 4).map((n) => (
                <div key={n.id} className="surface-box" style={{ padding: 10 }}>
                  <div style={{ fontWeight: 700, fontSize: 13 }}>{n.title}</div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{n.message}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
