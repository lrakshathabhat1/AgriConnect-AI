import React, { useEffect, useState, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Gavel, Radio, ShieldCheck, ArrowLeft, RefreshCw, CheckCircle2 } from 'lucide-react';
import api from '../services/api';
import { getSocket } from '../services/socket';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatINR } from '../utils/formatCurrency';
import BidTable from '../components/BidTable';

export default function BiddingPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const { t } = useLanguage();

  const [listing, setListing] = useState(null);
  const [bids, setBids] = useState([]);
  const [loading, setLoading] = useState(true);
  const [socketConnected, setSocketConnected] = useState(false);

  const [bidAmount, setBidAmount] = useState('');
  const [bidQuantity, setBidQuantity] = useState('');
  const [deliveryNotes, setDeliveryNotes] = useState('Direct farm-gate pickup within 48 hours');

  const [submitting, setSubmitting] = useState(false);
  const [busyBidId, setBusyBidId] = useState(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const loadBids = useCallback(async () => {
    try {
      const res = await api.get(`/bidding/listing/${id}`);
      const l = res.data.listing;
      setListing(l);
      setBids(res.data.bids || []);
      setBidQuantity((prev) => prev || String(l.quantity));
      setBidAmount((prev) => {
        if (prev) return prev;
        const suggested = l.current_highest_bid > 0 ? l.current_highest_bid + 50 : l.min_price;
        return String(suggested);
      });
    } catch (err) {
      setError(err.response?.data?.error || 'Could not load bidding room.');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    loadBids();
  }, [loadBids]);

  // Real-time Socket.IO room + polling fallback
  useEffect(() => {
    const socket = getSocket();
    setSocketConnected(socket.connected);

    const onConnect = () => {
      setSocketConnected(true);
      socket.emit('join_listing', { listing_id: id });
    };
    const onDisconnect = () => setSocketConnected(false);
    const onBidEvent = () => loadBids();

    socket.on('connect', onConnect);
    socket.on('disconnect', onDisconnect);
    socket.on('bid_placed', onBidEvent);
    socket.on('bid_accepted', onBidEvent);
    socket.on('bid_rejected', onBidEvent);

    if (socket.connected) {
      socket.emit('join_listing', { listing_id: id });
    }

    const pollInterval = setInterval(loadBids, 8000);

    return () => {
      socket.emit('leave_listing', { listing_id: id });
      socket.off('connect', onConnect);
      socket.off('disconnect', onDisconnect);
      socket.off('bid_placed', onBidEvent);
      socket.off('bid_accepted', onBidEvent);
      socket.off('bid_rejected', onBidEvent);
      clearInterval(pollInterval);
    };
  }, [id, loadBids]);

  const handlePlaceBid = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setSubmitting(true);
    try {
      const idempotencyKey = `bid_${id}_${user?.id}_${bidAmount}_${Date.now()}`;
      const res = await api.post('/bidding/place', {
        listing_id: Number(id),
        amount: Number(bidAmount),
        quantity: Number(bidQuantity),
        delivery_notes: deliveryNotes,
        idempotency_key: idempotencyKey,
      });
      setMessage(res.data.message);
      setBidAmount(String(Number(bidAmount) + 50));
      loadBids();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to place bid.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleAccept = async (bidId) => {
    setError('');
    setMessage('');
    setBusyBidId(bidId);
    try {
      const res = await api.post(`/bidding/${bidId}/accept`);
      setMessage(res.data.message);
      loadBids();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to accept bid.');
    } finally {
      setBusyBidId(null);
    }
  };

  const handleReject = async (bidId) => {
    setError('');
    setMessage('');
    setBusyBidId(bidId);
    try {
      const res = await api.post(`/bidding/${bidId}/reject`);
      setMessage(res.data.message);
      loadBids();
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to reject bid.');
    } finally {
      setBusyBidId(null);
    }
  };

  if (loading) return <div className="card">Connecting to Live Bidding Room...</div>;
  if (!listing) return <div className="alert alert-error">{error || 'Listing not found.'}</div>;

  const isOwnerFarmer = user?.role === 'farmer' && user?.id === listing.farmer_id;
  const isBuyer = user?.role === 'buyer';
  const listingOpen = listing.status === 'open';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
        <Link to="/marketplace" className="btn btn-secondary btn-sm">
          <ArrowLeft size={15} /> {t('backToMarketplace')}
        </Link>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span className={`badge ${socketConnected ? 'badge-green' : 'badge-gold'}`}>
            <Radio size={13} /> {socketConnected ? t('socketLiveActive') : t('pollingActive')}
          </span>
          <button type="button" onClick={loadBids} className="btn btn-secondary btn-sm">
            <RefreshCw size={14} /> {t('refreshBtn')}
          </button>
        </div>
      </div>

      {/* Ticker Header */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 14 }}>
          <div>
            <div style={{ display: 'flex', gap: 8, marginBottom: 6 }}>
              <span className={`badge ${listingOpen ? 'badge-green' : 'badge-neutral'}`}>
                {listingOpen ? t('openMarketBadge') : t('closedDealBadge')}
              </span>
              <span className="badge badge-gold">{listing.quality_grade}</span>
            </div>
            <h1 style={{ margin: 0 }}>
              {listing.crop_name} — {listing.quantity} {listing.unit}
            </h1>
            <div style={{ fontSize: 14, color: 'var(--text-secondary)', marginTop: 4 }}>
              Seller: <strong>{listing.farmer?.name}</strong> • {listing.district}, {listing.state} •{' '}
              Harvest: {listing.harvest_date}
            </div>
          </div>

          <div className="grid-3" style={{ gap: 12, flex: '1 1 280px' }}>
            <div className="surface-box" style={{ padding: 12 }}>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Minimum Price</div>
              <div style={{ fontSize: 18, fontWeight: 700 }}>{formatINR(listing.min_price)}</div>
            </div>
            <div className="surface-box" style={{ padding: 12 }}>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Highest Bid</div>
              <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--accent-primary)' }}>
                {listing.current_highest_bid > 0 ? formatINR(listing.current_highest_bid) : '—'}
              </div>
            </div>
            <div className="surface-box" style={{ padding: 12 }}>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Total Bids</div>
              <div style={{ fontSize: 20, fontWeight: 800 }}>{listing.bid_count}</div>
            </div>
          </div>
        </div>
      </div>

      {message && <div className="alert alert-success">{message}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {!listingOpen && (
        <div className="alert alert-info" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <CheckCircle2 size={18} color="var(--accent-primary)" />
          <span>
            <strong>Bidding Closed:</strong> The farmer accepted the winning bid. View settlement status in{' '}
            <Link to="/transactions" style={{ color: 'var(--accent-primary)', fontWeight: 700 }}>
              Transactions
            </Link>
            .
          </span>
        </div>
      )}

      {/* Buyer Bid Form */}
      {isBuyer && listingOpen && (
        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
            <Gavel size={19} color="var(--accent-primary)" />
            <h3 style={{ margin: 0 }}>{t('placeOrIncreaseBid')}</h3>
          </div>
          <form onSubmit={handlePlaceBid} className="grid-4" style={{ alignItems: 'end' }}>
            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">{t('bidAmountLabel')} (₹/{listing.unit}) *</label>
              <input
                type="number"
                step="1"
                className="form-input"
                value={bidAmount}
                onChange={(e) => setBidAmount(e.target.value)}
                required
              />
            </div>

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">{t('quantityLabel')} ({listing.unit}) *</label>
              <input
                type="number"
                step="0.1"
                max={listing.quantity}
                min="0.1"
                className="form-input"
                value={bidQuantity}
                onChange={(e) => setBidQuantity(e.target.value)}
                required
              />
            </div>

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label className="form-label">{t('deliveryNotesLabel')}</label>
              <input
                type="text"
                className="form-input"
                value={deliveryNotes}
                onChange={(e) => setDeliveryNotes(e.target.value)}
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={submitting}>
              {submitting ? '...' : t('placeCompetitiveBid')}
            </button>
          </form>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 8 }}>
            Minimum bid: {formatINR(listing.min_price)}. Must beat current highest bid of{' '}
            {formatINR(listing.current_highest_bid)}.
          </div>
        </div>
      )}

      {!user && listingOpen && (
        <div className="surface-box" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <span>Sign in as a Buyer to place live bids on this crop lot.</span>
          <Link to="/login" className="btn btn-primary btn-sm">
            Sign In to Bid
          </Link>
        </div>
      )}

      {isOwnerFarmer && listingOpen && (
        <div className="disclaimer-banner" style={{ marginBottom: 0 }}>
          <ShieldCheck size={15} style={{ display: 'inline', marginRight: 6 }} />
          <strong>Farmer Decision Control:</strong> Compare buyer names, bid prices, and delivery terms below.
          Click <strong>Accept</strong> on your preferred offer to close the lot and earn +100 loyalty points.
        </div>
      )}

      {/* Bid History Table */}
      <div className="card">
        <h3 style={{ marginBottom: 12 }}>{t('orderBookTitle')}</h3>
        <BidTable
          bids={bids}
          canManage={isOwnerFarmer}
          listingOpen={listingOpen}
          onAccept={handleAccept}
          onReject={handleReject}
          busyBidId={busyBidId}
        />
      </div>
    </div>
  );
}
