import React, { useRef, useState } from 'react';
import { useChatStore } from '@/lib/store';

interface PDFUploadProps {
  onUploadSuccess: (filename: string) => void;
}

export const PDFUpload: React.FC<PDFUploadProps> = ({ onUploadSuccess }) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);
  const { setDocumentInfo, setError } = useChatStore();

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setError('Please select a PDF file');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/upload`,
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to upload PDF');
      }

      const data = await response.json();
      setDocumentInfo(data.document);
      onUploadSuccess(file.name);
      
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    } catch (error) {
      setError(
        error instanceof Error ? error.message : 'Error uploading PDF'
      );
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="pdf-upload">
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        onChange={handleFileChange}
        disabled={isUploading}
        className="pdf-input"
        id="pdf-input"
      />
      <label htmlFor="pdf-input" className="pdf-label">
        {isUploading ? 'Uploading...' : 'Click to upload PDF'}
      </label>
    </div>
  );
};
