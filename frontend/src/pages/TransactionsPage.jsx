import React, { useEffect, useState, useCallback } from 'react';
import {
  Receipt,
  Wallet,
  RotateCcw,
  FileText,
  X,
  Download,
  FileSpreadsheet,
  Calendar,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { formatINR, formatDateTime } from '../utils/formatCurrency';
import StatCard from '../components/StatCard';

export default function TransactionsPage() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [transactions, setTransactions] = useState([]);
  const [summary, setSummary] = useState({
    total_transactions: 0,
    completed_transactions: 0,
    total_quantity: 0,
    total_value: 0,
    paid_amount: 0,
    pending_amount: 0,
  });
  const [preset, setPreset] = useState('all');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState('');
  const [selectedReceipt, setSelectedReceipt] = useState(null);
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const buildFilterQuery = useCallback(() => {
    const params = new URLSearchParams();
    params.set('preset', preset);
    if (preset === 'custom') {
      if (startDate) params.set('start_date', startDate);
      if (endDate) params.set('end_date', endDate);
    }
    return params.toString();
  }, [preset, startDate, endDate]);

  const loadTransactions = useCallback(async () => {
    if (preset === 'custom' && (!startDate || !endDate)) {
      return;
    }
    setError('');
    try {
      const res = await api.get(`/transactions?${buildFilterQuery()}`);
      setTransactions(res.data.transactions || []);
      if (res.data.summary) setSummary(res.data.summary);
    } catch (err) {
      setError(err.response?.data?.error || 'Could not load transactions.');
    } finally {
      setLoading(false);
    }
  }, [preset, startDate, endDate, buildFilterQuery]);

  useEffect(() => {
    loadTransactions();
  }, [loadTransactions]);

  const handlePayWithWallet = async (txnId) => {
    setError('');
    setMsg('');
    try {
      const res = await api.post(`/transactions/${txnId}/pay`, {
        idempotency_key: `pay_txn_${txnId}`,
      });
      setMsg(res.data.message);
      setSelectedReceipt(res.data.transaction);
      loadTransactions();
    } catch (err) {
      setError(err.response?.data?.error || 'Payment failed.');
    }
  };

  const handleRefund = async (txnId) => {
    setError('');
    setMsg('');
    try {
      const res = await api.post(`/transactions/${txnId}/refund`);
      setMsg(res.data.message);
      loadTransactions();
    } catch (err) {
      setError(err.response?.data?.error || 'Refund failed.');
    }
  };

  const handleDownloadReport = async (type) => {
    setError('');
    setMsg('');
    if (preset === 'custom' && (!startDate || !endDate)) {
      setError('Please select both From Date and To Date for custom range.');
      return;
    }
    if (!transactions.length) {
      setError(t('emptyReportMessage'));
      return;
    }

    setExporting(type);
    try {
      const endpoint = type === 'pdf' ? '/transactions/report/pdf' : '/transactions/report/excel';
      const res = await api.get(`${endpoint}?${buildFilterQuery()}`, {
        responseType: 'blob',
      });
      const ext = type === 'pdf' ? 'pdf' : 'xlsx';
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `agriconnect_transactions.${ext}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      setMsg(`${type.toUpperCase()} report downloaded successfully.`);
    } catch (err) {
      let errMsg = t('emptyReportMessage');
      if (err.response?.data instanceof Blob) {
        try {
          const text = await err.response.data.text();
          const parsed = JSON.parse(text);
          if (parsed?.error) errMsg = parsed.error;
        } catch {
          // keep fallback
        }
      } else if (err.response?.data?.error) {
        errMsg = err.response.data.error;
      }
      setError(errMsg);
    } finally {
      setExporting('');
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Receipt size={22} color="var(--accent-primary)" />
          <h1 style={{ margin: 0 }}>{t('transactionsTitle')}</h1>
        </div>
        <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
          {t('transactionsSubtitle')}
        </p>
      </div>

      {/* Report Filters & Exports */}
      <div className="card">
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: 12,
            marginBottom: 14,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 700 }}>
            <Calendar size={18} color="var(--accent-primary)" />
            <span>{t('reportSectionTitle')}</span>
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              disabled={exporting === 'pdf'}
              onClick={() => handleDownloadReport('pdf')}
            >
              <Download size={15} /> {exporting === 'pdf' ? t('loadingText') : t('generatePdfBtn')}
            </button>
            <button
              type="button"
              className="btn btn-gold btn-sm"
              disabled={exporting === 'excel'}
              onClick={() => handleDownloadReport('excel')}
            >
              <FileSpreadsheet size={15} />{' '}
              {exporting === 'excel' ? t('loadingText') : t('exportExcelBtn')}
            </button>
          </div>
        </div>

        <div className="grid-3" style={{ alignItems: 'end' }}>
          <div className="form-group" style={{ marginBottom: 0 }}>
            <label className="form-label">{t('reportDatePreset')}</label>
            <select
              className="form-select"
              value={preset}
              onChange={(e) => setPreset(e.target.value)}
            >
              <option value="all">{t('presetAll')}</option>
              <option value="today">{t('presetToday')}</option>
              <option value="7d">{t('presetLast7')}</option>
              <option value="30d">{t('presetLast30')}</option>
              <option value="custom">{t('presetCustom')}</option>
            </select>
          </div>

          {preset === 'custom' && (
            <>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">{t('startDateLabel')}</label>
                <input
                  type="date"
                  className="form-input"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                />
              </div>
              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">{t('endDateLabel')}</label>
                <input
                  type="date"
                  className="form-input"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                />
              </div>
            </>
          )}
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid-4">
        <StatCard
          title={t('summaryTotalDeals')}
          value={`${summary.completed_transactions} / ${summary.total_transactions}`}
          subtitle={`${t('summaryTotalQty')}: ${summary.total_quantity}`}
          icon={Receipt}
        />
        <StatCard
          title={t('summaryTotalValue')}
          value={formatINR(summary.total_value)}
          icon={FileText}
        />
        <StatCard
          title={t('summaryPaidAmount')}
          value={formatINR(summary.paid_amount)}
          icon={Wallet}
          highlight
        />
        <StatCard
          title={t('summaryPendingAmount')}
          value={formatINR(summary.pending_amount)}
          icon={Wallet}
        />
      </div>

      {msg && <div className="alert alert-success">{msg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      <div className="card">
        {loading ? (
          <div>{t('loadingText')}</div>
        ) : !transactions.length ? (
          <div className="surface-box">{t('noTransactionsYet')}</div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{t('referenceCol')}</th>
                  <th>{t('cropCol')}</th>
                  <th>{t('farmerCol')}</th>
                  <th>{t('buyerCol')}</th>
                  <th>{t('totalCol')}</th>
                  <th>{t('paymentCol')}</th>
                  <th>{t('statusCol')}</th>
                  <th>{t('dateCol')}</th>
                  <th>{t('actionsCol')}</th>
                </tr>
              </thead>
              <tbody>
                {transactions.map((txn) => (
                  <tr key={txn.id}>
                    <td style={{ fontWeight: 700 }}>{txn.reference_code}</td>
                    <td>
                      {txn.crop_name} ({txn.quantity} {txn.unit} @ {formatINR(txn.agreed_price_per_unit)})
                    </td>
                    <td>{txn.farmer_name}</td>
                    <td>{txn.buyer_business || txn.buyer_name}</td>
                    <td style={{ fontWeight: 700, color: 'var(--accent-primary)' }}>
                      {formatINR(txn.total_amount)}
                    </td>
                    <td>
                      <span
                        className={`badge ${
                          txn.payment_status === 'paid'
                            ? 'badge-green'
                            : txn.payment_status === 'refunded'
                              ? 'badge-red'
                              : 'badge-gold'
                        }`}
                      >
                        {txn.payment_status}
                      </span>
                    </td>
                    <td>
                      <span className="badge badge-neutral">{txn.transaction_status}</span>
                    </td>
                    <td style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      {formatDateTime(txn.created_at)}
                    </td>
                    <td>
                      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                        <button
                          type="button"
                          className="btn btn-secondary btn-sm"
                          onClick={() => setSelectedReceipt(txn)}
                        >
                          <FileText size={14} /> {t('receiptBtn')}
                        </button>
                        {user?.role === 'buyer' && txn.payment_status === 'pending' && (
                          <button
                            type="button"
                            className="btn btn-primary btn-sm"
                            onClick={() => handlePayWithWallet(txn.id)}
                          >
                            <Wallet size={14} /> {t('payViaWalletBtn')}
                          </button>
                        )}
                        {(user?.role === 'buyer' || user?.role === 'admin') &&
                          txn.payment_status === 'paid' && (
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              onClick={() => handleRefund(txn.id)}
                            >
                              <RotateCcw size={14} /> {t('demoRefundBtn')}
                            </button>
                          )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Digital Receipt Modal */}
      {selectedReceipt && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(0,0,0,0.55)',
            zIndex: 70,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: 20,
          }}
        >
          <div className="card" style={{ maxWidth: 500, width: '100%' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
              <h3 style={{ margin: 0 }}>{t('digitalReceiptTitle')}</h3>
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                aria-label={t('closeBtn')}
                onClick={() => setSelectedReceipt(null)}
              >
                <X size={16} />
              </button>
            </div>
            <div className="surface-box" style={{ display: 'grid', gap: 8, fontSize: 14 }}>
              <div>
                <strong>{t('referenceCol')}:</strong> {selectedReceipt.reference_code}
              </div>
              <div>
                <strong>{t('cropCol')}:</strong> {selectedReceipt.crop_name} ({selectedReceipt.quantity}{' '}
                {selectedReceipt.unit})
              </div>
              <div>
                <strong>Agreed Rate:</strong> {formatINR(selectedReceipt.agreed_price_per_unit)}/
                {selectedReceipt.unit}
              </div>
              <div>
                <strong>{t('totalCol')}:</strong>{' '}
                <strong style={{ color: 'var(--accent-primary)' }}>
                  {formatINR(selectedReceipt.total_amount)}
                </strong>
              </div>
              <div>
                <strong>{t('farmerCol')}:</strong> {selectedReceipt.farmer_name} ({selectedReceipt.farmer_location})
              </div>
              <div>
                <strong>{t('buyerCol')}:</strong> {selectedReceipt.buyer_business} ({selectedReceipt.buyer_name})
              </div>
              <div>
                <strong>{t('paymentCol')}:</strong> {selectedReceipt.payment_status.toUpperCase()}
              </div>
              <div>
                <strong>Notes:</strong> {selectedReceipt.receipt_notes}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
