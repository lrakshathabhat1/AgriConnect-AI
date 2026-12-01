const SPEECH_LOCALE_MAP = {
  en: 'en-IN',
  hi: 'hi-IN',
  kn: 'kn-IN',
  ta: 'ta-IN',
  te: 'te-IN',
  ml: 'ml-IN',
  mr: 'mr-IN',
  bn: 'bn-IN',
  gu: 'gu-IN',
  pa: 'pa-IN',
  or: 'or-IN',
  ur: 'ur-IN',
  as: 'as-IN',
  ne: 'ne-NP',
  sa: 'sa-IN',
};

export function isSpeechRecognitionSupported() {
  return typeof window !== 'undefined' && Boolean(window.SpeechRecognition || window.webkitSpeechRecognition);
}

export function isSpeechSynthesisSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window;
}

export function getSpeechLocale(langCode = 'en') {
  return SPEECH_LOCALE_MAP[langCode] || 'en-IN';
}

export function createSpeechRecognition({ lang = 'en', onResult, onError, onEnd }) {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    throw new Error('Speech recognition is not supported in this browser. Try Chrome or Edge.');
  }
  const recognition = new SpeechRecognition();
  recognition.lang = getSpeechLocale(lang);
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.onresult = (event) => {
    const transcript = event.results?.[0]?.[0]?.transcript || '';
    if (onResult) onResult(transcript);
  };
  recognition.onerror = (event) => {
    if (onError) {
      const code = event.error;
      if (code === 'not-allowed') {
        onError('Microphone permission denied. Please allow microphone access in browser settings.');
      } else if (code === 'language-not-supported') {
        onError('Selected language voice recognition is unavailable in this browser; try English or Hindi.');
      } else {
        onError(`Voice input error: ${code}`);
      }
    }
  };
  recognition.onend = () => {
    if (onEnd) onEnd();
  };
  return recognition;
}

export function speakText(text, lang = 'en') {
  if (!isSpeechSynthesisSupported() || !text) return false;
  window.speechSynthesis.cancel();
  const cleanText = text.replace(/\*\*/g, '').replace(/[#•]/g, '');
  const utterance = new SpeechSynthesisUtterance(cleanText);
  utterance.lang = getSpeechLocale(lang);
  utterance.rate = 0.96;
  window.speechSynthesis.speak(utterance);
  return true;
}

export function stopSpeaking() {
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.cancel();
  }
}
