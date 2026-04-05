import React from 'react';
import { DocumentInfo } from '@/lib/store';

interface HeaderProps {
  documentInfo: DocumentInfo | null;
  onClearDocument: () => void;
}

export const Header: React.FC<HeaderProps> = ({ documentInfo, onClearDocument }) => {
  return (
    <header className="header">
      <div className="header-content">
        <div className="header-left">
          <h1>📄 Chat with PDF</h1>
          <p className="subtitle">Ask questions about your PDF documents</p>
        </div>
        {documentInfo && (
          <div className="document-info">
            <div className="doc-name">{documentInfo.name}</div>
            <div className="doc-stats">
              <span>{documentInfo.pages} pages</span>
              <span>•</span>
              <span>{documentInfo.chunks} chunks</span>
            </div>
            <button onClick={onClearDocument} className="btn-clear">
              Clear Document
            </button>
          </div>
        )}
      </div>
    </header>
  );
};
