import React from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Gavel, TrendingUp, CheckCircle2 } from 'lucide-react';
import { formatINR } from '../utils/formatCurrency';
import { useLanguage } from '../context/LanguageContext';

export default function CropCard({ listing }) {
  const { t } = useLanguage();
  const highestOrMin = listing.current_highest_bid > 0 ? listing.current_highest_bid : listing.min_price;

  return (
    <div
      className="card"
      style={{
        padding: 0,
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
      }}
    >
      <div>
        <div style={{ position: 'relative', height: 155, backgroundColor: 'var(--bg-surface)' }}>
          <img
            src={listing.image_url || '/images/crop-rice.svg'}
            alt={listing.crop_name}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <span
            className={`badge ${listing.status === 'open' ? 'badge-green' : 'badge-neutral'}`}
            style={{ position: 'absolute', top: 10, left: 10 }}
          >
            {listing.status === 'open' ? 'Live Bidding' : 'Closed'}
          </span>
          <span
            className="badge badge-gold"
            style={{ position: 'absolute', top: 10, right: 10 }}
          >
            {listing.quality_grade}
          </span>
        </div>

        <div style={{ padding: 16 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
            <h3 style={{ margin: 0 }}>{listing.crop_name}</h3>
            <span className="badge badge-neutral">{listing.category}</span>
          </div>

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 6,
              fontSize: 13,
              color: 'var(--text-secondary)',
              marginTop: 6,
            }}
          >
            <MapPin size={14} />
            <span>
              {listing.district}, {listing.state}
            </span>
          </div>

          <div
            className="surface-box"
            style={{
              marginTop: 12,
              padding: 12,
              display: 'grid',
              gridTemplateColumns: '1fr 1fr',
              gap: 8,
            }}
          >
            <div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>
                {listing.current_highest_bid > 0 ? 'Highest Bid' : 'Min Price'}
              </div>
              <div style={{ fontSize: 16, fontWeight: 700, color: 'var(--accent-primary)' }}>
                {formatINR(highestOrMin)}
                <span style={{ fontSize: 11, fontWeight: 500 }}>/{listing.unit}</span>
              </div>
            </div>
            <div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Quantity</div>
              <div style={{ fontSize: 15, fontWeight: 700 }}>
                {listing.quantity} {listing.unit}
              </div>
            </div>
          </div>

          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginTop: 10,
              fontSize: 12,
              color: 'var(--text-secondary)',
            }}
          >
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
              <Gavel size={13} /> {listing.bid_count} bids
            </span>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
              <TrendingUp size={13} /> Exp: {formatINR(listing.expected_price)}
            </span>
          </div>
        </div>
      </div>

      <div
        style={{
          padding: '12px 16px',
          borderTop: '1px solid var(--border-color)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: 8,
        }}
      >
        <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
          By {listing.farmer?.name || 'Farmer'}
        </span>
        <div style={{ display: 'flex', gap: 8 }}>
          <Link to={`/marketplace/${listing.id}`} className="btn btn-secondary btn-sm">
            {t('detailsBtn')}
          </Link>
          <Link to={`/bidding/${listing.id}`} className="btn btn-primary btn-sm">
            {listing.status === 'open' ? t('bidRoomBtn') : (
              <>
                <CheckCircle2 size={14} /> {t('viewBtn')}
              </>
            )}
          </Link>
        </div>
      </div>
    </div>
  );
}
