import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

const resources = {
  en: { translation: {
    title: 'Image→Text Summarizer',
    upload: 'Upload Image / PDF',
    chooseFile: 'Choose file',
    dropHere: 'Drag & drop here',
    process: 'Process',
    result: 'Result',
    text: 'Extracted Text',
    summary: 'Summary',
    copy: 'Copy',
    download: 'Download',
    language: 'Language',
    enhance: 'Enhance image',
    engine: 'OCR Engine',
  }},
  hi: { translation: {
    title: 'इमेज→टेक्स्ट सारांश',
    upload: 'छवि/पीडीएफ अपलोड करें',
    chooseFile: 'फ़ाइल चुनें',
    dropHere: 'यहाँ छोड़ें',
    process: 'प्रोसेस',
    result: 'परिणाम',
    text: 'निकाला गया पाठ',
    summary: 'सारांश',
    copy: 'कॉपी',
    download: 'डाउनलोड',
    language: 'भाषा',
    enhance: 'इमेज सुधारें',
    engine: 'ओसीआर इंजन',
  }},
}

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: 'en',
    fallbackLng: 'en',
    interpolation: { escapeValue: false },
  })

export default i18n
