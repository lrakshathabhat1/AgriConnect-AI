import React, { useState, useEffect } from 'react';
import { Bot, X, Send, Sparkles } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';
import VoiceAssistant from './VoiceAssistant';

const QUICK_PROMPTS_MAP = {
  en: [
    'What is the current market price of tomatoes?',
    'Which market offers a better price for rice?',
    'Should I sell my onions now?',
    'What is the highest bid for my crop?',
    'How many reward points do I have?',
  ],
  kn: [
    'ಈಗ ಸದ್ಯದಲ್ಲಿ ಯಾವ ಬೆಳೆಗೆ ಉತ್ತಮ ವ್ಯಾಪಾರ ಮಾಡುವ?',
    'ಈಗಿನ ಸಮಯದಲ್ಲಿ ಅಡಿಕೆಯ ಬೆಲೆಯನ್ನು ತಿಳಿಸಿ',
    'ನನ್ನ ಬೆಳೆಗಳಿಗೆ ಎಷ್ಟು ಬಿಡ್ ಬಂದಿದೆ?',
    'ನನ್ನ ರಿವಾರ್ಡ್ ಪಾಯಿಂಟ್ಸ್ ಎಷ್ಟು?',
  ],
  hi: [
    'टमाटर का वर्तमान बाज़ार भाव क्या है?',
    'चावल के लिए कौन सी मंडी बेहतर कीमत देती है?',
    'मेरी फसल पर सबसे ऊँची बोली कितनी है?',
    'मेरे पास कितने रिवॉर्ड अंक हैं?',
  ],
};

export default function ChatAssistant() {
  const { language, t } = useLanguage();
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestions, setSuggestions] = useState(
    QUICK_PROMPTS_MAP[language] || QUICK_PROMPTS_MAP.en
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
    setSuggestions(QUICK_PROMPTS_MAP[language] || QUICK_PROMPTS_MAP.en);
    setMessages((prev) =>
      prev.map((m) => (m.isWelcome ? { ...m, text: t('aiWelcomeMessage') } : m))
    );
  }, [language]);

  const sendMessage = async (textToSend) => {
    const query = (textToSend ?? input).trim();
    if (!query || loading) return;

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
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: err.response?.data?.error || 'Could not reach AgriSathi AI service. Please try again.',
          meta: 'Error',
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const lastReply = [...messages].reverse().find((m) => m.sender === 'assistant')?.text || '';

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        aria-label="Open AgriSathi AI Assistant"
        style={{
          position: 'fixed',
          bottom: 22,
          right: 22,
          zIndex: 55,
          backgroundColor: 'var(--forest-green)',
          color: '#FFFFFF',
          border: '2px solid #79C391',
          borderRadius: 999,
          padding: '12px 18px',
          display: 'flex',
          alignItems: 'center',
          gap: 8,
          fontWeight: 700,
          fontSize: 14,
          cursor: 'pointer',
          boxShadow: 'var(--shadow-md)',
        }}
      >
        <Bot size={20} color="#F0B95D" />
        <span>{t('aiAssistant')}</span>
      </button>

      {open && (
        <div
          className="card"
          style={{
            position: 'fixed',
            bottom: 82,
            right: 22,
            width: 380,
            maxWidth: 'calc(100vw - 28px)',
            height: 500,
            maxHeight: '75vh',
            zIndex: 60,
            padding: 0,
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden',
            boxShadow: 'var(--shadow-md)',
          }}
        >
          <div
            style={{
              backgroundColor: 'var(--forest-green)',
              color: '#FFFFFF',
              padding: '12px 16px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <Sparkles size={18} color="#F0B95D" />
              <div>
                <div style={{ fontWeight: 700, fontSize: 14 }}>{t('aiAssistant')}</div>
                <div style={{ fontSize: 11, color: '#C8DFD0' }}>{t('brandSub')}</div>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setOpen(false)}
              aria-label={t('closeBtn')}
              style={{
                background: 'transparent',
                border: 'none',
                color: '#FFFFFF',
                cursor: 'pointer',
              }}
            >
              <X size={18} />
            </button>
          </div>

          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: 14,
              display: 'flex',
              flexDirection: 'column',
              gap: 10,
            }}
          >
            {messages.map((m, idx) => (
              <div
                key={idx}
                style={{
                  alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '86%',
                  padding: '10px 12px',
                  borderRadius: 12,
                  fontSize: 13,
                  whiteSpace: 'pre-line',
                  backgroundColor:
                    m.sender === 'user' ? 'var(--leaf-green)' : 'var(--bg-surface)',
                  color: m.sender === 'user' ? '#FFFFFF' : 'var(--text-primary)',
                  border: m.sender === 'user' ? 'none' : '1px solid var(--border-color)',
                }}
              >
                <div>{m.text}</div>
                {m.meta && (
                  <div style={{ fontSize: 10, opacity: 0.72, marginTop: 4 }}>{m.meta}</div>
                )}
              </div>
            ))}
            {loading && (
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                {t('aiAnalyzing')}
              </div>
            )}
          </div>

          <div
            style={{
              padding: '8px 12px',
              borderTop: '1px solid var(--border-color)',
              display: 'flex',
              gap: 6,
              overflowX: 'auto',
            }}
          >
            {suggestions.slice(0, 3).map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => sendMessage(q)}
                className="btn btn-secondary btn-sm"
                style={{ fontSize: 11, padding: '4px 9px' }}
              >
                {q}
              </button>
            ))}
          </div>

          <div style={{ padding: '10px 12px', borderTop: '1px solid var(--border-color)' }}>
            <VoiceAssistant
              language={language}
              lastAssistantReply={lastReply}
              onTranscript={(text) => sendMessage(text)}
            />
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              style={{ display: 'flex', gap: 8, marginTop: 8 }}
            >
              <input
                type="text"
                className="form-input"
                placeholder={t('aiPlaceholder')}
                value={input}
                onChange={(e) => setInput(e.target.value)}
              />
              <button type="submit" className="btn btn-primary btn-sm" disabled={loading}>
                <Send size={15} />
              </button>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
