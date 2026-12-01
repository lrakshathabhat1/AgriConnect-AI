import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { MapPin, Calendar, Truck, User, Gavel, ArrowLeft } from 'lucide-react';
import api from '../services/api';
import { formatINR } from '../utils/formatCurrency';
import BidTable from '../components/BidTable';

export default function ProductDetails() {
  const { id } = useParams();
  const [listing, setListing] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get(`/products/${id}`)
      .then((res) => setListing(res.data.listing))
      .catch((err) => setError(err.response?.data?.error || 'Listing not found.'))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="card">Loading crop details...</div>;
  if (error || !listing) return <div className="alert alert-error">{error}</div>;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div>
        <Link to="/marketplace" className="btn btn-secondary btn-sm">
          <ArrowLeft size={15} /> Back to Marketplace
        </Link>
      </div>

      <div className="card grid-2" style={{ gap: 24, alignItems: 'start' }}>
        <div style={{ borderRadius: 12, overflow: 'hidden', backgroundColor: 'var(--bg-surface)' }}>
          <img
            src={listing.image_url || '/images/crop-rice.svg'}
            alt={listing.crop_name}
            style={{ width: '100%', height: 320, objectFit: 'cover' }}
          />
        </div>

        <div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
            <span className={`badge ${listing.status === 'open' ? 'badge-green' : 'badge-neutral'}`}>
              {listing.status === 'open' ? 'Open for Live Bidding' : 'Closed'}
            </span>
            <span className="badge badge-gold">{listing.quality_grade}</span>
            <span className="badge badge-neutral">{listing.category}</span>
          </div>

          <h1>{listing.crop_name}</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>{listing.description}</p>

          <div className="grid-2" style={{ marginTop: 16 }}>
            <div className="surface-box">
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Minimum Acceptable Price</div>
              <div style={{ fontSize: 20, fontWeight: 800 }}>
                {formatINR(listing.min_price)}/{listing.unit}
              </div>
            </div>
            <div className="surface-box">
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Current Highest Bid</div>
              <div style={{ fontSize: 20, fontWeight: 800, color: 'var(--accent-primary)' }}>
                {listing.current_highest_bid > 0
                  ? `${formatINR(listing.current_highest_bid)}/${listing.unit}`
                  : 'No bids yet'}
              </div>
            </div>
          </div>

          <div style={{ display: 'grid', gap: 8, marginTop: 16, fontSize: 14 }}>
            <div>
              <strong>Available Quantity:</strong> {listing.quantity} {listing.unit} •{' '}
              <strong>Expected Price:</strong> {formatINR(listing.expected_price)}/{listing.unit}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <MapPin size={16} color="var(--accent-primary)" />
              <span>
                {listing.district}, {listing.state}
              </span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Calendar size={16} color="var(--accent-primary)" />
              <span>Harvest Date: {listing.harvest_date}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Truck size={16} color="var(--accent-primary)" />
              <span>{listing.delivery_info}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <User size={16} color="var(--accent-primary)" />
              <span>
                Farmer: <strong>{listing.farmer?.name}</strong> ({listing.farmer?.farmer_type})
                {listing.farmer?.village ? ` • ${listing.farmer.village}` : ''}
              </span>
            </div>
          </div>

          <div style={{ marginTop: 20, display: 'flex', gap: 10 }}>
            <Link to={`/bidding/${listing.id}`} className="btn btn-primary">
              <Gavel size={17} /> Enter Live Bidding Room ({listing.bid_count} bids)
            </Link>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: 12 }}>Bid History</h3>
        <BidTable bids={listing.bids || []} />
      </div>
    </div>
  );
}
