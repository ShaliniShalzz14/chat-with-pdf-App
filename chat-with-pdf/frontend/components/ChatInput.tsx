import React, { useState, useRef, useEffect } from 'react';
import { useChatStore, Message } from '@/lib/store';

interface ChatInputProps {
  onSubmit: (question: string) => void;
  disabled: boolean;
}

export const ChatInput: React.FC<ChatInputProps> = ({ onSubmit, disabled }) => {
  const [input, setInput] = useState('');
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSubmit(input.trim());
      setInput('');
    }
  };

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = Math.min(inputRef.current.scrollHeight, 120) + 'px';
    }
  }, [input]);

  return (
    <form onSubmit={handleSubmit} className="chat-input-form">
      <textarea
        ref={inputRef}
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder={disabled ? 'Please upload a PDF first...' : 'Ask a question about the PDF...'}
        disabled={disabled}
        rows={1}
        className="chat-input"
        onKeyPress={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e as any);
          }
        }}
      />
      <button
        type="submit"
        disabled={disabled || !input.trim()}
        className="chat-submit"
      >
        Send
      </button>
    </form>
  );
};
