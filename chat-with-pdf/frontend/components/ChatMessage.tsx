import React from 'react';
import { Message } from '@/lib/store';

interface ChatMessageProps {
  message: Message;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.type === 'user';

  return (
    <div className={`message ${isUser ? 'user-message' : 'assistant-message'}`}>
      <div className="message-content">
        <div className="message-text">{message.content}</div>
        
        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="message-sources">
            <details>
              <summary className="sources-summary">
                📄 {message.sources.length} source(s)
              </summary>
              <div className="sources-list">
                {message.sources.map((source, idx) => (
                  <div key={idx} className="source-item">
                    <div className="source-page">Page {source.page}</div>
                    <div className="source-text">{source.text}</div>
                    <div className="source-relevance">
                      Relevance: {(source.relevance * 100).toFixed(0)}%
                    </div>
                  </div>
                ))}
              </div>
            </details>
          </div>
        )}
      </div>
      <div className="message-time">
        {new Date(message.timestamp).toLocaleTimeString()}
      </div>
    </div>
  );
};
