// src/App.jsx

import React, { useState } from 'react';

function App() {
  const [file, setFile] = useState(null);
  const [ratio, setRatio] = useState(0.3);
  const [format, setFormat] = useState('docx');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a file');
      return;
    }

    const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'application/pdf'];
    if (!allowedTypes.includes(file.type)) {
      setError('Only PNG, JPG, and PDF files are allowed');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);
    formData.append('format', format);
    formData.append('ratio', ratio);

    // Get selected language from the dropdown
    const selectElement = document.querySelector('select[name="translate_to"]');
    if (selectElement) {
      formData.append('translate_to', selectElement.value);
    }

    try {
      const response = await fetch('http://127.0.0.1:5000/summarize', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = format === 'pdf' ? 'summary.pdf' : 'summary.docx';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } else {
        const errorText = await response.text();
        setError('Error: ' + (errorText || 'Unknown error'));
      }
    } catch (err) {
      setError('Network error: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      backgroundColor: '#1e1e1e',
      minHeight: '100vh',
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      padding: '2rem',
      fontFamily: '"Segoe UI", Tahoma, Geneva, Verdana, sans-serif',
      color: '#ffffff',
    }}>
      <div style={{
        backgroundColor: '#2d2d2d',
        padding: '2rem',
        borderRadius: '12px',
        boxShadow: '0 8px 32px rgba(0, 0, 0, 0.5)',
        maxWidth: '500px',
        width: '100%',
        transition: 'transform 0.2s ease',
      }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          marginBottom: '1.5rem',
        }}>
          <svg width="32" height="32" fill="#ffffff" viewBox="0 0 24 24" style={{ flexShrink: 0 }}>
            <path d="M19 5v14H5V5h14m0-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-4.5 16l-5-5 1.4-1.4 3.6 3.6 7.6-7.6 1.4 1.4-9 9z"/>
          </svg>
          <h1 style={{
            fontSize: '2rem',
            fontWeight: '600',
            margin: 0,
            lineHeight: '1.2',
          }}>
            OCR + Text Summarizer
          </h1>
        </div>

        <p style={{
          fontSize: '0.9rem',
          color: '#cccccc',
          marginBottom: '1.5rem',
          lineHeight: '1.5',
        }}>
          Upload an image or PDF to extract and summarize text.
        </p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div>
            <label style={{
              display: 'block',
              marginBottom: '0.5rem',
              fontWeight: '500',
              fontSize: '0.9rem',
            }}>
              Upload File (PNG, JPG, PDF)
            </label>
            <input
              type="file"
              accept=".png,.jpg,.jpeg,.pdf"
              onChange={handleFileChange}
              style={{
                width: '100%',
                padding: '0.75rem',
                borderRadius: '6px',
                border: '1px solid #444',
                backgroundColor: '#333',
                color: '#fff',
                fontSize: '0.9rem',
                cursor: 'pointer',
              }}
            />
          </div>

          <div>
            <label style={{
              display: 'block',
              marginBottom: '0.5rem',
              fontWeight: '500',
              fontSize: '0.9rem',
            }}>
              Summary Length ({Math.round(ratio * 100)}% of original)
            </label>
            <input
              type="range"
              min="0.2"
              max="0.5"
              step="0.05"
              value={ratio}
              onChange={(e) => setRatio(parseFloat(e.target.value))}
              style={{
                width: '100%',
                height: '8px',
                borderRadius: '4px',
                background: '#444',
                appearance: 'none',
                outline: 'none',
                cursor: 'pointer',
              }}
            />
            <style jsx>{`
              input[type="range"]::-webkit-slider-thumb {
                appearance: none;
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background: #007bff;
                cursor: pointer;
                border: 2px solid white;
              }
              input[type="range"]::-moz-range-thumb {
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background: #007bff;
                cursor: pointer;
                border: 2px solid white;
              }
            `}</style>
          </div>

          <div>
            <label style={{
              display: 'block',
              marginBottom: '0.5rem',
              fontWeight: '500',
              fontSize: '0.9rem',
            }}>
              Output Format
            </label>
            <div style={{
              display: 'flex',
              gap: '1rem',
              flexWrap: 'wrap',
            }}>
              <label style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                cursor: 'pointer',
                padding: '0.5rem 1rem',
                borderRadius: '6px',
                backgroundColor: format === 'docx' ? '#007bff' : '#333',
                transition: 'background-color 0.2s',
              }}>
                <input
                  type="radio"
                  name="format"
                  value="docx"
                  checked={format === 'docx'}
                  onChange={() => setFormat('docx')}
                  style={{ display: 'none' }}
                />
                <span style={{
                  width: '12px',
                  height: '12px',
                  borderRadius: '50%',
                  border: '2px solid #fff',
                  backgroundColor: format === 'docx' ? '#fff' : 'transparent',
                }}></span>
                DOCX
              </label>
              <label style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                cursor: 'pointer',
                padding: '0.5rem 1rem',
                borderRadius: '6px',
                backgroundColor: format === 'pdf' ? '#007bff' : '#333',
                transition: 'background-color 0.2s',
              }}>
                <input
                  type="radio"
                  name="format"
                  value="pdf"
                  checked={format === 'pdf'}
                  onChange={() => setFormat('pdf')}
                  style={{ display: 'none' }}
                />
                <span style={{
                  width: '12px',
                  height: '12px',
                  borderRadius: '50%',
                  border: '2px solid #fff',
                  backgroundColor: format === 'pdf' ? '#fff' : 'transparent',
                }}></span>
                PDF
              </label>
            </div>
          </div>

          {/* ✅ Translation Dropdown - Correctly Placed */}
          <div>
            <label style={{
              display: 'block',
              marginBottom: '0.5rem',
              fontWeight: '500',
              fontSize: '0.9rem',
            }}>
              Translation (Optional)
            </label>
            <p style={{ fontSize: '0.85rem', color: '#aaa', marginBottom: '0.5rem' }}>
              Your translation model is ready. Which language would you like?
            </p>
            <select
              name="translate_to"
              style={{
                width: '100%',
                padding: '0.75rem',
                borderRadius: '6px',
                border: '1px solid #444',
                backgroundColor: '#333',
                color: '#fff',
                fontSize: '0.9rem',
              }}
            >
              <option value="">Do not translate</option>
              <option value="english">English</option>
              <option value="french">French</option>
              <option value="spanish">Spanish</option>
              <option value="german">German</option>
              <option value="hindi">Hindi</option>
              <option value="marathi">Marathi</option>
              <option value="arabic">Arabic</option>
            </select>
          </div>

          {error && (
            <div style={{
              backgroundColor: '#dc3545',
              color: 'white',
              padding: '0.75rem',
              borderRadius: '6px',
              fontSize: '0.9rem',
            }}>
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading || !file}
            style={{
              padding: '0.75rem 1.5rem',
              fontSize: '1rem',
              fontWeight: '500',
              backgroundColor: loading ? '#6c757d' : '#007bff',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: loading ? 'not-allowed' : 'pointer',
              transition: 'background-color 0.2s, transform 0.1s',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '0.5rem',
            }}
          >
            {loading ? (
              <>
                <svg width="20" height="20" viewBox="0 0 24 24" style={{ animation: 'spin 1s linear infinite' }}>
                  <circle cx="12" cy="12" r="10" stroke="#fff" strokeWidth="4" fill="none" />
                </svg>
                Processing...
              </>
            ) : (
              'Summarize & Download'
            )}
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;