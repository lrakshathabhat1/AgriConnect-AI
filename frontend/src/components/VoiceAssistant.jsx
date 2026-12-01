import React, { useState, useRef } from 'react';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';
import {
  isSpeechRecognitionSupported,
  isSpeechSynthesisSupported,
  createSpeechRecognition,
  speakText,
  stopSpeaking,
} from '../utils/voiceUtils';

export default function VoiceAssistant({ language = 'en', onTranscript, lastAssistantReply = '' }) {
  const { t } = useLanguage();
  const [listening, setListening] = useState(false);
  const [error, setError] = useState('');
  const recognitionRef = useRef(null);

  const recSupported = isSpeechRecognitionSupported();
  const synthSupported = isSpeechSynthesisSupported();

  const toggleListening = () => {
    setError('');
    if (!recSupported) {
      setError('Voice recognition is not supported in this browser (try Google Chrome or Edge).');
      return;
    }

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }

    try {
      const rec = createSpeechRecognition({
        lang: language,
        onResult: (text) => {
          if (text && onTranscript) onTranscript(text);
        },
        onError: (msg) => {
          setError(msg);
          setListening(false);
        },
        onEnd: () => setListening(false),
      });
      recognitionRef.current = rec;
      rec.start();
      setListening(true);
    } catch (err) {
      setError(err.message || 'Unable to start microphone.');
      setListening(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
        <button
          type="button"
          onClick={toggleListening}
          className={`btn btn-sm ${listening ? 'btn-danger' : 'btn-secondary'}`}
          title={t('voiceInput')}
        >
          {listening ? <MicOff size={15} /> : <Mic size={15} />}
          <span>{listening ? t('stopListening') : t('voiceInput')}</span>
        </button>

        {lastAssistantReply && synthSupported && (
          <>
            <button
              type="button"
              onClick={() => speakText(lastAssistantReply, language)}
              className="btn btn-sm btn-secondary"
              title={t('readAloud')}
            >
              <Volume2 size={15} /> {t('readAloud')}
            </button>
            <button
              type="button"
              onClick={stopSpeaking}
              className="btn btn-sm btn-secondary"
              title={t('stopSpeaking')}
            >
              <VolumeX size={15} /> {t('stopSpeaking')}
            </button>
          </>
        )}
      </div>

      {error && (
        <div style={{ fontSize: 12, color: 'var(--danger)' }}>
          {error}
        </div>
      )}
    </div>
  );
}
