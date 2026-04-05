'use client';

import React, { useState, useCallback } from 'react';
import { PDFUpload } from '@/components/PDFUpload';
import { ChatWindow } from '@/components/ChatWindow';
import { ChatInput } from '@/components/ChatInput';
import { Header } from '@/components/Header';
import { useChatStore, Message } from '@/lib/store';

export default function Home() {
  const {
    messages,
    documentInfo,
    isLoading,
    error,
    addMessage,
    clearMessages,
    setDocumentInfo,
    setIsLoading,
    setError,
  } = useChatStore();

  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null);

  const handleUploadSuccess = useCallback((filename: string) => {
    setUploadedFileName(filename);
    clearMessages();
    setError(null);
  }, [clearMessages, setError]);

  const handleAskQuestion = useCallback(
    async (question: string) => {
      if (!question.trim()) return;

      // Add user message
      const userMessage: Message = {
        id: `user-${Date.now()}`,
        type: 'user',
        content: question,
        timestamp: Date.now(),
      };
      addMessage(userMessage);

      setIsLoading(true);
      setError(null);

      try {
        const response = await fetch(
          `${process.env.NEXT_PUBLIC_API_URL}/ask`,
          {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ question }),
          }
        );

        if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || 'Failed to get answer');
        }

        const data = await response.json();

        // Add assistant message
        const assistantMessage: Message = {
          id: `assistant-${Date.now()}`,
          type: 'assistant',
          content: data.answer,
          sources: data.sources || [],
          timestamp: Date.now(),
        };
        addMessage(assistantMessage);
      } catch (err) {
        const errorMessage =
          err instanceof Error ? err.message : 'Error getting answer';
        setError(errorMessage);

        // Add error message
        const errorMsg: Message = {
          id: `error-${Date.now()}`,
          type: 'assistant',
          content: `Error: ${errorMessage}`,
          timestamp: Date.now(),
        };
        addMessage(errorMsg);
      } finally {
        setIsLoading(false);
      }
    },
    [addMessage, setIsLoading, setError]
  );

  const handleClearDocument = useCallback(() => {
    clearMessages();
    setDocumentInfo(null);
    setUploadedFileName(null);
    
    fetch(`${process.env.NEXT_PUBLIC_API_URL}/clear`, {
      method: 'POST',
    }).catch(console.error);
  }, [clearMessages, setDocumentInfo]);

  return (
    <main className="app-container">
      <Header documentInfo={documentInfo} onClearDocument={handleClearDocument} />

      <div className="app-content">
        {!uploadedFileName ? (
          <div className="upload-section">
            <PDFUpload onUploadSuccess={handleUploadSuccess} />
            {error && <div className="error-message">{error}</div>}
          </div>
        ) : (
          <>
            <ChatWindow messages={messages} isLoading={isLoading} />
            {error && <div className="error-message">{error}</div>}
            <ChatInput
              onSubmit={handleAskQuestion}
              disabled={isLoading || !uploadedFileName}
            />
          </>
        )}
      </div>
    </main>
  );
}
