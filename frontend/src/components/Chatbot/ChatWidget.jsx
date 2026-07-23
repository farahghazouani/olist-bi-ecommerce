// frontend/src/components/Chatbot/ChatWidget.jsx
import { useState, useRef, useEffect } from 'react';
import { sendChatMessage } from '../../services/api';
import QuickSuggestions from './QuickSuggestions';

export default function ChatWidget() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Bonjour ! 👋 Je suis votre assistant BI. Posez-moi une question sur les ventes, les prévisions ou les avis clients.',
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (overrideText) => {
    const trimmed = (overrideText ?? input).trim();
    if (!trimmed || loading) return;

    setMessages((prev) => [...prev, { role: 'user', content: trimmed }]);
    setInput('');
    setLoading(true);

    try {
      const data = await sendChatMessage(trimmed);
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.reply },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: 'Désolé, une erreur est survenue.' },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div
      style={{
        position: 'relative',
        background: '#fff',
        borderRadius: '16px',
        boxShadow: '0 4px 16px rgba(0,0,0,0.08)',
        display: 'flex',
        flexDirection: 'column',
        height: '640px',
        overflow: 'visible', // Important pour laisser dépasser l'avatar sans le couper
      }}
    >
      {/* En-tête */}
      <div
        style={{
          padding: '16px 20px',
          borderBottom: '1px solid #e5e7eb',
          background: 'linear-gradient(135deg, #f5f3ff, #eef2ff)',
          borderRadius: '16px 16px 0 0',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div>
          <h3 style={{ margin: 0, fontSize: '15px', color: '#111827' }}>
            Assistant BI
          </h3>
          <p
            style={{
              margin: 0,
              fontSize: '11px',
              color: '#22c55e',
              fontWeight: 500,
            }}
          >
            <span className="pulse-dot">●</span> En ligne
          </p>
        </div>
      </div>

      {/* Zone de conversation */}
      <div
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '16px 20px',
          display: 'flex',
          flexDirection: 'column',
          gap: '10px',
        }}
      >
        {messages.map((msg, i) => (
          <div
            key={i}
            className="msg-fade-in"
            style={{
              alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '80%',
              background: msg.role === 'user' ? '#6366f1' : '#f3f4f6',
              color: msg.role === 'user' ? '#fff' : '#111827',
              padding: '10px 14px',
              borderRadius: '14px',
              whiteSpace: 'pre-wrap',
              fontSize: '13.5px',
              lineHeight: 1.5,
            }}
          >
            {msg.content}
          </div>
        ))}
        {loading && (
          <div
            style={{
              alignSelf: 'flex-start',
              color: '#9ca3af',
              fontSize: '13px',
              fontStyle: 'italic',
            }}
          >
            L'assistant réfléchit...
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Suggestions rapides (visibles uniquement au début) */}
      {messages.length === 1 && <QuickSuggestions onSelect={handleSend} />}

      {/* Zone de saisie */}
      <div
        style={{
          display: 'flex',
          gap: '8px',
          padding: '16px 20px',
          borderTop: '1px solid #e5e7eb',
        }}
      >
        <textarea
          id="chat-input"
          name="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Posez votre question..."
          rows={1}
          style={{
            flex: 1,
            resize: 'none',
            padding: '10px 12px',
            borderRadius: '8px',
            border: '1px solid #d1d5db',
            fontSize: '14px',
            fontFamily: 'inherit',
          }}
        />
        <button
          onClick={() => handleSend()}
          disabled={loading}
          style={{
            background: '#6366f1',
            color: '#fff',
            border: 'none',
            borderRadius: '8px',
            padding: '0 20px',
            cursor: loading ? 'not-allowed' : 'pointer',
            opacity: loading ? 0.6 : 1,
          }}
        >
          Envoyer
        </button>
      </div>

      {/* AVATAR : Ancré en bas à droite, à moitié hors du panneau */}
      <img
        src="/assets/bot-avatar-full2.png"
        alt="Assistant BI"
        className="avatar-corner"
        style={{
          position: 'absolute',
          bottom: '-18px',
          right: '-14px',
          height: '150px',
          objectFit: 'contain',
          filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.15))',
          pointerEvents: 'none',
          zIndex: 5,
        }}
      />
    </div>
  );
}