import React, { createContext, useContext, useState, useEffect } from 'react';
import { SUPPORTED_LANGUAGES, TRANSLATIONS } from '../translations/languages';

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [language, setLanguageState] = useState(() => {
    return localStorage.getItem('agriconnect_language') || 'en';
  });

  const currentLanguageMeta =
    SUPPORTED_LANGUAGES.find((l) => l.code === language) || SUPPORTED_LANGUAGES[0];

  useEffect(() => {
    localStorage.setItem('agriconnect_language', language);
    document.documentElement.lang = language;
    document.documentElement.dir = currentLanguageMeta.rtl ? 'rtl' : 'ltr';
  }, [language, currentLanguageMeta]);

  const setLanguage = (code) => {
    const valid = SUPPORTED_LANGUAGES.some((l) => l.code === code);
    setLanguageState(valid ? code : 'en');
  };

  const t = (key, fallback) => {
    const dict = TRANSLATIONS[language] || TRANSLATIONS.en;
    const val = dict[key] || TRANSLATIONS.en[key];
    if (typeof val === 'string' && val.trim().length > 0) return val;
    return fallback || key;
  };

  return (
    <LanguageContext.Provider
      value={{ language, setLanguage, t, languages: SUPPORTED_LANGUAGES, currentLanguageMeta }}
    >
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
