import React, { useState } from 'react';

interface FileUploadProps {
  onRecognitionComplete: (data: {
    width: number;
    height: number;
    rows: number[][];
    cols: number[][];
    error?: string;
  }) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({ onRecognitionComplete }) => {
  const [dragActive, setDragActive] = useState<boolean>(false);
  const [uploading, setUploading] = useState<boolean>(false);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleFileDrop = async (file: File) => {
    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("/api/recognize", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("OCR Recognition endpoint failed.");
      }

      const data = await response.json();
      onRecognitionComplete(data);
    } catch (err) {
      console.error("Upload error:", err);
      // Trigger empty grid complete handler on exception
      onRecognitionComplete({
        width: 10,
        height: 10,
        rows: Array.from({ length: 10 }, () => []),
        cols: Array.from({ length: 10 }, () => []),
        error: "Upload failed: OCR server is busy or unsupported image."
      });
    } finally {
      setUploading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileDrop(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      handleFileDrop(e.target.files[0]);
    }
  };

  return (
    <div 
      onDragEnter={handleDrag} 
      onDragOver={handleDrag} 
      onDragLeave={handleDrag} 
      onDrop={handleDrop}
      style={{
        border: dragActive ? '2px dashed var(--accent-teal)' : '2px dashed var(--border-card)',
        borderRadius: '8px',
        padding: '20px',
        textAlign: 'center',
        background: dragActive ? 'rgba(0, 242, 254, 0.05)' : 'transparent',
        cursor: 'pointer',
        transition: 'all 0.3s'
      }}
    >
      <input 
        type="file" 
        id="input-file-upload" 
        multiple={false} 
        onChange={handleChange} 
        style={{ display: 'none' }}
      />
      <label htmlFor="input-file-upload" style={{ cursor: 'pointer' }}>
        <div>
          <p style={{ margin: '0 0 8px 0', fontWeight: 'bold' }}>
            {uploading ? 'Scanning Image...' : 'Drag & Drop Screenshot here'}
          </p>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            or click to upload file (PNG, JPG)
          </span>
        </div>
      </label>
    </div>
  );
};
