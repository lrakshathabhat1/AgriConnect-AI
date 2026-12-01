import React, { useState, useEffect } from 'react';
import { Bot, Send, Sparkles, Languages } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import VoiceAssistant from '../components/VoiceAssistant';
import LanguageSelector from '../components/LanguageSelector';

const SUGGESTIONS_BY_LANG = {
  en: [
    'What is the current market price of tomatoes?',
    'Which market offers a better price for rice?',
    'Should I sell my onions now?',
    'What is the highest bid for my crop?',
    'How do I list my produce?',
    'How many reward points do I have?',
    'Show my recent transactions',
  ],
  kn: [
    'ಈಗ ಸದ್ಯದಲ್ಲಿ ಯಾವ ಬೆಳೆಗೆ ಉತ್ತಮ ವ್ಯಾಪಾರ ಮಾಡುವ?',
    'ಈಗಿನ ಸಮಯದಲ್ಲಿ ಅಡಿಕೆಯ ಬೆಲೆಯನ್ನು ತಿಳಿಸಿ',
    'ಟೊಮ್ಯಾಟೊ ಮಾರುಕಟ್ಟೆ ಬೆಲೆ ಎಷ್ಟು?',
    'ನನ್ನ ಬೆಳೆಗಳಿಗೆ ಎಷ್ಟು ಬಿಡ್ ಬಂದಿದೆ?',
    'ನನ್ನ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ ಎಷ್ಟು?',
    'ಯಾವ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ ಉತ್ತಮ ಬೆಲೆ ಸಿಗುತ್ತದೆ?',
  ],
  hi: [
    'टमाटर का वर्तमान बाज़ार भाव क्या है?',
    'चावल के लिए कौन सी मंडी बेहतर कीमत देती है?',
    'क्या मुझे अभी प्याज बेचना चाहिए?',
    'मेरी फसल पर सबसे ऊँची बोली कितनी है?',
    'मेरे पास कितने रिवॉर्ड अंक हैं?',
    'मेरे हाल के लेन-देन दिखाएं',
  ],
};

export default function AIAssistantPage() {
  const { language, currentLanguageMeta, t } = useLanguage();
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [suggestions, setSuggestions] = useState(
    SUGGESTIONS_BY_LANG[language] || SUGGESTIONS_BY_LANG.en
  );
  const [messages, setMessages] = useState([
    {
      sender: 'assistant',
      isWelcome: true,
      text: t('aiWelcomeMessage'),
      meta: 'Local Rule-Based + SQLite Market Engine',
    },
  ]);

  useEffect(() => {
    setSuggestions(SUGGESTIONS_BY_LANG[language] || SUGGESTIONS_BY_LANG.en);
    setMessages((prev) =>
      prev.map((m) => (m.isWelcome ? { ...m, text: t('aiWelcomeMessage') } : m))
    );
  }, [language]);

  const sendMessage = async (customText) => {
    const query = (customText ?? input).trim();
    if (!query || loading) return;

    setErrorMsg('');
    setMessages((prev) => [...prev, { sender: 'user', text: query }]);
    setInput('');
    setLoading(true);

    try {
      const res = await api.post('/assistant/ask', { query, language });
      if (Array.isArray(res.data.suggestions) && res.data.suggestions.length > 0) {
        setSuggestions(res.data.suggestions);
      }
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: res.data.reply,
          meta: res.data.model_label,
        },
      ]);
    } catch (err) {
      const errText = err.response?.data?.error || 'Unable to reach AgriSathi AI right now.';
      setErrorMsg(errText);
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: errText,
          meta: 'Error',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const lastAssistantReply =
    [...messages].reverse().find((m) => m.sender === 'assistant')?.text || '';

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
      <div
        className="card"
        style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12, alignItems: 'center' }}
      >
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Bot size={24} color="var(--accent-primary)" />
            <h1 style={{ margin: 0 }}>{t('aiPageTitle')}</h1>
          </div>
          <p style={{ margin: '4px 0 0', fontSize: 14, color: 'var(--text-secondary)' }}>
            {t('aiPageSubtitle')}
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Languages size={16} color="var(--accent-primary)" />
          <LanguageSelector compact />
        </div>
      </div>

      {currentLanguageMeta.reviewStatus === 'needs_native_review' && (
        <div className="disclaimer-banner" style={{ marginBottom: 0 }}>
          <strong>{currentLanguageMeta.name} ({currentLanguageMeta.nativeName}):</strong>{' '}
          {t('langReviewNotice')}
        </div>
      )}

      {errorMsg && <div className="alert alert-error">{errorMsg}</div>}

      <div className="ai-chat-grid">
        <div className="card" style={{ display: 'flex', flexDirection: 'column', minHeight: 500 }}>
          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              display: 'flex',
              flexDirection: 'column',
              gap: 12,
              paddingBottom: 14,
            }}
          >
            {messages.map((m, idx) => (
              <div
                key={idx}
                style={{
                  alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '85%',
                  padding: '12px 15px',
                  borderRadius: 12,
                  fontSize: 14,
                  whiteSpace: 'pre-line',
                  backgroundColor:
                    m.sender === 'user' ? 'var(--leaf-green)' : 'var(--bg-surface)',
                  color: m.sender === 'user' ? '#FFFFFF' : 'var(--text-primary)',
                  border: m.sender === 'user' ? 'none' : '1px solid var(--border-color)',
                }}
              >
                <div>{m.text}</div>
                {m.meta && (
                  <div style={{ fontSize: 11, opacity: 0.72, marginTop: 6 }}>{m.meta}</div>
                )}
              </div>
            ))}
            {loading && (
              <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
                {t('aiAnalyzing')}
              </div>
            )}
          </div>

          <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: 12 }}>
            <VoiceAssistant
              language={language}
              lastAssistantReply={lastAssistantReply}
              onTranscript={(text) => sendMessage(text)}
            />
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              style={{ display: 'flex', gap: 8, marginTop: 10 }}
            >
              <input
                type="text"
                className="form-input"
                placeholder={t('aiPlaceholder')}
                value={input}
                onChange={(e) => setInput(e.target.value)}
              />
              <button type="submit" className="btn btn-primary" disabled={loading || !input.trim()}>
                <Send size={16} /> {t('sendBtn')}
              </button>
            </form>
          </div>
        </div>

        <div className="card">
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 12 }}>
            <Sparkles size={18} color="var(--accent-gold)" />
            <h3 style={{ margin: 0 }}>{t('suggestedQuestions')}</h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {suggestions.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => sendMessage(q)}
                className="btn btn-secondary"
                disabled={loading}
                style={{ justifyContent: 'flex-start', textAlign: 'left', whiteSpace: 'normal' }}
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
