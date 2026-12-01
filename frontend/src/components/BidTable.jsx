import React from 'react';
import { Link } from 'react-router-dom';
import { Check, X } from 'lucide-react';
import { formatINR, formatDateTime } from '../utils/formatCurrency';
import { useLanguage } from '../context/LanguageContext';

export default function BidTable({
  bids = [],
  showCrop = false,
  canManage = false,
  listingOpen = true,
  onAccept,
  onReject,
  busyBidId = null,
}) {
  const { t } = useLanguage();
  if (!bids.length) {
    return (
      <div className="surface-box" style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
        {t('noBidsYet')}
      </div>
    );
  }

  const badgeClass = (status) => {
    if (status === 'accepted' || status === 'active') return 'badge-green';
    if (status === 'outbid') return 'badge-gold';
    if (status === 'rejected') return 'badge-red';
    return 'badge-neutral';
  };

  return (
    <div className="table-wrap">
      <table className="data-table">
        <thead>
          <tr>
            {showCrop && <th>{t('cropCol')}</th>}
            <th>{t('buyerCol')}</th>
            <th>{t('bidAmountLabel')}</th>
            <th>{t('quantityLabel')}</th>
            <th>{t('totalCol')}</th>
            <th>{t('dateCol')}</th>
            <th>{t('statusCol')}</th>
            {(canManage || showCrop) && <th>{t('actionsCol')}</th>}
          </tr>
        </thead>
        <tbody>
          {bids.map((bid) => (
            <tr key={bid.id}>
              {showCrop && (
                <td style={{ fontWeight: 600 }}>
                  <Link to={`/bidding/${bid.listing_id}`} style={{ color: 'var(--accent-primary)' }}>
                    {bid.crop_name || `Lot #${bid.listing_id}`}
                  </Link>
                </td>
              )}
              <td>
                <div style={{ fontWeight: 600 }}>
                  {bid.buyer?.business_name || bid.buyer?.name || 'Verified Buyer'}
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  {bid.buyer?.buyer_type} {bid.buyer?.location ? `• ${bid.buyer.location}` : ''}
                </div>
              </td>
              <td style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>
                {formatINR(bid.amount)}/{bid.unit || 'quintal'}
              </td>
              <td>
                {bid.quantity} {bid.unit || 'quintal'}
              </td>
              <td style={{ fontWeight: 600 }}>{formatINR(bid.total_value)}</td>
              <td style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                {formatDateTime(bid.created_at)}
              </td>
              <td>
                <span className={`badge ${badgeClass(bid.status)}`}>{bid.status}</span>
              </td>
              {(canManage || showCrop) && (
                <td>
                  {canManage &&
                  listingOpen &&
                  bid.listing_status !== 'closed' &&
                  ['active', 'outbid'].includes(bid.status) ? (
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        disabled={busyBidId === bid.id}
                        onClick={() => onAccept && onAccept(bid.id)}
                      >
                        <Check size={14} /> {t('acceptBid')}
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        disabled={busyBidId === bid.id}
                        onClick={() => onReject && onReject(bid.id)}
                      >
                        <X size={14} /> {t('rejectBid')}
                      </button>
                    </div>
                  ) : (
                    <Link to={`/bidding/${bid.listing_id}`} className="btn btn-secondary btn-sm">
                      Open Room
                    </Link>
                  )}
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
