import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Gavel,
  Bot,
  TrendingUp,
  Languages,
  Award,
  ShieldCheck,
  CheckCircle2,
  Sprout,
} from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import CropCard from '../components/CropCard';
import Footer from '../components/Footer';

export default function LandingPage() {
  const { t } = useLanguage();
  const [sampleListings, setSampleListings] = useState([]);

  useEffect(() => {
    api
      .get('/products?status=open')
      .then((res) => setSampleListings((res.data.listings || []).slice(0, 3)))
      .catch(() => {});
  }, []);

  const features = [
    {
      icon: Sprout,
      title: 'Direct Farmer-to-Buyer Trading',
      desc: 'Eliminate unnecessary intermediaries. Connect farmers directly with wholesalers, retailers, agri-companies, and consumers.',
    },
    {
      icon: Gavel,
      title: 'Stock-Market-Style Live Bidding',
      desc: 'Multiple verified buyers compete in real time via Socket.IO. Highest bids are never auto-accepted — farmers choose the winner.',
    },
    {
      icon: Bot,
      title: 'AgriSathi AI Assistant',
      desc: 'Context-aware agricultural assistant answering crop price, market comparison, bid status, and reward questions.',
    },
    {
      icon: TrendingUp,
      title: 'AI Market Intelligence',
      desc: 'Compare sample mandi prices across Karnataka districts, inspect historical trends, and view demand forecasts.',
    },
    {
      icon: Languages,
      title: '22 Indian Languages & Voice',
      desc: 'Multilingual interface supporting all 22 scheduled Indian languages plus browser voice input and speech output.',
    },
    {
      icon: Award,
      title: 'Farmer Rewards & Equipment',
      desc: 'Earn loyalty credits for completing profiles, listing produce, and closing trades — redeemable on agricultural equipment.',
    },
  ];

  return (
    <div>
      {/* Hero Section */}
      <section
        style={{
          backgroundColor: 'var(--bg-surface)',
          borderBottom: '1px solid var(--border-color)',
          padding: '44px 0',
        }}
      >
        <div
          className="container grid-2"
          style={{ alignItems: 'center', gap: 32 }}
        >
          <div>
            <span className="badge badge-green" style={{ marginBottom: 14 }}>
              <ShieldCheck size={14} /> {t('freeFarmerNote')}
            </span>
            <h1 style={{ fontSize: 'clamp(28px, 4vw, 42px)', marginBottom: 14 }}>
              {t('heroTitle')}
            </h1>
            <p
              style={{
                fontSize: 16,
                color: 'var(--text-secondary)',
                marginBottom: 24,
                maxWidth: 560,
              }}
            >
              {t('heroSubtitle')}
            </p>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12 }}>
              <Link to="/marketplace" className="btn btn-primary">
                {t('exploreMarketplace')} <ArrowRight size={17} />
              </Link>
              <Link to="/register?role=farmer" className="btn btn-gold">
                {t('joinAsFarmer')}
              </Link>
              <Link to="/intelligence" className="btn btn-secondary">
                {t('marketIntelligence')}
              </Link>
            </div>

            <div
              className="grid-3"
              style={{
                marginTop: 28,
                gap: 12,
                paddingTop: 18,
                borderTop: '1px solid var(--border-color)',
              }}
            >
              <div>
                <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)' }}>
                  12+ Demo Lots
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  Sample crop listings seeded
                </div>
              </div>
              <div>
                <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-primary)' }}>
                  22 Languages
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  Scheduled Indian language selector
                </div>
              </div>
              <div>
                <div style={{ fontSize: 18, fontWeight: 800, color: 'var(--accent-gold)' }}>
                  ₹0 Farmer Fee
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  Always free for farmers
                </div>
              </div>
            </div>
          </div>

          <div>
            <div
              className="card"
              style={{ padding: 10, borderRadius: 16, overflow: 'hidden' }}
            >
              <img
                src="/images/hero-farm.jpg"
                alt="Indian farmer checking live crop market intelligence on smartphone"
                style={{
                  width: '100%',
                  height: 360,
                  objectFit: 'cover',
                  borderRadius: 10,
                }}
              />
            </div>
          </div>
        </div>
      </section>

      {/* How It Works in 3 Steps */}
      <section className="container" style={{ padding: '44px 20px 20px' }}>
        <div style={{ textAlign: 'center', maxWidth: 680, margin: '0 auto 28px' }}>
          <h2>{t('howItWorksTitle')}</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 15 }}>
            {t('howItWorksSub')}
          </p>
        </div>

        <div className="grid-3">
          {[
            {
              step: 'Step 1',
              title: t('step1Title'),
              desc: t('step1Desc'),
            },
            {
              step: 'Step 2',
              title: t('step2Title'),
              desc: t('step2Desc'),
            },
            {
              step: 'Step 3',
              title: t('step3Title'),
              desc: t('step3Desc'),
            },
          ].map((item) => (
            <div key={item.step} className="card">
              <span className="badge badge-gold" style={{ marginBottom: 10 }}>
                {item.step}
              </span>
              <h3>{item.title}</h3>
              <p style={{ color: 'var(--text-secondary)', fontSize: 14, margin: 0 }}>{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Feature Highlights */}
      <section className="container" style={{ padding: '32px 20px' }}>
        <h2 style={{ marginBottom: 18 }}>{t('platformCapabilities')}</h2>
        <div className="grid-3">
          {features.map((f) => {
            const Icon = f.icon;
            return (
              <div key={f.title} className="card">
                <div
                  style={{
                    width: 40,
                    height: 40,
                    borderRadius: 10,
                    backgroundColor: 'var(--bg-surface)',
                    color: 'var(--accent-primary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginBottom: 12,
                  }}
                >
                  <Icon size={20} />
                </div>
                <h3>{f.title}</h3>
                <p style={{ fontSize: 14, color: 'var(--text-secondary)', margin: 0 }}>{f.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Marketplace Preview */}
      <section className="container" style={{ padding: '28px 20px' }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: 12,
            marginBottom: 18,
          }}
        >
          <div>
            <h2>{t('liveMarketplacePreview')}</h2>
            <p style={{ fontSize: 14, color: 'var(--text-secondary)', margin: 0 }}>
              {t('demoDataNotice')}
            </p>
          </div>
          <Link to="/marketplace" className="btn btn-secondary">
            {t('viewAllCrops')} <ArrowRight size={16} />
          </Link>
        </div>
        <div className="grid-3">
          {sampleListings.map((listing) => (
            <CropCard key={listing.id} listing={listing} />
          ))}
        </div>
      </section>

      {/* Farmer Benefits */}
      <section className="container" style={{ padding: '24px 20px 0' }}>
        <div className="surface-box" style={{ padding: 28 }}>
          <div className="grid-2" style={{ alignItems: 'center', gap: 24 }}>
            <div>
              <h2>{t('whyFarmersTrust')}</h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
                {t('whyFarmersTrustSub')}
              </p>
              <Link to="/register?role=farmer" className="btn btn-primary" style={{ marginTop: 8 }}>
                {t('createFreeFarmerAccount')}
              </Link>
            </div>
            <div style={{ display: 'grid', gap: 10 }}>
              {[
                '100% free farmer registration and crop listing',
                'Farmers always have final approval over every bid',
                'Instant AI recommendations on regional mandi prices',
                'Loyalty credits redeemable for seeds, fertilizers, and tools',
              ].map((benefit) => (
                <div key={benefit} style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: 14 }}>
                  <CheckCircle2 size={18} color="var(--accent-primary)" />
                  <span>{benefit}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
